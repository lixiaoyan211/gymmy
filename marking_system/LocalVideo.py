import os
import sys

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import cv2
import mysql.connector
import numpy as np
import math
from ultralytics import YOLO
from collections import defaultdict
from scipy.interpolate import interp1d
import pickle
import torch
import torch.nn as nn
import torch.nn.functional as F
from dtaidistance import dtw

# 定义角度
angle_defs = {
    "left_elbow": [5, 7, 9],
    "right_elbow": [6, 8, 10],
    "left_knee": [11, 13, 15],
    "right_knee": [12, 14, 16]
}


# LSTM模型：用于完整性（两阶段判断）
class CompletenessLSTM(nn.Module):
    def __init__(self, input_dim=4, hidden_dim=128, num_layers=2, num_stages=2):
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=num_layers, batch_first=True, dropout=0.3)
        self.fc_stage = nn.Linear(hidden_dim, num_stages)

    def forward(self, x):
        out, _ = self.lstm(x)
        stage_logits = self.fc_stage(out[:, -1, :])
        return stage_logits


# LSTM自编码器：用于流畅性和角度准确性
class SmoothnessAutoencoder(nn.Module):
    def __init__(self, input_dim=4, hidden_dim=64, num_layers=1):
        super().__init__()
        self.encoder = nn.LSTM(input_dim, hidden_dim, num_layers=num_layers, batch_first=True)
        self.decoder = nn.LSTM(hidden_dim, hidden_dim, num_layers=num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, input_dim)

    def forward(self, x):
        encoded, _ = self.encoder(x)
        decoded, _ = self.decoder(encoded)
        reconstructed = self.fc(decoded)
        return reconstructed, encoded[:, -1, :]


# LSTM预测器：用于稳定性
class StabilityPredictor(nn.Module):
    def __init__(self, input_dim=4, hidden_dim=64, num_layers=1):
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, input_dim)

    def forward(self, x):
        out, _ = self.lstm(x)
        predicted = self.fc(out)
        return predicted


def valid_keypoint(x, y, width, height):
    """检查关键点是否在视频帧的有效范围内"""
    return 0 < x < width and x > 0 and y < height and y > 0


def extract_keypoints(video_path, model):
    """从视频中提取人体关键点"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():  # Changed from is_opened() to isOpened()
        print(f"❌ 无法打开视频文件: {video_path}")
        return None

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    keypoints_all_frames = []

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            results = model(frame, imgsz=640, conf=0.5, device='0')
            if len(results[0].keypoints) == 0:
                keypoints_all_frames.append([(0.0, 0.0)] * 17)
                continue

            try:
                kpts = results[0].keypoints.xy[0].cpu().numpy()
                frame_kpts = [(float(x), float(y)) if valid_keypoint(x, y, width, height) else (0.0, 0.0) for x, y in kpts]
                frame_kpts += [(0.0, 0.0)] * (17 - len(frame_kpts))
                keypoints_all_frames.append(frame_kpts[:17])
            except Exception as e:
                print(f"❌ 关键点提取错误: {e}")
                keypoints_all_frames.append([(0.0, 0.0)] * 17)

    except Exception as e:
        print(f"❌ 视频处理错误: {e}")
        return None
    finally:
        cap.release()

    return keypoints_all_frames


def vec(a, b):
    """计算两点之间的向量"""
    return [a[0] - b[0], a[1] - b[1]]


def calculate_angle(p1, p2, p3):
    """计算三个点形成的夹角（单位：度）"""
    v1, v2 = vec(p1, p2), vec(p3, p2)
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 == 0 or mag2 == 0:
        return 0.0
    angle = math.acos(min(1.0, max(-1.0, dot / (mag1 * mag2))))
    return math.degrees(angle)


def get_angle_sequence(keypoints_frames):
    """计算每帧的关键点角度序列"""
    if not keypoints_frames:
        return None
    angle_sequences = {k: [] for k in angle_defs}
    for frame in keypoints_frames:
        for angle_name, (a, b, c) in angle_defs.items():
            if frame[a] == (0.0, 0.0) or frame[b] == (0.0, 0.0) or frame[c] == (0.0, 0.0):
                angle_sequences[angle_name].append(0.0)
            else:
                angle_sequences[angle_name].append(calculate_angle(frame[a], frame[b], frame[c]))
    return angle_sequences


def normalize_dtw_sequence(seq):
    """归一化角度序列，缩放到[0,1]以便DTW比较"""
    seq = np.array(seq, dtype=np.float32)
    valid = seq[seq > 1e-6]
    if len(valid) == 0:
        return np.zeros_like(seq)
    min_v, max_v = valid.min(), valid.max()
    return (seq - min_v) / (max_v - min_v + 1e-6)


def calculate_dtw_similarity(seq1, seq2):
    """使用DTW算法计算两个序列的相似度"""
    s1 = normalize_dtw_sequence(seq1)
    s2 = normalize_dtw_sequence(seq2)
    try:
        dist = dtw.distance(s1, s2)
        return 1 / (1 + dist)
    except Exception as e:
        print(f"❌ DTW计算错误: {e}")
        return 0.0


def compute_similarity(seq1, seq2, window_step=5):
    """使用滑动窗口和DTW计算用户动作与标准动作的相似度"""
    scores = []
    for angle_name in angle_defs:
        user_seq = seq1[angle_name]
        std_seq = seq2[angle_name]
        best_score = 0.0
        if len(user_seq) < len(std_seq):
            continue
        for i in range(0, len(user_seq) - len(std_seq) + 1, window_step):
            user_segment = user_seq[i: i + len(std_seq)]
            std_segment = std_seq
            score = calculate_dtw_similarity(user_segment, std_segment)
            best_score = max(best_score, score)
        scores.append(best_score)
    return sum(scores) / len(scores) if scores else 0.0


def normalize_sequence(sequence, target_len=50):
    """插值序列到固定长度"""
    seq_array = np.array(sequence, dtype=np.float32)
    if len(seq_array) < 2:
        return np.zeros(target_len, dtype=np.float32)
    x = np.linspace(0, 1, len(seq_array))
    x_new = np.linspace(0, 1, target_len)
    interp_func = interp1d(x, seq_array, kind='linear', fill_value="extrapolate")
    return interp_func(x_new)


def prepare_lstm_input(angles, seq_len=50, scaler=None):
    """准备LSTM输入数据：插值并标准化"""
    input_data = []
    for angle_name in angle_defs:
        angle_seq = normalize_sequence(angles[angle_name], seq_len)
        input_data.append(angle_seq)
    input_data = np.stack(input_data, axis=1)
    if scaler is not None:
        input_data = scaler.transform(input_data)
    return torch.tensor(input_data, dtype=torch.float32).unsqueeze(0)


def load_standard_actions():
    """从MySQL数据库加载标准动作的角度序列"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="715131",
            database="action_db"
        )
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT action_id, name FROM action WHERE is_standard = TRUE")
        actions = {}
        for row in cursor.fetchall():
            actions[row['name']] = {k: [] for k in angle_defs}
            action_id = row['action_id']

            cursor.execute("""
                SELECT af.frame_number, fa.angle_name, fa.angle_value
                FROM action_frame af
                JOIN frame_angle fa ON af.frame_id = fa.frame_id
                WHERE af.action_id = %s
                ORDER BY af.frame_number
            """, (action_id,))

            frame_angles = defaultdict(dict)
            for r in cursor.fetchall():
                frame_angles[r['frame_number']][r['angle_name']] = r['angle_value']

            for frame_num in sorted(frame_angles):
                for angle_name in angle_defs:
                    value = frame_angles[frame_num].get(angle_name, 0.0)
                    actions[row['name']][angle_name].append(value)

        return actions

    except mysql.connector.Error as e:
        print(f"❌ 数据库错误: {e}")
        return {}
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def analyze_accuracy(user_seq, std_seq, smooth_ae, scaler, seq_len=50, window_step=5):
    """使用LSTM自编码器编码比较角度准确性"""
    smooth_ae.eval()
    cos_sim = nn.CosineSimilarity(dim=1, eps=1e-6)
    best_score = 0.0
    std_input = prepare_lstm_input(std_seq, seq_len, scaler)
    _, std_embed = smooth_ae(std_input)
    user_angles = {k: user_seq[k] for k in angle_defs}
    if len(user_seq[next(iter(user_seq))]) < seq_len:
        return 0.0
    for i in range(0, len(user_seq[next(iter(user_seq))]) - seq_len + 1, window_step):
        segment = {k: v[i:i + seq_len] for k, v in user_angles.items()}
        user_input = prepare_lstm_input(segment, seq_len, scaler)
        _, user_embed = smooth_ae(user_input)
        score = cos_sim(user_embed, std_embed).item()
        best_score = max(best_score, score)
    return max(0.0, best_score) * 100


def analyze_completeness(user_seq, std_seq, complete_lstm, scaler, seq_len=50):
    """使用LSTM阶段分类评估动作完整性"""
    complete_lstm.eval()
    if not user_seq or not std_seq:
        return 0.0
    user_input = prepare_lstm_input(user_seq, seq_len, scaler)
    stage_logits = complete_lstm(user_input)
    stage_probs = F.softmax(stage_logits, dim=1)
    complete_prob = stage_probs[0, 1].item()
    return complete_prob * 100


def analyze_smoothness(user_seq, smooth_ae, scaler, seq_len=50):
    """使用LSTM自编码器评估动作流畅性"""
    smooth_ae.eval()
    user_input = prepare_lstm_input(user_seq, seq_len, scaler)
    reconstructed, _ = smooth_ae(user_input)
    mse = F.mse_loss(reconstructed, user_input).item()
    smoothness = max(0.0, 1.0 - mse / 100.0)
    return smoothness * 100


def analyze_stability(user_seq, stab_pred, scaler, seq_len=50):
    """使用LSTM预测器评估动作稳定性"""
    stab_pred.eval()
    user_input = prepare_lstm_input(user_seq, seq_len, scaler)
    predicted = stab_pred(user_input[:, :-1, :])
    target = user_input[:, 1:, :]
    mse = F.mse_loss(predicted, target).item()
    stability = max(0.0, 1.0 - mse / 100.0)
    return stability * 100


def compute_action_quality(user_seq, standard_seq, complete_lstm, smooth_ae, stab_pred, scaler):
    """计算动作质量综合评分"""
    angle_accuracy = analyze_accuracy(user_seq, standard_seq, smooth_ae, scaler)
    completeness = analyze_completeness(user_seq, standard_seq, complete_lstm, scaler)
    smoothness = analyze_smoothness(user_seq, smooth_ae, scaler)
    stability = analyze_stability(user_seq, stab_pred, scaler)
    total_score = (angle_accuracy * 0.4 + completeness * 0.3 + smoothness * 0.3)
    return {
        "angle_accuracy": angle_accuracy,
        "completeness": completeness,
        "smoothness": smoothness,
        "stability": stability,
        "total_score": total_score
    }


def match_user_action(user_video_path, model_path="yolov8s-pose.pt"):
    """主函数：匹配用户视频动作与标准动作，并计算质量评分"""
    print(f"\n🔍 分析视频: {user_video_path}")
    try:
        yolo_model = YOLO(model_path)
    except Exception as e:
        print(f"❌ 加载YOLO模型失败: {e}")
        return None, 0.0

    user_keypoints = extract_keypoints(user_video_path, yolo_model)
    if not user_keypoints:
        print("❌ 无法提取关键点")
        return None, 0.0

    sequence = get_angle_sequence(user_keypoints)
    if not sequence:
        print("❌ 无法计算关键点序列")
        return None, 0.0

    standard_actions = load_standard_actions()
    if not standard_actions:
        print("❌ 无标准动作可匹配")
        return None, 0.0

    complete_lstm = CompletenessLSTM(input_dim=4, hidden_dim=128, num_layers=2, num_stages=2)
    smooth_ae = SmoothnessAutoencoder(input_dim=4, hidden_dim=64, num_layers=1)
    stab_pred = StabilityPredictor(input_dim=4, hidden_dim=64, num_layers=1)

    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)  # 上一级目录
    marking_system_dir = os.path.join(parent_dir, "marking_system")  # 上一级目录/marking_system

    try:
        # 加载模型和 scaler
        complete_lstm.load_state_dict(torch.load(os.path.join(marking_system_dir, "completeness_lstm.pth")))
        smooth_ae.load_state_dict(torch.load(os.path.join(marking_system_dir, "smoothness_ae.pth")))
        stab_pred.load_state_dict(torch.load(os.path.join(marking_system_dir, "stability_pred.pth")))
        with open(os.path.join(marking_system_dir, "scaler.pkl"), 'rb') as f:
            scaler = pickle.load(f)
    except Exception as e:
        print(f"❌ 加载模型或scaler失败: {e}")
        return None, 0.0

    complete_lstm.eval()
    smooth_ae.eval()
    stab_pred.eval()

    best_match, best_score = None, -1.0
    for action_name, std_angles in standard_actions.items():
        score = compute_similarity(sequence, std_angles) * 100
        print(f"  {action_name:<20} 匹配度: {score:.2f}%")
        if score > best_score:
            best_score, best_match = score, action_name

    if best_match is None:
        print("\n❌ 无动作可匹配")
        return None, 0.0
    print(f"\n✅ 最佳匹配动作: 【{best_match}】 匹配度: {best_score:.2f}%")

    print("--------------------------------------")

    standard_seq = standard_actions[best_match]
    quality_scores = compute_action_quality(sequence, standard_seq, complete_lstm, smooth_ae, stab_pred, scaler)
    print("🧾 动作质量评分：")
    print(f"综合得分：{quality_scores['total_score']:.1f}/100")
    print("分项指标：")
    print(f"  - 🎯 角度准确性：{quality_scores['angle_accuracy']:.1f}/100")
    print(f"  - 🧩 动作完整性：{quality_scores['completeness']:.1f}/100")
    print(f"  - 🌊 动作流畅性：{quality_scores['smoothness']:.1f}/100")
    print(f"  - 🪨 动作稳定性：{quality_scores['stability']:.1f}/100")

    # 将结果写入txt文件
    result_txt = f"""
✅ 最佳匹配动作: 【{best_match}】 匹配度: {best_score:.2f}%
--------------------------------------
🧾 动作质量评分：
综合得分：{quality_scores['total_score']:.1f}/100
分项指标：
  - 🎯 角度准确性：{quality_scores['angle_accuracy']:.1f}/100
  - 🧩 动作完整性：{quality_scores['completeness']:.1f}/100
  - 🌊 动作流畅性：{quality_scores['smoothness']:.1f}/100
  - 🪨 动作稳定性：{quality_scores['stability']:.1f}/100
"""

    # 获取当前脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    result_file = os.path.join(script_dir, "LocalVideo.txt")

    try:
        with open(result_file, 'w', encoding='utf-8') as f:
            f.write(result_txt)
        print(f"\n📄 分析结果已保存到: {result_file}")
    except Exception as e:
        print(f"\n❌ 无法保存结果文件: {e}")

    return best_match, quality_scores['total_score']


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("请提供视频文件路径作为参数")
        sys.exit(1)

    video_path = sys.argv[1]
    match_user_action(video_path)
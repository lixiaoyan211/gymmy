import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import cv2
import mysql.connector
import numpy as np
import math
from ultralytics import YOLO
from collections import defaultdict
from scipy.interpolate import interp1d
from sklearn.preprocessing import StandardScaler
import pickle
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from dtaidistance import dtw  # 用于DTW计算

# 定义角度
angle_defs = {
    "left_elbow": [5, 7, 9],
    "right_elbow": [6, 8, 10],
    "left_knee": [11, 13, 15],
    "right_knee": [12, 14, 16]
}

# LSTM模型：用于完整性（修改为两阶段判断）
class CompletenessLSTM(nn.Module):
    def __init__(self, input_dim=4, hidden_dim=128, num_layers=2, num_stages=2):
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=num_layers, batch_first=True, dropout=0.3)
        self.fc_stage = nn.Linear(hidden_dim, num_stages)  # 阶段分类（改为2个输出）

    def forward(self, x):
        out, _ = self.lstm(x)
        stage_logits = self.fc_stage(out[:, -1, :])  # 最后时间步的阶段分类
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
        return reconstructed, encoded[:, -1, :]  # 返回重构序列和最后编码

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
    """从视频中提取人体关键点，使用YOLOv8姿势估计模型"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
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
        return 1 / (1 + dist)  # 将DTW距离转换为相似度分数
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
            continue  # 如果用户序列短于标准序列，跳过
        for i in range(0, len(user_seq) - len(std_seq) + 1, window_step):
            user_segment = user_seq[i: i + len(std_seq)]
            std_segment = std_seq
            score = calculate_dtw_similarity(user_segment, std_segment)
            best_score = max(best_score, score)
        scores.append(best_score)
    return sum(scores) / len(scores) if scores else 0.0

def normalize_sequence(sequence, target_len=50):
    """插值序列到固定长度并归一化"""
    seq_array = np.array(sequence, dtype=np.float32)
    if len(seq_array) < 2:
        return np.zeros(target_len, dtype=np.float32)
    x = np.linspace(0, 1, len(seq_array))
    x_new = np.linspace(0, 1, target_len)
    interp_func = interp1d(x, seq_array, kind='linear', fill_value="extrapolate")
    return interp_func(x_new)

def prepare_lstm_input(angles, seq_len=50, scaler=None, fit_scaler=False):
    """准备LSTM输入数据：插值并标准化"""
    input_data = []
    for angle_name in angle_defs:
        angle_seq = normalize_sequence(angles[angle_name], seq_len)
        input_data.append(angle_seq)
    input_data = np.stack(input_data, axis=1)  # [seq_len, 4]
    if fit_scaler and scaler is not None:
        input_data = scaler.fit_transform(input_data)
    elif scaler is not None:
        # 确保scaler已拟合
        if not hasattr(scaler, 'mean_'):
            raise ValueError("Scaler未拟合，请先拟合scaler或检查scaler.pkl文件")
        input_data = scaler.transform(input_data)
    return torch.tensor(input_data, dtype=torch.float32).unsqueeze(0)  # [1, seq_len, 4]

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

def train_lstm_models(complete_lstm, smooth_ae, stab_pred, standard_actions, epochs=50, model_paths=None):
    """训练LSTM模型、自编码器和预测器"""
    if model_paths is None:
        model_paths = {
            'complete': 'completeness_lstm.pth',
            'smooth': 'smoothness_ae.pth',
            'stab': 'stability_pred.pth'
        }
    optimizer_complete = optim.Adam(complete_lstm.parameters(), lr=0.001)
    optimizer_smooth = optim.Adam(smooth_ae.parameters(), lr=0.001)
    optimizer_stab = optim.Adam(stab_pred.parameters(), lr=0.001)
    mse_loss = nn.MSELoss()
    scaler = StandardScaler()
    seq_len = 50

    print("⏳ 开始训练LSTM模型...")
    # 拟合标准化器
    all_data = []
    for action_name, angles in standard_actions.items():
        input_data = []
        for angle_name in angle_defs:
            angle_seq = normalize_sequence(angles[angle_name], seq_len)
            input_data.append(angle_seq)
        input_data = np.stack(input_data, axis=1)  # [seq_len, 4]
        all_data.append(input_data)
    if all_data:
        all_data = np.concatenate(all_data, axis=0)
        scaler.fit(all_data)  # 拟合scaler
    else:
        print("❌ 无标准动作数据可用于拟合scaler")
        return scaler

    for epoch in range(epochs):
        total_loss = 0
        for action_name, angles in standard_actions.items():
            anchor_input = prepare_lstm_input(angles, seq_len, scaler)

            # 训练完整性LSTM
            stage_logits = complete_lstm(anchor_input)
            stage_labels = torch.tensor([1], dtype=torch.long)  # 标准动作假设为完整（1）
            stage_loss = F.cross_entropy(stage_logits, stage_labels)

            optimizer_complete.zero_grad()
            stage_loss.backward()
            optimizer_complete.step()

            # 训练自编码器（流畅性和角度准确性）
            reconstructed, _ = smooth_ae(anchor_input)
            loss_smooth = mse_loss(reconstructed, anchor_input)

            optimizer_smooth.zero_grad()
            loss_smooth.backward()
            optimizer_smooth.step()

            # 训练预测器（稳定性）
            predicted = stab_pred(anchor_input[:, :-1, :])
            target = anchor_input[:, 1:, :]
            loss_stab = mse_loss(predicted, target)

            optimizer_stab.zero_grad()
            loss_stab.backward()
            optimizer_stab.step()

            total_loss += (stage_loss.item() + loss_smooth.item() + loss_stab.item())

        if (epoch + 1) % 10 == 0:
            print(f"Epoch {epoch + 1}, Total Loss: {total_loss / len(standard_actions):.4f}")

    # 保存模型和标准化器
    torch.save(complete_lstm.state_dict(), model_paths['complete'])
    torch.save(smooth_ae.state_dict(), model_paths['smooth'])
    torch.save(stab_pred.state_dict(), model_paths['stab'])
    with open('scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    print(f"✅ 模型已保存至: {model_paths}")
    return scaler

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
        segment = {k: v[i:i+seq_len] for k, v in user_angles.items()}
        user_input = prepare_lstm_input(segment, seq_len, scaler)
        _, user_embed = smooth_ae(user_input)
        score = cos_sim(user_embed, std_embed).item()
        best_score = max(best_score, score)
    return max(0.0, best_score) * 100

def analyze_completeness(user_seq, std_seq, complete_lstm, scaler, seq_len=50):
    """使用LSTM阶段分类评估动作完整性（改为两阶段判断）"""
    complete_lstm.eval()
    if not user_seq or not std_seq:
        return 0.0
    user_input = prepare_lstm_input(user_seq, seq_len, scaler)
    stage_logits = complete_lstm(user_input)
    stage_probs = F.softmax(stage_logits, dim=1)
    complete_prob = stage_probs[0, 1].item()  # 取“完整”（1）的概率
    return complete_prob * 100

def analyze_smoothness(user_seq, smooth_ae, scaler, seq_len=50):
    """使用LSTM自编码器评估动作流畅性"""
    smooth_ae.eval()
    user_input = prepare_lstm_input(user_seq, seq_len, scaler)
    reconstructed, _ = smooth_ae(user_input)
    mse = F.mse_loss(reconstructed, user_input).item()
    smoothness = max(0.0, 1.0 - mse / 100.0)  # 归一化
    return smoothness * 100

def analyze_stability(user_seq, stab_pred, scaler, seq_len=50):
    """使用LSTM预测器评估动作稳定性"""
    stab_pred.eval()
    user_input = prepare_lstm_input(user_seq, seq_len, scaler)
    predicted = stab_pred(user_input[:, :-1, :])
    target = user_input[:, 1:, :]
    mse = F.mse_loss(predicted, target).item()
    stability = max(0.0, 1.0 - mse / 100.0)  # 归一化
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
    print("⏳ 加载 YOLO 模型...")
    try:
        yolo_model = YOLO(model_path)
    except Exception as e:
        print(f"❌ 加载YOLO模型失败: {e}")
        return None, 0.0

    print("⏳ 提取关键点...")
    user_keypoints = extract_keypoints(user_video_path, yolo_model)
    if not user_keypoints:
        print("❌ 无法提取关键点")
        return None, 0.0

    print("⏳ 计算关键点序列...")
    sequence = get_angle_sequence(user_keypoints)
    if not sequence:
        print("❌ 无法计算关键点序列")
        return None, 0.0

    print("⏳ 加载标准动作数据...")
    standard_actions = load_standard_actions()
    if not standard_actions:
        print("❌ 无标准动作可匹配")
        return None, 0.0

    print("⏳ 初始化 LSTM 模型...")
    complete_lstm = CompletenessLSTM(input_dim=4, hidden_dim=128, num_layers=2, num_stages=2)
    smooth_ae = SmoothnessAutoencoder(input_dim=4, hidden_dim=64, num_layers=1)
    stab_pred = StabilityPredictor(input_dim=4, hidden_dim=64, num_layers=1)
    scaler = StandardScaler()
    model_paths = {
        'complete': 'completeness_lstm.pth',
        'smooth': 'smoothness_ae.pth',
        'stab': 'stability_pred.pth'
    }

    # 检查是否已存在训练好的模型
    if all(os.path.exists(path) for path in model_paths.values()) and os.path.exists('scaler.pkl'):
        print(f"⏳ 加载预训练模型...")
        complete_lstm.load_state_dict(torch.load(model_paths['complete']))
        smooth_ae.load_state_dict(torch.load(model_paths['smooth']))
        stab_pred.load_state_dict(torch.load(model_paths['stab']))
        try:
            with open('scaler.pkl', 'rb') as f:
                scaler = pickle.load(f)
            # 验证scaler是否已拟合
            if not hasattr(scaler, 'mean_'):
                print("⚠️ scaler.pkl 未正确拟合，将重新训练模型...")
                scaler = train_lstm_models(complete_lstm, smooth_ae, stab_pred, standard_actions, model_paths=model_paths)
        except Exception as e:
            print(f"❌ 加载scaler.pkl失败: {e}，将重新训练模型...")
            scaler = train_lstm_models(complete_lstm, smooth_ae, stab_pred, standard_actions, model_paths=model_paths)
    else:
        print("⚠️ 未找到预训练模型或scaler，将进行训练...")
        scaler = train_lstm_models(complete_lstm, smooth_ae, stab_pred, standard_actions, model_paths=model_paths)

    complete_lstm.eval()
    smooth_ae.eval()
    stab_pred.eval()

    print("⏳ 执行动作匹配...")
    best_match, best_score = None, -1.0
    for action_name, std_angles in standard_actions.items():
        score = compute_similarity(sequence, std_angles)  # 使用DTW计算匹配度
        score = score * 100  # 转换为百分比
        print(f"  {action_name:<20} 匹配度: {score:.2f}%")
        if score > best_score:
            best_score, best_match = score, action_name

    if best_match is None:
        print("\n❌ 无动作可匹配")
        return None, 0.0
    print(f"\n✅ 最佳匹配动作: 【{best_match}】 匹配度: {best_score:.2f}%")

    print("--------------------------------------")

    # 计算动作质量评分
    standard_seq = standard_actions[best_match]
    quality_scores = compute_action_quality(sequence, standard_seq, complete_lstm, smooth_ae, stab_pred, scaler)
    print("🧾 动作质量评分：")
    print(f"综合得分：{quality_scores['total_score']:.1f}/100")
    print("分项指标：")
    print(f"  - 🎯 角度准确性：{quality_scores['angle_accuracy']:.1f}/100")
    print(f"  - 🧩 动作完整性：{quality_scores['completeness']:.1f}/100")
    print(f"  - 🌊 动作流畅性：{quality_scores['smoothness']:.1f}/100")
    print(f"  - 🪨 动作稳定性：{quality_scores['stability']:.1f}/100")

    return best_match, quality_scores['total_score']

if __name__ == "__main__":
    video_path = "user_video.mp4"
    match_user_action(video_path)
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import cv2
import mysql.connector
import numpy as np
import math
from ultralytics import YOLO
from dtaidistance import dtw
from collections import defaultdict

# ✅ 定义角度
angle_defs = {
    "left_elbow": [5, 7, 9],
    "right_elbow": [6, 8, 10],
    "left_knee": [11, 13, 15],
    "right_knee": [12, 14, 16]
}

def valid_keypoint(x, y, width, height):
    return 0 < x < width and 0 < y < height

def extract_keypoints(video_path, model):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ 无法打开视频文件: {video_path}")
        return []

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    keypoints_all_frames = []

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

    cap.release()
    return keypoints_all_frames

def calculate_angle(p1, p2, p3):
    def vec(a, b):
        return [a[0] - b[0], a[1] - b[1]]

    v1, v2 = vec(p1, p2), vec(p3, p2)
    dot = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 == 0 or mag2 == 0:
        return 0.0
    angle = math.acos(min(1.0, max(-1.0, dot / (mag1 * mag2))))
    return math.degrees(angle)

def get_angle_sequence(keypoints_frames):
    angle_sequences = {k: [] for k in angle_defs}
    for frame in keypoints_frames:
        for angle_name, (a, b, c) in angle_defs.items():
            if frame[a] == (0.0, 0.0) or frame[b] == (0.0, 0.0) or frame[c] == (0.0, 0.0):
                angle_sequences[angle_name].append(0.0)
            else:
                angle_sequences[angle_name].append(calculate_angle(frame[a], frame[b], frame[c]))
    return angle_sequences

def load_standard_actions():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="123456",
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

def calculate_dtw_similarity(user_seq, std_seq):
    user_valid = [x for x in user_seq if x > 1e-6]
    std_valid = [x for x in std_seq if x > 1e-6]

    if not user_valid or not std_valid:
        return 0.0

    user_arr = np.array([float(x) for x in user_valid])
    std_arr = np.array([float(x) for x in std_valid])

    user_norm = (user_arr - user_arr.min()) / (np.ptp(user_arr) + 1e-6)
    std_norm = (std_arr - std_arr.min()) / (np.ptp(std_arr) + 1e-6)

    distance = dtw.distance(user_norm, std_norm)
    return 1 / (1 + distance)

def match_user_action(user_video_path, model):
    print(f"\n🔍 分析视频: {user_video_path}")
    print("⏳ 提取关键点中...")
    user_keypoints = extract_keypoints(user_video_path, model)
    if not user_keypoints:
        print("❌ 无法提取关键点")
        return

    print("⏳ 计算角度序列...")
    user_angles = get_angle_sequence(user_keypoints)

    print("⏳ 加载标准动作数据...")
    standard_actions = load_standard_actions()
    if not standard_actions:
        print("❌ 无标准动作可匹配")
        return

    print("⏳ 执行DTW匹配...")
    best_match, best_score = None, 0.0
    for action_name, std_angles in standard_actions.items():
        scores = [calculate_dtw_similarity(user_angles[k], std_angles[k]) for k in angle_defs]
        avg_score = sum(scores) / len(scores)
        print(f"  {action_name:<20} 匹配度: {avg_score:.2%}")
        if avg_score > best_score:
            best_score, best_match = avg_score, action_name

    print(f"\n✅ 最佳匹配动作: 【{best_match}】 匹配度: {best_score:.2%}")
    return best_match, best_score

if __name__ == "__main__":
    model = YOLO("yolov8s-pose.pt")
    video_path = "测试文件\深蹲.mp4"
    match_user_action(video_path, model)

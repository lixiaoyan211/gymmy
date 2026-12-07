# -*- coding: utf-8 -*-
import cv2
import numpy as np
import logging
import time
from ultralytics import YOLO
from PyQt5 import QtCore

# 关闭YOLO的日志输出
logging.getLogger('ultralytics').setLevel(logging.WARNING)

# 关键点连线定义（符合 COCO 格式的 17 个关键点）
skeleton = [
    (5, 6), (5, 7), (6, 8), (7, 9), (8, 10),  # 上半身
    (5, 11), (6, 12), (11, 12), (11, 13), (12, 14), (13, 15), (14, 16)  # 下半身
]


class PoseDetectionThread(QtCore.QThread):
    """用于在后台运行姿态检测的线程"""
    frame_ready = QtCore.pyqtSignal(np.ndarray)  # 信号，用于发送处理后的帧
    stats_updated = QtCore.pyqtSignal(dict)  # 信号，用于发送统计数据

    def __init__(self, video_source=0):
        super().__init__()
        self.model = YOLO('yolov8s-pose.pt')  # 加载模型
        self.running = False
        self.video_source = video_source  # 0表示摄像头，文件路径表示视频文件
        self.is_video_file = isinstance(video_source, str)

        # 统计数据
        self.start_time = 0
        self.action_count = 0
        self.last_action_time = 0
        self.action_interval = 2  # 动作间隔时间(秒)

        # 视频文件相关属性
        self.video_fps = 0
        self.video_duration = 0
        self.video_frame_count = 0

    def run(self):
        """线程主循环"""
        cap = cv2.VideoCapture(self.video_source)
        if not cap.isOpened():
            print("❌ 无法打开视频源！")
            return

        self.running = True
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # 如果是视频文件，获取总帧数和FPS
        if self.is_video_file:
            self.video_frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.video_fps = cap.get(cv2.CAP_PROP_FPS)
            self.video_duration = self.video_frame_count / self.video_fps if self.video_fps > 0 else 0

        self.start_time = time.time()
        last_frame_time = self.start_time

        while self.running:
            ret, frame = cap.read()
            if not ret:
                if self.is_video_file:
                    # 如果是视频文件，循环播放
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    self.start_time = time.time()  # 重置开始时间
                    last_frame_time = self.start_time
                    self.action_count = 0  # 重置动作计数
                    continue
                else:
                    break

            # 计算当前时间
            current_time = time.time()
            elapsed_time = current_time - self.start_time

            # YOLOv8-Pose 推理
            results = self.model(frame, imgsz=640, conf=0.5, device='0', verbose=False)

            # 处理关键点
            keypoints = self.process_results(results, width, height)
            if keypoints is not None:
                frame_with_keypoints = self.draw_keypoints(frame, keypoints)
                # 检测动作
                self.detect_action(current_time)
            else:
                frame_with_keypoints = frame.copy()

            # 计算消耗的卡路里 (假设每个动作消耗0.5卡路里)
            calories = self.action_count * 0.5

            # 发送统计数据
            stats = {
                'elapsed_time': elapsed_time if not self.is_video_file else elapsed_time % self.video_duration,
                'action_count': self.action_count,
                'calories': calories,
                'wrong_actions': max(0, self.action_count - 5)  # 假设正确动作是5个
            }
            self.stats_updated.emit(stats)

            # 发送处理后的帧
            self.frame_ready.emit(frame_with_keypoints)

            # 控制帧率
            if self.is_video_file and self.video_fps > 0:
                time_to_wait = 1.0 / self.video_fps - (time.time() - last_frame_time)
                if time_to_wait > 0:
                    time.sleep(time_to_wait)
            last_frame_time = time.time()

        cap.release()

    def detect_action(self, current_time):
        """检测动作并计数"""
        if current_time - self.last_action_time > self.action_interval:
            self.action_count += 1
            self.last_action_time = current_time

    def stop(self):
        """停止线程"""
        self.running = False
        self.wait()

    def process_results(self, results, width, height):
        """处理 YOLOv8 关键点结果，防止空结果"""
        keypoints = []
        if len(results[0].keypoints) == 0:  # 检测到空结果
            return None
        try:
            keypoints = results[0].keypoints.xy[0].cpu().numpy()  # 提取关键点坐标
            if len(keypoints) != 17:  # 关键点数量异常
                print(f"⚠️  关键点数量异常: 发现 {len(keypoints)} 个关键点，应为 17 个！")
                return None
        except Exception as e:
            print(f"❌  关键点解析失败: {e}")
            return None

        # 过滤无效关键点，确保坐标合法
        valid_points = []
        for (x, y) in keypoints:
            if self.valid_keypoint(x, y, width, height):
                valid_points.append((x, y))
            else:
                valid_points.append((None, None))  # 无效点标记
        return np.array(valid_points)

    def valid_keypoint(self, x, y, width, height):
        """检查关键点是否在有效区域内"""
        return 0 < x < width and 0 < y < height

    def draw_keypoints(self, frame, keypoints):
        """绘制关键点和骨架"""
        frame_copy = frame.copy()

        # 绘制骨架
        for (i, j) in skeleton:
            if keypoints[i] is not None and keypoints[j] is not None:
                x1, y1 = keypoints[i]
                x2, y2 = keypoints[j]
                if x1 is not None and x2 is not None:
                    cv2.line(frame_copy, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

        # 绘制关键点
        for (x, y) in keypoints:
            if x is not None and y is not None:
                cv2.circle(frame_copy, (int(x), int(y)), 5, (0, 0, 255), -1)

        return frame_copy
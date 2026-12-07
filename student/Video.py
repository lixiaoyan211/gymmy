# Video.py
from PyQt5 import QtCore, QtGui, QtWidgets
import numpy as np
import cv2
import time
import os
import subprocess
from pose_detection import PoseDetectionThread
from threading import Thread


class VideoPage(QtWidgets.QWidget):
    analysis_text_updated = QtCore.pyqtSignal(str)  # 新增信号

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()

        # 姿态检测线程
        self.pose_thread = None
        self.current_video_source = 0  # 默认使用摄像头
        self.is_video_file = False  # 标记是否是视频文件
        self.analysis_thread = None  # 用于后台分析视频的线程

        # 连接信号
        self.analysis_text_updated.connect(self.update_analysis_text)

        # 右键菜单
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def setup_ui(self):
        """设置界面UI"""
        self.setObjectName("VideoPage")
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        # 主内容区域
        self.content_widget = QtWidgets.QWidget()
        self.content_layout = QtWidgets.QHBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(15)
        self.main_layout.addWidget(self.content_widget)

        # 左侧视频区域 (60%宽度)
        self.setup_video_section()

        # 右侧数据区域 (40%宽度)
        self.setup_data_section()

    def setup_video_section(self):
        """设置视频区域"""
        self.video_frame = QtWidgets.QFrame()
        self.video_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)
        self.video_layout = QtWidgets.QVBoxLayout(self.video_frame)
        self.video_layout.setContentsMargins(0, 0, 0, 0)
        self.video_layout.setSpacing(10)

        # 视频标题
        self.video_title = QtWidgets.QLabel("实时姿态检测")
        self.video_title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
            }
        """)
        self.video_layout.addWidget(self.video_title)

        # 视频显示区域
        self.video_stack = QtWidgets.QStackedLayout()

        # 初始状态按钮
        self.start_btn = QtWidgets.QPushButton()
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #f5f7fa;
                border: 2px dashed #d1d9e6;
                border-radius: 8px;
                min-height: 300px;
                font-size: 18px;
                color: #5e6c84;
            }
            QPushButton:hover {
                background-color: #ebf5ff;
                border-color: #4d90fe;
            }
        """)
        self.start_btn.setIcon(QtGui.QIcon.fromTheme("camera-web"))
        self.start_btn.setIconSize(QtCore.QSize(80, 80))
        self.start_btn.setText("点击开始姿态检测")
        self.start_btn.clicked.connect(self.toggle_pose_detection)

        # 视频标签
        self.video_label = QtWidgets.QLabel()
        self.video_label.setAlignment(QtCore.Qt.AlignCenter)
        self.video_label.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                border-radius: 8px;
            }
        """)
        self.video_label.setMinimumSize(640, 480)

        self.video_stack.addWidget(self.start_btn)
        self.video_stack.addWidget(self.video_label)

        self.video_layout.addLayout(self.video_stack)

        # 视频控制按钮
        self.control_frame = QtWidgets.QFrame()
        self.control_layout = QtWidgets.QHBoxLayout(self.control_frame)
        self.control_layout.setContentsMargins(0, 0, 0, 0)

        self.import_btn = QtWidgets.QPushButton("导入视频")
        self.import_btn.setStyleSheet("""
            QPushButton {
                background-color: #2c3e50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #357ae8;
            }
        """)
        self.import_btn.clicked.connect(self.import_video)

        self.control_layout.addStretch()
        self.control_layout.addWidget(self.import_btn)

        self.video_layout.addWidget(self.control_frame)

        self.content_layout.addWidget(self.video_frame, stretch=6)

    def setup_data_section(self):
        """设置数据统计区域"""
        self.data_frame = QtWidgets.QFrame()
        self.data_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)
        self.data_layout = QtWidgets.QVBoxLayout(self.data_frame)
        self.data_layout.setContentsMargins(15, 15, 15, 15)
        self.data_layout.setSpacing(15)

        # 分析报告
        self.analysis_title = QtWidgets.QLabel("动作分析")
        self.analysis_title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        self.data_layout.addWidget(self.analysis_title)

        self.analysis_text = QtWidgets.QTextBrowser()
        self.analysis_text.setStyleSheet("""
            QTextBrowser {
                background-color: #f8f9fa;
                border: 1px solid #d1d9e6;
                border-radius: 8px;
                padding: 10px;
                font-size: 20px;
            }
        """)
        self.analysis_text.setOpenExternalLinks(True)
        self.analysis_text.setHtml("<p>等待检测数据...</p>")
        self.data_layout.addWidget(self.analysis_text, stretch=1)

        self.content_layout.addWidget(self.data_frame, stretch=4)

    def show_context_menu(self, pos):
        """显示右键菜单"""
        if self.video_stack.currentIndex() == 1:  # 只有在视频显示时才显示菜单
            menu = QtWidgets.QMenu(self)
            menu.setStyleSheet("""
                QMenu {
                    background-color: white;
                    border: 1px solid #d1d9e6;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 5px 20px 5px 10px;
                }
                QMenu::item:selected {
                    background-color: #e8f0fe;
                    color: #1a73e8;
                }
            """)
            exit_action = menu.addAction("停止检测")
            action = menu.exec_(self.mapToGlobal(pos))
            if action == exit_action:
                self.stop_video()

    def stop_video(self):
        """停止视频并返回初始状态"""
        if self.pose_thread and self.pose_thread.isRunning():
            self.pose_thread.stop()
            self.pose_thread = None

        if self.analysis_thread and self.analysis_thread.is_alive():
            # 不能直接停止线程，只能等待它完成
            pass

        self.analysis_text.setHtml("<p>等待检测数据...</p>")
        self.video_stack.setCurrentIndex(0)  # 显示按钮
        self.start_btn.setText("点击开始姿态检测")
        self.current_video_source = 0  # 重置为摄像头
        self.is_video_file = False

    def import_video(self):
        """从本地导入视频文件"""
        options = QtWidgets.QFileDialog.Options()
        file_name, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv);;所有文件 (*)",
            options=options
        )

        if file_name:
            self.start_video_detection(file_name)
            self.is_video_file = True

            # 启动后台分析线程
            self.analysis_thread = Thread(target=self.analyze_video, args=(file_name,), daemon=True)
            self.analysis_thread.start()

    def analyze_video(self, video_path):
        """在后台分析视频并更新结果"""
        try:
            if not os.path.exists(video_path):
                raise FileNotFoundError(f"视频文件不存在: {video_path}")

            # 获取当前脚本所在目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            marking_system_dir = os.path.join(parent_dir, "marking_system")

            # 检查marking_system目录是否存在
            if not os.path.exists(marking_system_dir):
                raise FileNotFoundError(f"marking_system目录不存在: {marking_system_dir}")

            local_video_path = os.path.join(marking_system_dir, "LocalVideo.py")

            # 检查LocalVideo.py是否存在
            if not os.path.exists(local_video_path):
                raise FileNotFoundError(f"LocalVideo.py不存在: {local_video_path}")

            # 通知UI开始分析
            self.analysis_text_updated.emit("开始分析视频...")

            # 执行LocalVideo.py并传递视频路径
            subprocess.run(["python", local_video_path, video_path], check=True)

            # 读取生成的结果文件
            result_file = os.path.join(marking_system_dir, "LocalVideo.txt")

            # 等待文件生成并读取
            max_attempts = 10
            attempts = 0
            while attempts < max_attempts:
                if os.path.exists(result_file):
                    try:
                        with open(result_file, 'r', encoding='utf-8') as f:
                            result_content = f.read()

                        # 使用信号安全更新UI
                        self.analysis_text_updated.emit(result_content)
                        break
                    except Exception as e:
                        error_msg = f"读取结果文件失败: {e}"
                        self.analysis_text_updated.emit(error_msg)
                        break
                attempts += 1
                time.sleep(1)

            if attempts >= max_attempts:
                self.analysis_text_updated.emit("等待结果文件超时")

        except subprocess.CalledProcessError as e:
            error_msg = f"执行LocalVideo.py失败: {e}"
            self.analysis_text_updated.emit(error_msg)
        except Exception as e:
            error_msg = f"分析视频时出错: {str(e)}"
            self.analysis_text_updated.emit(error_msg)

    def update_analysis_text(self, content):
        """更新分析文本内容"""
        # 将换行符转换为HTML换行标签
        html_content = content.replace('\n', '<br>')
        # 保留原始文本中的空格和格式
        html_content = f"<pre style='font-family:Consolas,Monaco,Lucida Console,Liberation Mono,DejaVu Sans Mono,Bitstream Vera Sans Mono,Courier New, monospace;'>{html_content}</pre>"
        self.analysis_text.setHtml(html_content)

    def start_video_detection(self, source):
        """启动视频检测"""
        # 停止当前正在运行的检测
        if self.pose_thread and self.pose_thread.isRunning():
            self.pose_thread.stop()

        # 切换到视频显示模式
        self.video_stack.setCurrentIndex(1)
        self.current_video_source = source

        # 创建新的检测线程
        self.pose_thread = PoseDetectionThread(source)
        self.pose_thread.frame_ready.connect(self.update_video_frame)
        self.pose_thread.stats_updated.connect(self.update_stats)
        self.pose_thread.start()

        # 更新按钮文本
        self.start_btn.setText("点击停止姿态检测")

    def toggle_pose_detection(self):
        """切换姿态检测状态"""
        if self.pose_thread and self.pose_thread.isRunning():
            self.stop_video()
        else:
            self.start_video_detection(0)  # 0表示摄像头
            self.is_video_file = False

    def update_video_frame(self, frame):
        """更新视频帧显示"""
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qt_image = QtGui.QImage(frame.data, w, h, bytes_per_line, QtGui.QImage.Format_RGB888)
        pixmap = QtGui.QPixmap.fromImage(qt_image)

        # 缩放图像以适应标签大小
        label_size = self.video_label.size()
        scaled_pixmap = pixmap.scaled(
            label_size,
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation
        )
        self.video_label.setPixmap(scaled_pixmap)

    def update_stats(self, stats):
        """更新统计信息"""
        try:
            # 获取当前脚本所在目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            result_file = os.path.join(parent_dir, "marking_system", "LocalVideo.txt")

            # 检查结果文件是否存在
            if os.path.exists(result_file):
                with open(result_file, 'r', encoding='utf-8') as f:
                    # 读取内容并去除每行开头和结尾的空格
                    result_content = [line.strip() for line in f.readlines()]
                    # 重新组合为字符串
                    result_content = '\n'.join(result_content)

                # 将文本内容转换为HTML格式
                html_content = result_content.replace('\n', '<br>')
                analysis_content = f"""
                    <h3 style="text-align: left;">姿态检测结果</h3>
                    <div style="text-align: left;">
                    <pre style='font-family:Consolas,Monaco,Lucida Console,Liberation Mono,
                    DejaVu Sans Mono,Bitstream Vera Sans Mono,Courier New, monospace; 
                    text-align: left; margin: 0; padding: 0;'>
                    {html_content}
                    </pre>
                    </div>
                """
            else:
                analysis_content = """
                    <h3 style="text-align: left;">姿态检测结果</h3>
                    <p style="text-align: left;">正在等待分析结果...</p>
                """

            self.analysis_text.setHtml(analysis_content)
        except Exception as e:
            error_content = f"""
                <h3 style="text-align: left;">错误</h3>
                <p style="text-align: left;">读取分析结果时出错: {str(e)}</p>
            """
            self.analysis_text.setHtml(error_content)

    def closeEvent(self, event):
        """窗口关闭事件处理"""
        if self.pose_thread and self.pose_thread.isRunning():
            self.pose_thread.stop()
        event.accept()
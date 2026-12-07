from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QTableWidgetItem, QHeaderView
import datetime
import random


class FirstPage(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.avatar_path = ""
        self.setup_ui()

    def setup_ui(self):
        """设置首页UI"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 欢迎卡片
        welcome_card = QtWidgets.QFrame()
        welcome_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border-left: 4px solid #3498db;
            }
            QLabel {
                color: #333333;
            }
        """)
        welcome_layout = QtWidgets.QVBoxLayout(welcome_card)
        welcome_layout.setContentsMargins(20, 20, 20, 20)

        welcome_title = QtWidgets.QLabel("👋 欢迎回来！")
        welcome_title.setStyleSheet("font-size: 24px; font-weight: bold;")
        welcome_layout.addWidget(welcome_title)

        today = datetime.datetime.now().strftime("%Y年%m月%d日")
        welcome_text = QtWidgets.QLabel(f"今天是{today}，祝你有个愉快的训练日！")
        welcome_text.setStyleSheet("font-size: 14px; color: #7f8c8d;")
        welcome_layout.addWidget(welcome_text)

        layout.addWidget(welcome_card)

        # 个人信息和统计卡片
        stats_frame = QtWidgets.QFrame()
        stats_layout = QtWidgets.QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(15)

        # 个人信息卡片
        info_card = QtWidgets.QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        info_layout = QtWidgets.QVBoxLayout(info_card)
        info_layout.setContentsMargins(20, 20, 20, 20)

        info_title = QtWidgets.QLabel("👤 个人信息")
        info_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        info_layout.addWidget(info_title)

        # 头像区域
        avatar_frame = QtWidgets.QFrame()
        avatar_layout = QtWidgets.QVBoxLayout(avatar_frame)
        avatar_layout.setContentsMargins(0, 0, 0, 0)

        self.home_avatar = QtWidgets.QLabel()
        self.home_avatar.setFixedSize(120, 120)
        self.home_avatar.setStyleSheet("""
            QLabel {
                border-radius: 60px;
                background-color: #3498db;
                color: white;
                font-size: 48px;
                qproperty-alignment: AlignCenter;
                border: 2px solid #3498db;
            }
        """)
        self.home_avatar.setText("学")

        avatar_layout.addWidget(self.home_avatar, 0, QtCore.Qt.AlignHCenter)
        info_layout.addWidget(avatar_frame)

        # 基本信息
        self.user_info = QtWidgets.QLabel("")
        self.user_info.setStyleSheet("font-size: 18px; color: #333333; margin-top: 15px;")
        self.user_info.setAlignment(QtCore.Qt.AlignCenter)
        info_layout.addWidget(self.user_info)

        # Load initial info if exists
        self.update_info_display()

        stats_layout.addWidget(info_card, stretch=1)

        # 统计卡片
        stats_card = QtWidgets.QFrame()
        stats_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        stats_card_layout = QtWidgets.QVBoxLayout(stats_card)
        stats_card_layout.setContentsMargins(20, 20, 20, 20)

        stats_title = QtWidgets.QLabel("📊 训练统计")
        stats_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        stats_card_layout.addWidget(stats_title)

        # 统计指标
        metrics = [
            ("总训练次数", "128", "#3498db"),
            ("本月训练", "15", "#2ecc71"),
            ("平均得分", "86.5", "#e67e22"),
            ("最佳动作", "深蹲", "#9b59b6")
        ]

        for title, value, color in metrics:
            metric_frame = QtWidgets.QFrame()
            metric_layout = QtWidgets.QHBoxLayout(metric_frame)
            metric_layout.setContentsMargins(0, 10, 0, 10)

            title_label = QtWidgets.QLabel(title)
            title_label.setStyleSheet(f"font-size: 18px; color: {color};")
            metric_layout.addWidget(title_label)

            value_label = QtWidgets.QLabel(value)
            value_label.setStyleSheet("font-size: 18px; font-weight: bold;")
            metric_layout.addWidget(value_label, alignment=QtCore.Qt.AlignRight)

            stats_card_layout.addWidget(metric_frame)

        stats_layout.addWidget(stats_card, stretch=1)

        layout.addWidget(stats_frame)

        # 最近训练记录
        recent_frame = QtWidgets.QFrame()
        recent_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        recent_layout = QtWidgets.QVBoxLayout(recent_frame)
        recent_layout.setContentsMargins(20, 20, 20, 20)

        recent_title = QtWidgets.QLabel("⏱️ 最近训练")
        recent_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        recent_layout.addWidget(recent_title)

        # 简化版训练记录表格
        self.recent_table = QtWidgets.QTableWidget()
        self.recent_table.setColumnCount(4)
        self.recent_table.setHorizontalHeaderLabels(["日期", "动作", "评分", "详情"])
        self.recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.recent_table.setRowCount(5)

        records = [
            ["2023-06-15", "深蹲", "89", "查看"],
            ["2023-06-14", "俯卧撑", "76", "查看"],
            ["2023-06-13", "引体向上", "92", "查看"],
            ["2023-06-12", "平板支撑", "85", "查看"],
            ["2023-06-11", "深蹲", "81", "查看"]
        ]

        for row, record in enumerate(records):
            for col, data in enumerate(record):
                item = QTableWidgetItem(data)
                self.recent_table.setItem(row, col, item)

        recent_layout.addWidget(self.recent_table)

        layout.addWidget(recent_frame)

    def update_avatar(self, path):
        """更新头像，完全填充不留边"""
        # 加载原始图片
        original_pixmap = QtGui.QPixmap(path)

        # 创建一个与标签大小相同的方形pixmap
        size = min(self.home_avatar.width(), self.home_avatar.height())
        target_pixmap = QtGui.QPixmap(size, size)
        target_pixmap.fill(QtCore.Qt.transparent)

        # 缩放图片以完全覆盖目标区域
        scaled_pixmap = original_pixmap.scaled(
            size, size,
            QtCore.Qt.KeepAspectRatioByExpanding,
            QtCore.Qt.SmoothTransformation
        )

        # 创建圆形遮罩
        painter = QtGui.QPainter(target_pixmap)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)

        # 创建圆形路径
        path = QtGui.QPainterPath()
        path.addEllipse(0, 0, size, size)
        painter.setClipPath(path)

        # 计算居中绘制位置
        x = (scaled_pixmap.width() - size) / 2
        y = (scaled_pixmap.height() - size) / 2
        painter.drawPixmap(0, 0, scaled_pixmap, x, y, size, size)
        painter.end()

        self.home_avatar.setPixmap(target_pixmap)
        self.home_avatar.setText("")  # 移除"学"文字
        self.home_avatar.setStyleSheet("""
            QLabel {
                border-radius: %dpx;
                border: none;
            }
        """ % (size / 2))

    def update_info_display(self):
        """更新信息显示"""
        try:
            with open("information.txt", "r", encoding="utf-8") as f:
                info_lines = f.readlines()

            info_text = ""
            for line in info_lines:
                if "头像路径" in line:
                    path = line.split(": ")[1].strip()
                    if path:
                        self.update_avatar(path)
                else:
                    info_text += line

            self.user_info.setText(info_text)
        except FileNotFoundError:
            self.user_info.setText("学生用户\n普通会员\n2023年加入")
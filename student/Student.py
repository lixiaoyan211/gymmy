# -*- coding: utf-8 -*-

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog, QTableWidgetItem, QHeaderView, QMessageBox
from PyQt5.QtMultimedia import QCamera, QCameraInfo
from PyQt5.QtMultimediaWidgets import QCameraViewfinder
from PyQt5.QtMultimediaWidgets import QVideoWidget
from PyQt5.QtChart import QChart, QChartView, QPieSeries, QBarSeries, QBarSet, QBarCategoryAxis
import os
import random
import datetime


class StudentPage(QtWidgets.QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.setup_charts()
        self.load_sample_data()
        self.camera = None
        self.current_video_path = None

        # 设置深蓝色侧边栏样式
        self.setStyleSheet("""
            QWidget {
                font-family: 'Microsoft YaHei', Arial, sans-serif;
            }
            QLabel {
                color: #333333;
            }
            QPushButton {
                color: white;
                border-radius: 4px;
                padding: 5px;
                min-width: 80px;
            }
            QTableWidget {
                border: 1px solid #d9d9d9;
                background-color: white;
                alternate-background-color: #f5f7fa;
                gridline-color: #e0e0e0;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 5px;
                border: none;
            }
            QTabWidget::pane {
                border: none;
            }
            QTabBar::tab {
                background: #e0e0e0;
                color: #333;
                padding: 8px 15px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #3498db;
                color: white;
            }
        """)

    def setup_ui(self):
        """设置学生界面UI"""
        self.setObjectName("StudentPage")

        # 主水平布局
        self.main_layout = QtWidgets.QHBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 添加左侧菜单
        self.setup_left_menu()

        # 添加右侧主内容区
        self.setup_right_content()

    def setup_left_menu(self):
        """设置左侧功能菜单"""
        self.left_menu = QtWidgets.QFrame()
        self.left_menu.setFixedWidth(220)
        self.left_menu.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: none;
            }
            QPushButton {
                text-align: left;
                padding: 12px 20px;
                font-size: 14px;
                color: white;
                border: none;
                border-radius: 0;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:checked {
                background-color: #3498db;
            }
        """)
        self.main_layout.addWidget(self.left_menu)

        # 菜单布局
        menu_layout = QtWidgets.QVBoxLayout(self.left_menu)
        menu_layout.setContentsMargins(0, 20, 0, 20)
        menu_layout.setSpacing(5)

        # 添加用户信息区域
        user_info = QtWidgets.QFrame()
        user_info.setStyleSheet("background-color: #34495e; border-radius: 4px;")
        user_layout = QtWidgets.QVBoxLayout(user_info)
        user_layout.setContentsMargins(10, 10, 10, 10)

        self.user_avatar = QtWidgets.QLabel()
        self.user_avatar.setFixedSize(60, 60)
        self.user_avatar.setStyleSheet("""
            QLabel {
                border-radius: 30px;
                background-color: white;
            }
        """)

        # 加载并设置圆形头像图片
        try:
            pixmap = QtGui.QPixmap("图片/student_avatar.jpg")
            if pixmap.isNull():
                raise FileNotFoundError("图片加载失败")

            pixmap = pixmap.scaled(
                60, 60,
                QtCore.Qt.IgnoreAspectRatio,
                QtCore.Qt.SmoothTransformation
            )

            rounded = QtGui.QPixmap(60, 60)
            rounded.fill(QtCore.Qt.transparent)

            painter = QtGui.QPainter(rounded)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            path = QtGui.QPainterPath()
            path.addEllipse(0, 0, 60, 60)
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, pixmap)
            painter.end()

            self.user_avatar.setPixmap(rounded)

        except Exception as e:
            print(f"加载头像图片失败: {e}")
            default_pixmap = QtGui.QPixmap(60, 60)
            default_pixmap.fill(QtCore.Qt.transparent)
            painter = QtGui.QPainter(default_pixmap)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            painter.setBrush(QtGui.QBrush(QtGui.QColor("#3498db")))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawEllipse(0, 0, 60, 60)

            font = painter.font()
            font.setPixelSize(24)
            painter.setFont(font)
            painter.setPen(QtGui.QPen(QtCore.Qt.white))
            painter.drawText(default_pixmap.rect(), QtCore.Qt.AlignCenter, "学")
            painter.end()

            self.user_avatar.setPixmap(default_pixmap)

        self.user_name = QtWidgets.QLabel("学生用户")
        self.user_name.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.user_role = QtWidgets.QLabel("普通会员")
        self.user_role.setStyleSheet("color: #bdc3c7; font-size: 12px;")

        user_layout.addWidget(self.user_avatar, 0, QtCore.Qt.AlignHCenter)
        user_layout.addWidget(self.user_name, 0, QtCore.Qt.AlignHCenter)
        user_layout.addWidget(self.user_role, 0, QtCore.Qt.AlignHCenter)

        menu_layout.addWidget(user_info)
        menu_layout.addSpacing(20)

        # 添加菜单按钮组
        self.menu_buttons = QtWidgets.QButtonGroup(self)

        # 创建按钮列表 (文本, 图标路径)
        buttons_info = [
            ("首页", ""),
            ("动作分析", ""),
            ("历史记录", ""),
            ("作业任务", ""),
            ("个人信息", "")
        ]

        # 首页按钮
        self.home_btn = QtWidgets.QPushButton(buttons_info[0][0])
        self.home_btn.setCheckable(True)
        self.home_btn.setChecked(True)  # 设置为默认选中
        self.home_btn.clicked.connect(lambda: self.switch_content(0))
        menu_layout.addWidget(self.home_btn)
        self.menu_buttons.addButton(self.home_btn)

        # 动作分析按钮
        self.analysis_btn = QtWidgets.QPushButton(buttons_info[1][0])
        self.analysis_btn.setCheckable(True)
        self.analysis_btn.clicked.connect(lambda: self.switch_content(1))
        menu_layout.addWidget(self.analysis_btn)
        self.menu_buttons.addButton(self.analysis_btn)

        # 历史记录按钮
        self.history_btn = QtWidgets.QPushButton(buttons_info[2][0])
        self.history_btn.setCheckable(True)
        self.history_btn.clicked.connect(lambda: self.switch_content(2))
        menu_layout.addWidget(self.history_btn)
        self.menu_buttons.addButton(self.history_btn)

        # 作业任务按钮
        self.homework_btn = QtWidgets.QPushButton(buttons_info[3][0])
        self.homework_btn.setCheckable(True)
        self.homework_btn.clicked.connect(lambda: self.switch_content(3))
        menu_layout.addWidget(self.homework_btn)
        self.menu_buttons.addButton(self.homework_btn)

        # 个人信息按钮
        self.profile_btn = QtWidgets.QPushButton(buttons_info[4][0])
        self.profile_btn.setCheckable(True)
        self.profile_btn.clicked.connect(lambda: self.switch_content(4))
        menu_layout.addWidget(self.profile_btn)
        self.menu_buttons.addButton(self.profile_btn)

        # 添加底部退出按钮
        menu_layout.addStretch()
        logout_btn = QtWidgets.QPushButton("退出系统")
        logout_btn.clicked.connect(self.main_window.close)
        menu_layout.addWidget(logout_btn)

    def setup_right_content(self):
        """设置右侧内容区域"""
        self.right_content = QtWidgets.QFrame()
        self.right_content.setStyleSheet("""
            QFrame {
                background-color: #f5f7fa;
                border: none;
            }
        """)
        self.main_layout.addWidget(self.right_content)

        # 内容区域布局
        self.content_layout = QtWidgets.QVBoxLayout(self.right_content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)

        # 添加顶部标题栏
        self.setup_top_bar()

        # 添加主内容区
        self.setup_main_content()

    def setup_top_bar(self):
        """设置顶部标题栏"""
        self.top_bar = QtWidgets.QFrame()
        self.top_bar.setFixedHeight(60)
        self.top_bar.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom: 1px solid #d9d9d9;
            }
            QLabel {
                color: #333333;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        self.content_layout.addWidget(self.top_bar)

        # 标题栏布局
        top_layout = QtWidgets.QHBoxLayout(self.top_bar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        # 标题
        self.title_label = QtWidgets.QLabel("首页")
        top_layout.addWidget(self.title_label)

        # 用户信息
        user_frame = QtWidgets.QFrame()
        user_layout = QtWidgets.QHBoxLayout(user_frame)
        user_layout.setContentsMargins(0, 0, 0, 0)
        user_layout.setSpacing(10)

        user_avatar = QtWidgets.QPushButton()
        user_avatar.setFixedSize(36, 36)
        user_avatar.setStyleSheet("""
            QPushButton {
                border-radius: 18px;
                background-color: #3498db;
                color: white;
                font-size: 16px;
            }
        """)
        user_avatar.setText("学")
        user_layout.addWidget(user_avatar)

        user_name = QtWidgets.QLabel("学生用户")
        user_layout.addWidget(user_name)

        top_layout.addWidget(user_frame, alignment=QtCore.Qt.AlignRight)

    def setup_main_content(self):
        """设置主内容区"""
        self.content_stack = QtWidgets.QStackedWidget()
        self.content_layout.addWidget(self.content_stack)

        # 添加首页页面
        self.setup_home_page()

        # 添加动作分析页面
        self.setup_analysis_page()

        # 添加历史记录页面
        self.setup_history_page()

        # 添加作业任务页面
        self.setup_homework_page()

        # 添加个人信息页面
        self.setup_profile_page()

    def setup_home_page(self):
        """设置首页"""
        home_page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(home_page)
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
            }
        """)
        self.home_avatar.setText("学")

        change_avatar_btn = QtWidgets.QPushButton("更换头像")
        change_avatar_btn.setStyleSheet("""
            QPushButton {
                padding: 5px;
                margin-top: 10px;
            }
        """)

        avatar_layout.addWidget(self.home_avatar, 0, QtCore.Qt.AlignHCenter)
        avatar_layout.addWidget(change_avatar_btn, 0, QtCore.Qt.AlignHCenter)
        info_layout.addWidget(avatar_frame)

        # 基本信息
        user_info = QtWidgets.QLabel("学生用户\n普通会员\n2023年加入")
        user_info.setStyleSheet("font-size: 14px; color: #333333; margin-top: 15px;")
        user_info.setAlignment(QtCore.Qt.AlignCenter)
        info_layout.addWidget(user_info)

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
            title_label.setStyleSheet(f"font-size: 14px; color: {color};")
            metric_layout.addWidget(title_label)

            value_label = QtWidgets.QLabel(value)
            value_label.setStyleSheet("font-size: 16px; font-weight: bold;")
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
        recent_table = QtWidgets.QTableWidget()
        recent_table.setColumnCount(4)
        recent_table.setHorizontalHeaderLabels(["日期", "动作", "评分", "详情"])
        recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        recent_table.verticalHeader().setVisible(False)
        recent_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        recent_table.setRowCount(5)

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
                recent_table.setItem(row, col, item)

        recent_layout.addWidget(recent_table)

        layout.addWidget(recent_frame)

        self.content_stack.addWidget(home_page)

    def setup_analysis_page(self):
        """设置动作分析页面"""
        analysis_page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(analysis_page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 动作选择区域
        action_frame = QtWidgets.QFrame()
        action_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        action_layout = QtWidgets.QVBoxLayout(action_frame)
        action_layout.setContentsMargins(15, 15, 15, 15)

        action_title = QtWidgets.QLabel("🏋️ 选择分析动作")
        action_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        action_layout.addWidget(action_title)

        # 动作选择下拉框
        self.action_combo = QtWidgets.QComboBox()
        self.action_combo.addItems(["深蹲", "俯卧撑", "引体向上", "平板支撑", "仰卧起坐"])
        action_layout.addWidget(self.action_combo)

        # 视频输入方式选择
        input_title = QtWidgets.QLabel("📹 视频输入方式")
        input_title.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 15px;")
        action_layout.addWidget(input_title)

        input_btn_group = QtWidgets.QButtonGroup()
        self.upload_btn = QtWidgets.QRadioButton("上传视频文件")
        self.camera_btn = QtWidgets.QRadioButton("实时摄像头")
        input_btn_group.addButton(self.upload_btn)
        input_btn_group.addButton(self.camera_btn)
        self.upload_btn.setChecked(True)

        input_layout = QtWidgets.QHBoxLayout()
        input_layout.addWidget(self.upload_btn)
        input_layout.addWidget(self.camera_btn)
        action_layout.addLayout(input_layout)

        # 上传按钮
        self.upload_btn_widget = QtWidgets.QWidget()
        upload_layout = QtWidgets.QHBoxLayout(self.upload_btn_widget)
        upload_layout.setContentsMargins(0, 0, 0, 0)
        self.video_path_label = QtWidgets.QLabel("未选择文件")
        self.video_path_label.setStyleSheet("color: #7f8c8d;")
        self.browse_btn = QtWidgets.QPushButton("选择视频")
        self.browse_btn.clicked.connect(self.select_video_file)
        upload_layout.addWidget(self.video_path_label, stretch=1)
        upload_layout.addWidget(self.browse_btn)
        action_layout.addWidget(self.upload_btn_widget)

        # 摄像头预览区域
        self.camera_view = QCameraViewfinder()
        self.camera_view.setMinimumHeight(200)
        self.camera_view.setStyleSheet("background-color: black;")
        self.camera_view.hide()
        action_layout.addWidget(self.camera_view)

        # 控制按钮
        self.start_camera_btn = QtWidgets.QPushButton("开启摄像头")
        self.start_camera_btn.clicked.connect(self.toggle_camera)
        self.start_camera_btn.hide()
        action_layout.addWidget(self.start_camera_btn)

        # 分析按钮
        self.analyze_btn = QtWidgets.QPushButton("开始分析")
        self.analyze_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                font-size: 14px;
                padding: 10px;
            }
        """)
        self.analyze_btn.clicked.connect(self.start_analysis)
        action_layout.addWidget(self.analyze_btn)

        # 结果展示区域
        result_frame = QtWidgets.QFrame()
        result_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        result_layout = QtWidgets.QVBoxLayout(result_frame)
        result_layout.setContentsMargins(15, 15, 15, 15)

        result_title = QtWidgets.QLabel("📊 分析结果")
        result_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        result_layout.addWidget(result_title)

        # 评分卡片
        self.score_card = QtWidgets.QFrame()
        self.score_card.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                border-left: 4px solid #3498db;
            }
            QLabel {
                color: #333333;
            }
        """)
        score_layout = QtWidgets.QVBoxLayout(self.score_card)
        score_layout.setContentsMargins(15, 15, 15, 15)

        self.score_title = QtWidgets.QLabel("动作评分")
        self.score_title.setStyleSheet("font-size: 14px; color: #7f8c8d;")
        score_layout.addWidget(self.score_title)

        self.score_value = QtWidgets.QLabel("--")
        self.score_value.setStyleSheet("font-size: 36px; font-weight: bold;")
        score_layout.addWidget(self.score_value, 0, QtCore.Qt.AlignHCenter)

        self.score_comment = QtWidgets.QLabel("请先完成动作分析")
        self.score_comment.setStyleSheet("font-size: 12px; color: #95a5a6;")
        score_layout.addWidget(self.score_comment, 0, QtCore.Qt.AlignHCenter)

        result_layout.addWidget(self.score_card)

        # 详细分析结果
        detail_title = QtWidgets.QLabel("🔍 详细分析")
        detail_title.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 15px;")
        result_layout.addWidget(detail_title)

        self.detail_text = QtWidgets.QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #d9d9d9;
                border-radius: 4px;
                padding: 10px;
            }
        """)
        self.detail_text.setPlaceholderText("分析结果将显示在这里...")
        result_layout.addWidget(self.detail_text)

        # 使用网格布局排列左右两部分
        grid_layout = QtWidgets.QGridLayout()
        grid_layout.addWidget(action_frame, 0, 0)
        grid_layout.addWidget(result_frame, 0, 1)
        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 2)
        layout.addLayout(grid_layout)

        self.content_stack.addWidget(analysis_page)

    def setup_history_page(self):
        """设置历史记录页面"""
        history_page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(history_page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 筛选区域
        filter_frame = QtWidgets.QFrame()
        filter_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        filter_layout = QtWidgets.QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(15, 15, 15, 15)

        # 动作筛选
        action_filter = QtWidgets.QComboBox()
        action_filter.addItems(["所有动作", "深蹲", "俯卧撑", "引体向上", "平板支撑", "仰卧起坐"])
        filter_layout.addWidget(action_filter)

        # 日期筛选
        date_filter = QtWidgets.QDateEdit()
        date_filter.setCalendarPopup(True)
        date_filter.setDate(QtCore.QDate.currentDate())
        filter_layout.addWidget(date_filter)

        # 搜索按钮
        search_btn = QtWidgets.QPushButton("搜索")
        search_btn.setStyleSheet("padding: 8px 15px;")
        filter_layout.addWidget(search_btn)

        # 导出按钮
        export_btn = QtWidgets.QPushButton("导出记录")
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 8px 15px;
            }
        """)
        filter_layout.addWidget(export_btn)

        layout.addWidget(filter_frame)

        # 历史记录表格
        self.history_table = QtWidgets.QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels(["日期", "动作", "评分", "分析时间", "视频", "详情"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        layout.addWidget(self.history_table)

        # 图表区域
        chart_frame = QtWidgets.QFrame()
        chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        chart_layout = QtWidgets.QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(15, 15, 15, 15)

        chart_title = QtWidgets.QLabel("📈 历史数据统计")
        chart_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        chart_layout.addWidget(chart_title)

        self.history_chart_view = QChartView()
        self.history_chart_view.setStyleSheet("background: transparent;")
        chart_layout.addWidget(self.history_chart_view)

        layout.addWidget(chart_frame)

        self.content_stack.addWidget(history_page)

    def setup_homework_page(self):
        """设置作业任务页面"""
        homework_page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(homework_page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 作业列表
        hw_frame = QtWidgets.QFrame()
        hw_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        hw_layout = QtWidgets.QVBoxLayout(hw_frame)
        hw_layout.setContentsMargins(15, 15, 15, 15)

        hw_title = QtWidgets.QLabel("📝 我的作业")
        hw_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        hw_layout.addWidget(hw_title)

        # 作业表格
        self.hw_table = QtWidgets.QTableWidget()
        self.hw_table.setColumnCount(5)
        self.hw_table.setHorizontalHeaderLabels(["作业名称", "动作", "要求", "截止时间", "状态"])
        self.hw_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.hw_table.verticalHeader().setVisible(False)
        self.hw_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        hw_layout.addWidget(self.hw_table)

        # 刷新按钮
        refresh_btn = QtWidgets.QPushButton("刷新作业列表")
        refresh_btn.setStyleSheet("padding: 8px 15px;")
        hw_layout.addWidget(refresh_btn, alignment=QtCore.Qt.AlignRight)

        layout.addWidget(hw_frame)

        # 作业详情区域
        detail_frame = QtWidgets.QFrame()
        detail_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        detail_layout = QtWidgets.QVBoxLayout(detail_frame)
        detail_layout.setContentsMargins(15, 15, 15, 15)

        detail_title = QtWidgets.QLabel("📋 作业详情")
        detail_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        detail_layout.addWidget(detail_title)

        self.hw_detail_text = QtWidgets.QTextEdit()
        self.hw_detail_text.setReadOnly(True)
        self.hw_detail_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #d9d9d9;
                border-radius: 4px;
                padding: 10px;
                min-height: 100px;
            }
        """)
        self.hw_detail_text.setPlaceholderText("选择作业查看详情...")
        detail_layout.addWidget(self.hw_detail_text)

        # 提交作业按钮
        self.submit_hw_btn = QtWidgets.QPushButton("提交作业")
        self.submit_hw_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
            }
        """)
        detail_layout.addWidget(self.submit_hw_btn, alignment=QtCore.Qt.AlignRight)

        layout.addWidget(detail_frame)

        self.content_stack.addWidget(homework_page)

    def setup_profile_page(self):
        """设置个人信息页面"""
        profile_page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(profile_page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 个人信息卡片
        profile_frame = QtWidgets.QFrame()
        profile_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        profile_layout = QtWidgets.QVBoxLayout(profile_frame)
        profile_layout.setContentsMargins(20, 20, 20, 20)

        profile_title = QtWidgets.QLabel("👤 个人信息")
        profile_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        profile_layout.addWidget(profile_title)

        # 头像和基本信息
        info_frame = QtWidgets.QFrame()
        info_layout = QtWidgets.QHBoxLayout(info_frame)
        info_layout.setContentsMargins(0, 0, 0, 0)

        # 头像区域
        avatar_frame = QtWidgets.QFrame()
        avatar_layout = QtWidgets.QVBoxLayout(avatar_frame)
        avatar_layout.setContentsMargins(0, 0, 20, 0)

        self.avatar_label = QtWidgets.QLabel()
        self.avatar_label.setFixedSize(100, 100)
        self.avatar_label.setStyleSheet("""
            QLabel {
                border-radius: 50px;
                background-color: #3498db;
                color: white;
                font-size: 36px;
                qproperty-alignment: AlignCenter;
            }
        """)
        self.avatar_label.setText("学")

        change_avatar_btn = QtWidgets.QPushButton("更换头像")
        change_avatar_btn.setStyleSheet("padding: 5px;")

        avatar_layout.addWidget(self.avatar_label, 0, QtCore.Qt.AlignHCenter)
        avatar_layout.addWidget(change_avatar_btn, 0, QtCore.Qt.AlignHCenter)

        info_layout.addWidget(avatar_frame)

        # 基本信息表单
        form_frame = QtWidgets.QFrame()
        form_layout = QtWidgets.QFormLayout(form_frame)
        form_layout.setHorizontalSpacing(20)
        form_layout.setVerticalSpacing(10)

        self.name_edit = QtWidgets.QLineEdit()
        self.gender_combo = QtWidgets.QComboBox()
        self.gender_combo.addItems(["男", "女", "其他"])
        self.age_edit = QtWidgets.QLineEdit()
        self.height_edit = QtWidgets.QLineEdit()
        self.weight_edit = QtWidgets.QLineEdit()
        self.class_edit = QtWidgets.QLineEdit()

        form_layout.addRow("姓名:", self.name_edit)
        form_layout.addRow("性别:", self.gender_combo)
        form_layout.addRow("年龄:", self.age_edit)
        form_layout.addRow("身高(cm):", self.height_edit)
        form_layout.addRow("体重(kg):", self.weight_edit)
        form_layout.addRow("班级:", self.class_edit)

        info_layout.addWidget(form_frame, stretch=1)

        profile_layout.addWidget(info_frame)

        # 保存按钮
        save_btn = QtWidgets.QPushButton("保存信息")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
            }
        """)
        profile_layout.addWidget(save_btn, alignment=QtCore.Qt.AlignRight)

        # 运动数据统计
        stats_title = QtWidgets.QLabel("🏆 运动数据统计")
        stats_title.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 20px;")
        profile_layout.addWidget(stats_title)

        stats_frame = QtWidgets.QFrame()
        stats_layout = QtWidgets.QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(15)

        # 创建统计卡片
        stats_cards = [
            ("总分析次数", "128", "#3498db"),
            ("平均得分", "86.5", "#2ecc71"),
            ("最佳动作", "深蹲", "#e67e22"),
            ("最佳成绩", "94", "#9b59b6")
        ]

        for title, value, color in stats_cards:
            card = QtWidgets.QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background-color: white;
                    border-radius: 8px;
                    border-left: 4px solid {color};
                }}
                QLabel {{
                    color: #333333;
                }}
            """)
            card.setFixedHeight(80)

            card_layout = QtWidgets.QVBoxLayout(card)
            card_layout.setContentsMargins(15, 15, 15, 15)

            title_label = QtWidgets.QLabel(title)
            title_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
            card_layout.addWidget(title_label)

            value_label = QtWidgets.QLabel(value)
            value_label.setStyleSheet("font-size: 18px; font-weight: bold;")
            card_layout.addWidget(value_label)

            stats_layout.addWidget(card)

        profile_layout.addWidget(stats_frame)

        layout.addWidget(profile_frame)

        self.content_stack.addWidget(profile_page)

    def setup_charts(self):
        """初始化图表"""
        # 历史记录图表
        history_chart = QChart()
        history_chart.setTitle("历史记录统计")
        history_chart.setAnimationOptions(QChart.SeriesAnimations)
        self.history_chart_view.setChart(history_chart)

    def load_sample_data(self):
        """加载示例数据"""
        # 加载历史记录数据
        self.history_table.setRowCount(10)
        records = [
            ["2023-06-15", "深蹲", "89", "14:30", "查看", "详情"],
            ["2023-06-14", "俯卧撑", "76", "15:12", "查看", "详情"],
            ["2023-06-13", "引体向上", "92", "16:45", "查看", "详情"],
            ["2023-06-12", "平板支撑", "85", "17:30", "查看", "详情"],
            ["2023-06-11", "深蹲", "81", "18:15", "查看", "详情"],
            ["2023-06-10", "仰卧起坐", "78", "19:00", "查看", "详情"],
            ["2023-06-09", "深蹲", "88", "20:30", "查看", "详情"],
            ["2023-06-08", "俯卧撑", "74", "21:15", "查看", "详情"],
            ["2023-06-07", "引体向上", "91", "22:00", "查看", "详情"],
            ["2023-06-06", "平板支撑", "83", "23:45", "查看", "详情"]
        ]

        for row, record in enumerate(records):
            for col, data in enumerate(record):
                item = QTableWidgetItem(data)
                self.history_table.setItem(row, col, item)

        # 加载作业数据
        self.hw_table.setRowCount(3)
        homeworks = [
            ["基础训练1", "深蹲", "完成3组，每组10次", "2023-06-20", "未提交"],
            ["上肢力量", "俯卧撑", "完成4组，每组15次", "2023-06-25", "已提交"],
            ["核心训练", "平板支撑", "保持2分钟，3组", "2023-06-18", "已过期"]
        ]

        for row, hw in enumerate(homeworks):
            for col, data in enumerate(hw):
                item = QTableWidgetItem(data)
                self.hw_table.setItem(row, col, item)

        # 更新图表数据
        self.update_charts()

    def update_charts(self):
        """更新图表数据"""
        # 历史记录图表
        history_chart = self.history_chart_view.chart()
        history_chart.removeAllSeries()

        actions = ["深蹲", "俯卧撑", "引体向上", "平板支撑", "仰卧起坐"]
        counts = [random.randint(5, 20) for _ in actions]

        pie_series = QPieSeries()
        for action, count in zip(actions, counts):
            pie_series.append(action, count)

        history_chart.addSeries(pie_series)

    def select_video_file(self):
        """选择视频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mov)"
        )
        if file_path:
            self.current_video_path = file_path
            self.video_path_label.setText(os.path.basename(file_path))
            self.video_path_label.setToolTip(file_path)

    def toggle_camera(self):
        """切换摄像头状态"""
        if self.camera is None:
            # 初始化摄像头
            available_cameras = QCameraInfo.availableCameras()
            if not available_cameras:
                QMessageBox.warning(self, "警告", "没有可用的摄像头")
                return

            self.camera = QCamera(available_cameras[0])
            self.camera.setViewfinder(self.camera_view)
            self.camera.start()
            self.start_camera_btn.setText("关闭摄像头")
            self.camera_view.show()
        else:
            # 关闭摄像头
            self.camera.stop()
            self.camera = None
            self.start_camera_btn.setText("开启摄像头")
            self.camera_view.hide()

    def start_analysis(self):
        """开始动作分析"""
        if self.upload_btn.isChecked() and not self.current_video_path:
            QMessageBox.warning(self, "警告", "请先选择视频文件")
            return

        if self.camera_btn.isChecked() and self.camera is None:
            QMessageBox.warning(self, "警告", "请先开启摄像头")
            return

        # 模拟分析过程
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("分析中...")

        # 模拟分析耗时
        QtCore.QTimer.singleShot(2000, self.show_analysis_result)

    def show_analysis_result(self):
        """显示分析结果"""
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("开始分析")

        # 随机生成分析结果
        score = random.randint(70, 95)
        self.score_value.setText(str(score))

        if score >= 90:
            comment = "优秀！动作非常标准"
            color = "#2ecc71"
        elif score >= 80:
            comment = "良好！动作基本正确"
            color = "#3498db"
        elif score >= 70:
            comment = "及格！需要注意改进"
            color = "#f39c12"
        else:
            comment = "不及格！需要加强练习"
            color = "#e74c3c"

        self.score_card.setStyleSheet(f"""
            QFrame {{
                background-color: #f8f9fa;
                border-radius: 8px;
                border-left: 4px solid {color};
            }}
        """)
        self.score_comment.setText(comment)

        # 显示详细分析
        action = self.action_combo.currentText()
        details = f"""
        {action}动作分析报告：

        • 整体评分: {score}/100
        • 动作幅度: {random.randint(70, 95)}/100
        • 动作节奏: {random.randint(65, 90)}/100
        • 身体姿态: {random.randint(75, 95)}/100

        改进建议:
        {random.choice([
            "注意保持身体稳定，避免晃动",
            "加大动作幅度以获得更好效果",
            "控制节奏，保持匀速运动",
            "调整呼吸与动作的配合",
            "注意起始和结束姿势的标准性"
        ])}
        """
        self.detail_text.setPlainText(details.strip())

        # 添加到历史记录
        current_time = datetime.datetime.now().strftime("%H:%M")
        current_date = datetime.datetime.now().strftime("%Y-%m-%d")

        row_count = self.history_table.rowCount()
        self.history_table.insertRow(0)
        self.history_table.setItem(0, 0, QTableWidgetItem(current_date))
        self.history_table.setItem(0, 1, QTableWidgetItem(action))
        self.history_table.setItem(0, 2, QTableWidgetItem(str(score)))
        self.history_table.setItem(0, 3, QTableWidgetItem(current_time))
        self.history_table.setItem(0, 4, QTableWidgetItem("查看"))
        self.history_table.setItem(0, 5, QTableWidgetItem("详情"))

        # 更新图表
        self.update_charts()

    def switch_content(self, index):
        """切换内容页面"""
        self.content_stack.setCurrentIndex(index)
        titles = ["首页", "动作分析", "历史记录", "作业任务", "个人信息"]
        self.title_label.setText(titles[index])

        # 如果是摄像头页面，处理摄像头状态
        if index != 1 and self.camera is not None:
            self.toggle_camera()


if __name__ == "__main__":
    import sys
    from PyQt5 import QtChart as QtCharts

    app = QtWidgets.QApplication(sys.argv)

    # 设置应用程序样式
    app.setStyle("Fusion")
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(240, 240, 240))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(50, 50, 50))
    app.setPalette(palette)


    class MockMainWindow:
        def close(self):
            pass


    window = StudentPage(MockMainWindow())
    window.resize(1200, 800)
    window.setWindowTitle("健身动作分析系统 - 学生端")
    window.show()
    sys.exit(app.exec_())
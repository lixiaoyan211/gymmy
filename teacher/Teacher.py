# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog, QMessageBox
import os
import json


class TeacherDashboard(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("健身动作分析评分教学系统 - 教师端")
        self.resize(1800, 1100)
        self.setup_ui()
        self.load_data()

        # 设置企业风格样式表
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
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 5px;
            }
            QTabWidget::pane {
                border: 1px solid #d9d9d9;
                background: white;
            }
            QTabBar::tab {
                background: #f5f7fa;
                padding: 8px;
                border: 1px solid #d9d9d9;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 2px solid #3498db;
            }
        """)

    def setup_ui(self):
        """设置主界面UI"""
        # 主窗口中心部件
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QtWidgets.QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 左侧导航栏
        self.setup_sidebar(main_layout)

        # 右侧内容区 - 使用垂直布局容器
        right_container = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # 添加顶部导航栏
        self.setup_top_navbar(right_layout)

        # 添加内容堆栈
        self.content_stack = QtWidgets.QStackedWidget()
        right_layout.addWidget(self.content_stack, stretch=1)

        main_layout.addWidget(right_container, stretch=1)

        # 初始化各功能页面
        self.setup_dashboard_page()
        self.setup_student_management_page()
        self.setup_action_library_page()
        self.setup_analysis_page()
        self.setup_report_page()
        self.setup_settings_page()

        # 默认显示仪表盘
        self.content_stack.setCurrentIndex(0)

    def setup_top_navbar(self, right_layout):
        """设置右侧内容区的顶部导航栏"""
        navbar = QtWidgets.QFrame()
        navbar.setFixedHeight(60)
        navbar.setStyleSheet("""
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

        nav_layout = QtWidgets.QHBoxLayout(navbar)
        nav_layout.setContentsMargins(20, 0, 20, 0)

        # 标题
        self.page_title = QtWidgets.QLabel("仪表盘")
        nav_layout.addWidget(self.page_title)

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
        user_avatar.setText("教")
        user_layout.addWidget(user_avatar)

        user_name = QtWidgets.QLabel("教师用户")
        user_layout.addWidget(user_name)

        nav_layout.addWidget(user_frame, alignment=QtCore.Qt.AlignRight)
        right_layout.addWidget(navbar)

    def switch_page(self, index, title):
        """切换页面并更新标题"""
        self.content_stack.setCurrentIndex(index)
        self.page_title.setText(title)
        # 更新左侧导航按钮状态
        self.nav_btn_group.button(index).setChecked(True)

    def setup_sidebar(self, main_layout):
        """设置左侧导航栏"""
        sidebar = QtWidgets.QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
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

        sidebar_layout = QtWidgets.QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(5)

        # 教师信息
        teacher_info = QtWidgets.QFrame()
        teacher_info.setStyleSheet("background-color: #34495e; border-radius: 4px;")
        teacher_layout = QtWidgets.QVBoxLayout(teacher_info)
        teacher_layout.setContentsMargins(10, 10, 10, 10)

        self.teacher_avatar = QtWidgets.QLabel()
        self.teacher_avatar.setFixedSize(60, 60)
        self.teacher_avatar.setStyleSheet("""
            QLabel {
                border-radius: 30px;
                background-color: white;
            }
        """)

        # 加载并设置圆形头像图片
        try:
            # 尝试加载图片
            pixmap = QtGui.QPixmap("图片/logo.jpg")
            if pixmap.isNull():
                raise FileNotFoundError("图片加载失败")

            # 修改这里：缩放图片到完全填充，不保持比例
            pixmap = pixmap.scaled(
                60, 60,
                QtCore.Qt.IgnoreAspectRatio,  # 忽略宽高比
                QtCore.Qt.SmoothTransformation
            )

            # 创建圆形遮罩
            rounded = QtGui.QPixmap(60, 60)
            rounded.fill(QtCore.Qt.transparent)

            painter = QtGui.QPainter(rounded)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            path = QtGui.QPainterPath()
            path.addEllipse(0, 0, 60, 60)
            painter.setClipPath(path)

            # 直接绘制缩放后的图片
            painter.drawPixmap(0, 0, pixmap)
            painter.end()

            self.teacher_avatar.setPixmap(rounded)

        except Exception as e:
            print(f"加载头像图片失败: {e}")
            # 创建默认头像
            default_pixmap = QtGui.QPixmap(60, 60)
            default_pixmap.fill(QtCore.Qt.transparent)
            painter = QtGui.QPainter(default_pixmap)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            painter.setBrush(QtGui.QBrush(QtGui.QColor("#3498db")))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawEllipse(0, 0, 60, 60)

            # 绘制用户图标
            font = painter.font()
            font.setPixelSize(24)
            painter.setFont(font)
            painter.setPen(QtGui.QPen(QtCore.Qt.white))
            painter.drawText(default_pixmap.rect(), QtCore.Qt.AlignCenter, "教")
            painter.end()

            self.teacher_avatar.setPixmap(default_pixmap)

        self.teacher_name = QtWidgets.QLabel("教师用户")
        self.teacher_name.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.teacher_role = QtWidgets.QLabel("专业版")
        self.teacher_role.setStyleSheet("color: #bdc3c7; font-size: 12px;")

        teacher_layout.addWidget(self.teacher_avatar, 0, QtCore.Qt.AlignHCenter)
        teacher_layout.addWidget(self.teacher_name, 0, QtCore.Qt.AlignHCenter)
        teacher_layout.addWidget(self.teacher_role, 0, QtCore.Qt.AlignHCenter)

        sidebar_layout.addWidget(teacher_info)
        sidebar_layout.addSpacing(20)

        # 导航按钮
        nav_buttons = [
            ("仪表盘", "icons/dashboard.png"),
            ("学生管理", "icons/students.png"),
            ("动作库", "icons/actions.png"),
            ("动作分析", "icons/analysis.png"),
            ("成绩报告", "icons/reports.png"),
            ("系统设置", "icons/settings.png")
        ]

        self.nav_btn_group = QtWidgets.QButtonGroup()

        for i, (text, icon) in enumerate(nav_buttons):
            btn = QtWidgets.QPushButton(text)
            btn.setCheckable(True)
            btn.setIcon(QtGui.QIcon(icon))
            btn.setIconSize(QtCore.QSize(20, 20))
            btn.clicked.connect(lambda _, idx=i, t=text: self.switch_page(idx, t))
            self.nav_btn_group.addButton(btn, i)
            sidebar_layout.addWidget(btn)

            if i == 0:
                btn.setChecked(True)

        sidebar_layout.addStretch()

        # 退出按钮
        logout_btn = QtWidgets.QPushButton("退出系统")
        logout_btn.setIcon(QtGui.QIcon("icons/logout.png"))
        logout_btn.setIconSize(QtCore.QSize(20, 20))
        logout_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(logout_btn)

        main_layout.addWidget(sidebar)

    # 以下是原有的页面设置方法，保持不变
    def setup_dashboard_page(self):
        """设置仪表盘页面"""
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 欢迎标题
        welcome_label = QtWidgets.QLabel("教学仪表盘")
        welcome_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(welcome_label)

        # 统计卡片
        stats_layout = QtWidgets.QHBoxLayout()
        stats_layout.setSpacing(15)

        stats_data = [
            ("学生总数", "45", "#3498db", "图片/学生总数.png"),
            ("动作库", "42", "#2ecc71", "图片/动作库.png"),
            ("待批改", "8", "#e74c3c", "图片/待批改.png"),
            ("平均分", "86.5", "#f39c12", "图片/平均分.png")
        ]

        for title, value, color, icon in stats_data:
            card = self.create_stat_card(title, value, color, icon)
            stats_layout.addWidget(card)

        layout.addLayout(stats_layout)

        # 最近活动
        recent_activity = QtWidgets.QFrame()
        recent_activity.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)

        recent_layout = QtWidgets.QVBoxLayout(recent_activity)
        recent_layout.setContentsMargins(15, 15, 15, 15)

        recent_title = QtWidgets.QLabel("最近活动")
        recent_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding-bottom: 10px;")
        recent_layout.addWidget(recent_title)

        self.recent_table = QtWidgets.QTableWidget()
        self.recent_table.setColumnCount(4)
        self.recent_table.setHorizontalHeaderLabels(["学生", "动作", "提交时间", "状态"])
        self.recent_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        recent_layout.addWidget(self.recent_table)
        layout.addWidget(recent_activity, stretch=1)

        self.content_stack.addWidget(page)

    def create_stat_card(self, title, value, color, icon_path):
        """创建统计卡片，文字在图片下面"""
        card = QtWidgets.QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
                padding: 15px;
            }}
            QLabel {{
                color: {color};
            }}
        """)

        layout = QtWidgets.QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # 图片部分（现在放在最上面）
        image_label = QtWidgets.QLabel()
        image_label.setAlignment(QtCore.Qt.AlignCenter)  # 图片居中

        # 加载图片并缩放
        pixmap = QtGui.QPixmap(icon_path)
        if not pixmap.isNull():
            # 缩放图片，保持纵横比
            pixmap = pixmap.scaled(80, 80, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)

        image_label.setPixmap(pixmap)
        layout.addWidget(image_label, stretch=1)  # 图片部分占据更多空间

        # 标题（现在放在最下面）
        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        title_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(title_label)

        # 数值（现在放在图片下面）
        value_label = QtWidgets.QLabel(value)
        value_label.setStyleSheet("font-size: 28px; font-weight: bold;")
        value_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(value_label)

        return card

    def setup_student_management_page(self):
        """设置学生管理页面"""
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题和操作按钮
        header_layout = QtWidgets.QHBoxLayout()

        title = QtWidgets.QLabel("学生管理")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(10)

        add_btn = QtWidgets.QPushButton("添加学生")
        add_btn.setStyleSheet("background-color: #2ecc71;")
        add_btn.setIcon(QtGui.QIcon("icons/add.png"))
        add_btn.clicked.connect(self.add_student)

        import_btn = QtWidgets.QPushButton("批量导入")
        import_btn.setStyleSheet("background-color: #3498db;")
        import_btn.setIcon(QtGui.QIcon("icons/import.png"))

        export_btn = QtWidgets.QPushButton("导出数据")
        export_btn.setStyleSheet("background-color: #f39c12;")
        export_btn.setIcon(QtGui.QIcon("icons/export.png"))

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(import_btn)
        btn_layout.addWidget(export_btn)
        header_layout.addLayout(btn_layout)

        layout.addLayout(header_layout)

        # 搜索栏
        search_layout = QtWidgets.QHBoxLayout()
        search_layout.setSpacing(10)

        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("输入学生姓名/学号搜索...")
        self.search_input.setStyleSheet("padding: 8px; border-radius: 4px; border: 1px solid #d9d9d9;")

        search_btn = QtWidgets.QPushButton("搜索")
        search_btn.setStyleSheet("background-color: #3498db;")
        search_btn.setIcon(QtGui.QIcon("icons/search.png"))
        search_btn.clicked.connect(self.search_students)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)
        layout.addLayout(search_layout)

        # 学生表格
        self.student_table = QtWidgets.QTableWidget()
        self.student_table.setColumnCount(6)
        self.student_table.setHorizontalHeaderLabels(["学号", "姓名", "性别", "班级", "联系方式", "操作"])
        self.student_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.student_table.verticalHeader().setVisible(False)
        self.student_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        layout.addWidget(self.student_table, stretch=1)
        self.content_stack.addWidget(page)

    def setup_action_library_page(self):
        """设置动作库页面"""
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题和操作按钮
        header_layout = QtWidgets.QHBoxLayout()

        title = QtWidgets.QLabel("动作库管理")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(10)

        add_btn = QtWidgets.QPushButton("添加动作")
        add_btn.setStyleSheet("background-color: #2ecc71;")
        add_btn.setIcon(QtGui.QIcon("icons/add.png"))
        add_btn.clicked.connect(self.add_action)

        import_btn = QtWidgets.QPushButton("批量导入")
        import_btn.setStyleSheet("background-color: #3498db;")
        import_btn.setIcon(QtGui.QIcon("icons/import.png"))

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(import_btn)
        header_layout.addLayout(btn_layout)

        layout.addLayout(header_layout)

        # 动作分类标签
        self.action_tabs = QtWidgets.QTabWidget()

        # 示例分类
        categories = ["全部动作", "上肢训练", "下肢训练", "核心训练", "全身训练"]
        for category in categories:
            tab = QtWidgets.QWidget()
            self.setup_action_tab(tab)
            self.action_tabs.addTab(tab, category)

        layout.addWidget(self.action_tabs, stretch=1)
        self.content_stack.addWidget(page)

    def setup_action_tab(self, tab):
        """设置动作库标签页内容"""
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")

        container = QtWidgets.QWidget()
        grid = QtWidgets.QGridLayout(container)
        grid.setSpacing(15)
        grid.setContentsMargins(10, 10, 10, 10)

        # 示例动作卡片
        for i in range(12):  # 假设每类有12个动作
            card = self.create_action_card(f"标准动作 {i + 1}", "动作描述示例", "icons/action.png", "85%")
            grid.addWidget(card, i // 3, i % 3)

        scroll.setWidget(container)

        tab_layout = QtWidgets.QVBoxLayout(tab)
        tab_layout.addWidget(scroll)

    def create_action_card(self, title, description, icon_path, score):
        """创建动作卡片"""
        card = QtWidgets.QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
            QLabel#title {
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
            }
            QLabel#score {
                font-size: 14px;
                color: #e74c3c;
            }
        """)
        card.setFixedHeight(180)

        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)

        # 动作图片
        img_label = QtWidgets.QLabel()
        img_label.setAlignment(QtCore.Qt.AlignCenter)
        img_label.setPixmap(QtGui.QPixmap(icon_path).scaled(80, 80))
        card_layout.addWidget(img_label)

        # 动作信息
        title_label = QtWidgets.QLabel(title)
        title_label.setObjectName("title")
        card_layout.addWidget(title_label)

        desc_label = QtWidgets.QLabel(description)
        desc_label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        card_layout.addWidget(desc_label)

        # 评分和操作按钮
        footer_layout = QtWidgets.QHBoxLayout()

        score_label = QtWidgets.QLabel(f"标准分: {score}")
        score_label.setObjectName("score")
        footer_layout.addWidget(score_label)

        btn_layout = QtWidgets.QHBoxLayout()

        edit_btn = QtWidgets.QPushButton()
        edit_btn.setIcon(QtGui.QIcon("icons/edit.png"))
        edit_btn.setIconSize(QtCore.QSize(16, 16))
        edit_btn.setStyleSheet("border: none;")
        edit_btn.setToolTip("编辑")

        delete_btn = QtWidgets.QPushButton()
        delete_btn.setIcon(QtGui.QIcon("icons/delete.png"))
        delete_btn.setIconSize(QtCore.QSize(16, 16))
        delete_btn.setStyleSheet("border: none;")
        delete_btn.setToolTip("删除")

        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        footer_layout.addLayout(btn_layout)

        card_layout.addLayout(footer_layout)

        return card

    def setup_analysis_page(self):
        """设置动作分析页面"""
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题
        title = QtWidgets.QLabel("动作分析")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)

        # 分析区域
        analysis_layout = QtWidgets.QHBoxLayout()
        analysis_layout.setSpacing(15)

        # 视频显示区域
        video_frame = QtWidgets.QFrame()
        video_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)
        video_frame.setMinimumSize(640, 480)

        video_layout = QtWidgets.QVBoxLayout(video_frame)
        video_layout.setContentsMargins(0, 0, 0, 0)

        self.video_label = QtWidgets.QLabel("视频显示区域")
        self.video_label.setAlignment(QtCore.Qt.AlignCenter)
        self.video_label.setStyleSheet("font-size: 16px; color: #7f8c8d;")
        video_layout.addWidget(self.video_label)

        # 控制按钮
        control_layout = QtWidgets.QHBoxLayout()

        upload_btn = QtWidgets.QPushButton("上传视频")
        upload_btn.setStyleSheet("background-color: #3498db;")
        upload_btn.setIcon(QtGui.QIcon("icons/upload.png"))

        play_btn = QtWidgets.QPushButton("播放")
        play_btn.setStyleSheet("background-color: #2ecc71;")
        play_btn.setIcon(QtGui.QIcon("icons/play.png"))

        pause_btn = QtWidgets.QPushButton("暂停")
        pause_btn.setStyleSheet("background-color: #f39c12;")
        pause_btn.setIcon(QtGui.QIcon("icons/pause.png"))

        analyze_btn = QtWidgets.QPushButton("开始分析")
        analyze_btn.setStyleSheet("background-color: #e74c3c;")
        analyze_btn.setIcon(QtGui.QIcon("icons/analyze.png"))

        control_layout.addWidget(upload_btn)
        control_layout.addWidget(play_btn)
        control_layout.addWidget(pause_btn)
        control_layout.addWidget(analyze_btn)
        video_layout.addLayout(control_layout)

        analysis_layout.addWidget(video_frame)

        # 分析结果区域
        result_frame = QtWidgets.QFrame()
        result_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)
        result_frame.setMinimumWidth(300)

        result_layout = QtWidgets.QVBoxLayout(result_frame)
        result_layout.setContentsMargins(15, 15, 15, 15)

        result_title = QtWidgets.QLabel("分析结果")
        result_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding-bottom: 10px;")
        result_layout.addWidget(result_title)

        self.result_text = QtWidgets.QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setStyleSheet("font-size: 14px; border: none;")
        result_layout.addWidget(self.result_text)

        score_layout = QtWidgets.QHBoxLayout()
        score_label = QtWidgets.QLabel("综合评分:")
        score_label.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.score_value = QtWidgets.QLabel("0")
        self.score_value.setStyleSheet("font-size: 24px; font-weight: bold; color: #e74c3c;")

        score_layout.addWidget(score_label)
        score_layout.addWidget(self.score_value)
        score_layout.addStretch()
        result_layout.addLayout(score_layout)

        save_btn = QtWidgets.QPushButton("保存分析结果")
        save_btn.setStyleSheet("background-color: #2ecc71;")
        save_btn.setIcon(QtGui.QIcon("icons/save.png"))
        result_layout.addWidget(save_btn)

        analysis_layout.addWidget(result_frame)
        layout.addLayout(analysis_layout)

        self.content_stack.addWidget(page)

    def setup_report_page(self):
        """设置成绩报告页面"""
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题和筛选
        header_layout = QtWidgets.QHBoxLayout()

        title = QtWidgets.QLabel("成绩报告")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        filter_layout = QtWidgets.QHBoxLayout()
        filter_layout.setSpacing(10)

        class_combo = QtWidgets.QComboBox()
        class_combo.addItems(["全部班级", "健身1班", "健身2班", "私教班"])
        class_combo.setStyleSheet("padding: 5px; border-radius: 4px; border: 1px solid #d9d9d9;")

        action_combo = QtWidgets.QComboBox()
        action_combo.addItems(["全部动作", "深蹲", "卧推", "硬拉", "引体向上"])
        action_combo.setStyleSheet("padding: 5px; border-radius: 4px; border: 1px solid #d9d9d9;")

        filter_btn = QtWidgets.QPushButton("筛选")
        filter_btn.setStyleSheet("background-color: #3498db;")
        filter_btn.setIcon(QtGui.QIcon("icons/filter.png"))

        export_btn = QtWidgets.QPushButton("导出报告")
        export_btn.setStyleSheet("background-color: #f39c12;")
        export_btn.setIcon(QtGui.QIcon("icons/export.png"))

        filter_layout.addWidget(QtWidgets.QLabel("班级:"))
        filter_layout.addWidget(class_combo)
        filter_layout.addWidget(QtWidgets.QLabel("动作:"))
        filter_layout.addWidget(action_combo)
        filter_layout.addWidget(filter_btn)
        filter_layout.addWidget(export_btn)
        header_layout.addLayout(filter_layout)

        layout.addLayout(header_layout)

        # 成绩表格
        self.report_table = QtWidgets.QTableWidget()
        self.report_table.setColumnCount(6)
        self.report_table.setHorizontalHeaderLabels(["学号", "姓名", "班级", "动作", "得分", "分析时间"])
        self.report_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.report_table.verticalHeader().setVisible(False)
        self.report_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        layout.addWidget(self.report_table, stretch=1)

        # 图表区域
        chart_frame = QtWidgets.QFrame()
        chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)
        chart_frame.setFixedHeight(300)

        chart_layout = QtWidgets.QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(15, 15, 15, 15)

        chart_title = QtWidgets.QLabel("成绩分布图")
        chart_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding-bottom: 10px;")
        chart_layout.addWidget(chart_title)

        chart_label = QtWidgets.QLabel("图表区域")
        chart_label.setAlignment(QtCore.Qt.AlignCenter)
        chart_label.setStyleSheet("font-size: 16px; color: #7f8c8d;")
        chart_layout.addWidget(chart_label, stretch=1)

        layout.addWidget(chart_frame)
        self.content_stack.addWidget(page)

    def setup_settings_page(self):
        """设置系统设置页面（增强版）"""
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题
        title = QtWidgets.QLabel("系统设置")
        title.setStyleSheet("""
            font-size: 24px; 
            font-weight: bold; 
            color: #2c3e50;
            padding-bottom: 10px;
            border-bottom: 2px solid #3498db;
        """)
        layout.addWidget(title)

        # 设置表单容器（带滚动区域）
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
            }
            QScrollBar:vertical {
                width: 10px;
                background: #f1f1f1;
            }
            QScrollBar::handle:vertical {
                background: #bdc3c7;
                min-height: 20px;
                border-radius: 5px;
            }
        """)

        form_container = QtWidgets.QWidget()
        scroll.setWidget(form_container)
        layout.addWidget(scroll)

        form_layout = QtWidgets.QFormLayout(form_container)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setHorizontalSpacing(30)
        form_layout.setVerticalSpacing(20)
        form_layout.setLabelAlignment(QtCore.Qt.AlignRight)

        # ===== 个人信息部分 =====
        personal_info = QtWidgets.QLabel("<b>个人信息</b>")
        personal_info.setStyleSheet("font-size: 16px; color: #3498db;")
        form_layout.addRow(personal_info)

        # 姓名
        self.name_input = QtWidgets.QLineEdit()
        self.name_input.setPlaceholderText("请输入您的姓名")
        self.name_input.setStyleSheet("padding: 10px;")
        form_layout.addRow("姓名:", self.name_input)

        # 性别
        self.gender_combo = QtWidgets.QComboBox()
        self.gender_combo.addItems(["男", "女", "其他"])
        self.gender_combo.setStyleSheet("padding: 8px;")
        form_layout.addRow("性别:", self.gender_combo)

        # 联系电话
        self.phone_input = QtWidgets.QLineEdit()
        self.phone_input.setPlaceholderText("11位手机号码")
        self.phone_input.setValidator(QtGui.QRegExpValidator(QtCore.QRegExp("[0-9]{11}")))
        form_layout.addRow("联系电话:", self.phone_input)

        # 邮箱
        self.email_input = QtWidgets.QLineEdit()
        self.email_input.setPlaceholderText("example@domain.com")
        form_layout.addRow("电子邮箱:", self.email_input)

        # 头像设置
        avatar_layout = QtWidgets.QHBoxLayout()
        self.avatar_label = QtWidgets.QLabel()
        self.avatar_label.setFixedSize(80, 80)
        self.avatar_label.setStyleSheet("""
            border: 2px dashed #bdc3c7;
            border-radius: 40px;
            background-color: #ecf0f1;
        """)
        avatar_btn = QtWidgets.QPushButton("选择头像")
        avatar_btn.setStyleSheet("""
            QPushButton {
                padding: 8px;
                color: black;
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        avatar_btn.clicked.connect(self._select_avatar)
        avatar_layout.addWidget(self.avatar_label)
        avatar_layout.addWidget(avatar_btn)
        avatar_layout.addStretch()
        form_layout.addRow("头像设置:", avatar_layout)

        # ===== 系统设置部分 =====
        system_settings = QtWidgets.QLabel("<b>系统设置</b>")
        system_settings.setStyleSheet("font-size: 16px; color: #3498db;")
        form_layout.addRow(system_settings)

        # 界面主题
        self.theme_combo = QtWidgets.QComboBox()
        self.theme_combo.addItems(["默认主题", "深色主题", "蓝色主题", "绿色主题"])  # 修正拼写错误
        self.theme_combo.setCurrentIndex(0)
        form_layout.addRow("界面主题:", self.theme_combo)

        # 语言设置
        self.language_combo = QtWidgets.QComboBox()
        self.language_combo.addItems(["简体中文", "English", "日本語"])
        form_layout.addRow("界面语言:", self.language_combo)

        # 自动更新
        update_layout = QtWidgets.QHBoxLayout()
        self.auto_update = QtWidgets.QCheckBox("自动检查更新")
        self.auto_update.setChecked(True)
        self.update_frequency = QtWidgets.QComboBox()
        self.update_frequency.addItems(["每天", "每周", "每月"])
        self.update_frequency.setCurrentIndex(1)
        update_layout.addWidget(self.auto_update)
        update_layout.addWidget(self.update_frequency)
        update_layout.addStretch()
        form_layout.addRow("更新设置:", update_layout)

        # 通知设置
        self.notify_email = QtWidgets.QCheckBox("邮件通知")
        self.notify_sms = QtWidgets.QCheckBox("短信通知")
        self.notify_app = QtWidgets.QCheckBox("应用内通知")
        notify_layout = QtWidgets.QHBoxLayout()
        notify_layout.addWidget(self.notify_email)
        notify_layout.addWidget(self.notify_sms)
        notify_layout.addWidget(self.notify_app)
        notify_layout.addStretch()
        form_layout.addRow("通知方式:", notify_layout)

        # ===== 按钮区域 =====
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(15)

        save_btn = QtWidgets.QPushButton("保存设置")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        save_btn.setIcon(QtGui.QIcon("icons/save.png"))

        reset_btn = QtWidgets.QPushButton("恢复默认")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1c40f;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #f39c12;
            }
        """)
        reset_btn.setIcon(QtGui.QIcon("icons/reset.png"))

        cancel_btn = QtWidgets.QPushButton("取消")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        cancel_btn.setIcon(QtGui.QIcon("icons/cancel.png"))
        cancel_btn.clicked.connect(lambda: self.content_stack.setCurrentIndex(0))

        btn_layout.addStretch()
        btn_layout.addWidget(reset_btn)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        form_layout.addRow(btn_layout)

        # 添加底部空白
        layout.addStretch()

        # 添加到页面堆栈
        self.content_stack.addWidget(page)

    def _select_avatar(self):
        """选择头像文件的内部方法"""
        file_dialog = QtWidgets.QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            None, "选择头像", "", "图片文件 (*.png *.jpg *.jpeg)"
        )
        if file_path:
            # 加载并显示头像
            pixmap = QtGui.QPixmap(file_path)
            self.avatar_label.setPixmap(
                pixmap.scaled(
                    80, 80,
                    QtCore.Qt.KeepAspectRatio,
                    QtCore.Qt.SmoothTransformation
                )
            )

    def load_data(self):
        """加载示例数据"""
        # 加载教师信息
        self.teacher_name.setText("教师用户")

        # 加载学生表格数据
        self.load_student_table()

        # 加载最近活动数据
        self.load_recent_activities()

        # 加载成绩报告数据
        self.load_report_data()

    def load_student_table(self):
        """加载学生表格数据"""
        students = [
            ["2023001", "张三", "男", "健身1班", "13800138001"],
            ["2023002", "李四", "女", "健身2班", "13800138002"],
            ["2023003", "王五", "男", "私教班", "13800138003"],
            ["2023004", "赵六", "男", "健身1班", "13800138004"],
            ["2023005", "钱七", "女", "健身2班", "13800138005"]
        ]

        self.student_table.setRowCount(len(students))
        for row, student in enumerate(students):
            for col, data in enumerate(student):
                item = QtWidgets.QTableWidgetItem(data)
                self.student_table.setItem(row, col, item)

            # 添加操作按钮
            btn_widget = QtWidgets.QWidget()
            btn_layout = QtWidgets.QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(0, 0, 0, 0)

            edit_btn = QtWidgets.QPushButton()
            edit_btn.setIcon(QtGui.QIcon("icons/edit.png"))
            edit_btn.setIconSize(QtCore.QSize(16, 16))
            edit_btn.setStyleSheet("border: none;")
            edit_btn.clicked.connect(lambda _, r=row: self.edit_student(r))

            delete_btn = QtWidgets.QPushButton()
            delete_btn.setIcon(QtGui.QIcon("icons/delete.png"))
            delete_btn.setIconSize(QtCore.QSize(16, 16))
            delete_btn.setStyleSheet("border: none;")
            delete_btn.clicked.connect(lambda _, r=row: self.delete_student(r))

            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(delete_btn)
            self.student_table.setCellWidget(row, 5, btn_widget)

    def load_recent_activities(self):
        """加载最近活动数据"""
        activities = [
            ["张三", "深蹲", "2023-05-15 14:30", "已分析"],
            ["李四", "卧推", "2023-05-15 13:45", "待批改"],
            ["王五", "硬拉", "2023-05-14 16:20", "已分析"],
            ["赵六", "引体向上", "2023-05-14 10:15", "已分析"],
            ["钱七", "深蹲", "2023-05-13 09:30", "待批改"]
        ]

        self.recent_table.setRowCount(len(activities))
        for row, activity in enumerate(activities):
            for col, data in enumerate(activity):
                item = QtWidgets.QTableWidgetItem(data)

                # 设置状态颜色
                if col == 3:
                    if data == "待批改":
                        item.setForeground(QtGui.QColor("#e74c3c"))
                    else:
                        item.setForeground(QtGui.QColor("#2ecc71"))

                self.recent_table.setItem(row, col, item)

    def load_report_data(self):
        """加载成绩报告数据"""
        reports = [
            ["2023001", "张三", "健身1班", "深蹲", "85", "2023-05-15"],
            ["2023002", "李四", "健身2班", "卧推", "78", "2023-05-14"],
            ["2023003", "王五", "私教班", "硬拉", "92", "2023-05-14"],
            ["2023004", "赵六", "健身1班", "引体向上", "65", "2023-05-13"],
            ["2023005", "钱七", "健身2班", "深蹲", "88", "2023-05-12"]
        ]

        self.report_table.setRowCount(len(reports))
        for row, report in enumerate(reports):
            for col, data in enumerate(report):
                item = QtWidgets.QTableWidgetItem(data)

                # 设置分数颜色
                if col == 4:
                    score = int(data)
                    if score < 60:
                        item.setForeground(QtGui.QColor("#e74c3c"))
                    elif score < 80:
                        item.setForeground(QtGui.QColor("#f39c12"))
                    else:
                        item.setForeground(QtGui.QColor("#2ecc71"))

                self.report_table.setItem(row, col, item)

    def add_student(self):
        """添加学生"""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("添加学生")
        dialog.resize(400, 300)

        layout = QtWidgets.QVBoxLayout(dialog)

        form = QtWidgets.QFormLayout()

        id_input = QtWidgets.QLineEdit()
        name_input = QtWidgets.QLineEdit()
        gender_combo = QtWidgets.QComboBox()
        gender_combo.addItems(["男", "女"])
        class_input = QtWidgets.QLineEdit()
        phone_input = QtWidgets.QLineEdit()

        form.addRow("学号:", id_input)
        form.addRow("姓名:", name_input)
        form.addRow("性别:", gender_combo)
        form.addRow("班级:", class_input)
        form.addRow("电话:", phone_input)

        layout.addLayout(form)

        btn_layout = QtWidgets.QHBoxLayout()
        confirm_btn = QtWidgets.QPushButton("确认")
        confirm_btn.setStyleSheet("background-color: #2ecc71; color: white;")
        cancel_btn = QtWidgets.QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #95a5a6; color: white;")

        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            # 实际应用中这里应该将数据保存到数据库
            QMessageBox.information(self, "成功", "学生信息已添加")

    def edit_student(self, row):
        """编辑学生信息"""
        # 获取当前行的数据
        items = [self.student_table.item(row, col).text() for col in range(5)]

        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("编辑学生信息")
        dialog.resize(400, 300)

        layout = QtWidgets.QVBoxLayout(dialog)

        form = QtWidgets.QFormLayout()

        id_input = QtWidgets.QLineEdit(items[0])
        name_input = QtWidgets.QLineEdit(items[1])
        gender_combo = QtWidgets.QComboBox()
        gender_combo.addItems(["男", "女"])
        gender_combo.setCurrentText(items[2])
        class_input = QtWidgets.QLineEdit(items[3])
        phone_input = QtWidgets.QLineEdit(items[4])

        form.addRow("学号:", id_input)
        form.addRow("姓名:", name_input)
        form.addRow("性别:", gender_combo)
        form.addRow("班级:", class_input)
        form.addRow("电话:", phone_input)

        layout.addLayout(form)

        btn_layout = QtWidgets.QHBoxLayout()
        confirm_btn = QtWidgets.QPushButton("保存")
        confirm_btn.setStyleSheet("background-color: #3498db; color: white;")
        cancel_btn = QtWidgets.QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #95a5a6; color: white;")

        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            # 更新表格数据
            self.student_table.item(row, 0).setText(id_input.text())
            self.student_table.item(row, 1).setText(name_input.text())
            self.student_table.item(row, 2).setText(gender_combo.currentText())
            self.student_table.item(row, 3).setText(class_input.text())
            self.student_table.item(row, 4).setText(phone_input.text())

            QMessageBox.information(self, "成功", "学生信息已更新")

    def delete_student(self, row):
        """删除学生"""
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除学生 {self.student_table.item(row, 1).text()} 吗?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.student_table.removeRow(row)
            QMessageBox.information(self, "成功", "学生信息已删除")

    def search_students(self):
        """搜索学生"""
        keyword = self.search_input.text().strip().lower()

        if not keyword:
            # 显示所有行
            for row in range(self.student_table.rowCount()):
                self.student_table.setRowHidden(row, False)
            return

        # 搜索学号或姓名
        for row in range(self.student_table.rowCount()):
            id_text = self.student_table.item(row, 0).text().lower()
            name_text = self.student_table.item(row, 1).text().lower()

            if keyword in id_text or keyword in name_text:
                self.student_table.setRowHidden(row, False)
            else:
                self.student_table.setRowHidden(row, True)

    def add_action(self):
        """添加动作"""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("添加新动作")
        dialog.resize(500, 400)

        layout = QtWidgets.QVBoxLayout(dialog)

        form = QtWidgets.QFormLayout()

        name_input = QtWidgets.QLineEdit()
        category_combo = QtWidgets.QComboBox()
        category_combo.addItems(["上肢训练", "下肢训练", "核心训练", "全身训练"])
        desc_input = QtWidgets.QTextEdit()
        desc_input.setFixedHeight(100)

        # 图片上传
        img_layout = QtWidgets.QHBoxLayout()
        self.action_img_label = QtWidgets.QLabel("未选择图片")
        self.action_img_label.setStyleSheet("color: #7f8c8d;")

        upload_btn = QtWidgets.QPushButton("选择图片")
        upload_btn.setStyleSheet("background-color: #3498db; color: white;")
        upload_btn.clicked.connect(lambda: self.upload_action_image())

        img_layout.addWidget(self.action_img_label)
        img_layout.addWidget(upload_btn)

        form.addRow("动作名称:", name_input)
        form.addRow("动作分类:", category_combo)
        form.addRow("动作描述:", desc_input)
        form.addRow("动作图片:", img_layout)

        layout.addLayout(form)

        btn_layout = QtWidgets.QHBoxLayout()
        confirm_btn = QtWidgets.QPushButton("添加")
        confirm_btn.setStyleSheet("background-color: #2ecc71; color: white;")
        cancel_btn = QtWidgets.QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #95a5a6; color: white;")

        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            QMessageBox.information(self, "成功", "新动作已添加到动作库")

    def upload_action_image(self):
        """上传动作图片"""
        file_dialog = QFileDialog()
        image_path, _ = file_dialog.getOpenFileName(
            None, "选择动作图片", "",
            "图片文件 (*.png *.jpg *.bmp *.jpeg)"
        )

        if image_path:
            self.action_img_label.setText(os.path.basename(image_path))


if __name__ == "__main__":
    import sys

    app = QtWidgets.QApplication(sys.argv)

    # 设置应用程序样式和调色板
    app.setStyle("Fusion")
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(240, 240, 240))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(50, 50, 50))
    app.setPalette(palette)

    window = TeacherDashboard()
    window.show()
    sys.exit(app.exec_())
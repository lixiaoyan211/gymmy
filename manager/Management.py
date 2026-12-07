# -*- coding: utf-8 -*-

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog, QTableWidgetItem, QHeaderView
from PyQt5.QtChart import QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis
import os
import random
import datetime


class AdminPage(QtWidgets.QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.setup_charts()
        self.load_sample_data()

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
        """设置管理界面UI"""
        self.setObjectName("AdminPage")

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
        self.left_menu.setFixedWidth(250)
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

        # 添加用户信息区域 (替换原来的logo区域)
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
            # 尝试加载图片
            pixmap = QtGui.QPixmap("图片/logo.jpg")
            if pixmap.isNull():
                raise FileNotFoundError("图片加载失败")

            # 缩放图片到完全填充，不保持比例
            pixmap = pixmap.scaled(
                60, 60,
                QtCore.Qt.IgnoreAspectRatio,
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

            self.user_avatar.setPixmap(rounded)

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
            painter.drawText(default_pixmap.rect(), QtCore.Qt.AlignCenter, "健")
            painter.end()

            self.user_avatar.setPixmap(default_pixmap)

        self.user_name = QtWidgets.QLabel("管理员用户")
        self.user_name.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.user_role = QtWidgets.QLabel("专业版")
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
            ("数据总览", ""),
            ("用户管理", ""),
            ("动作库管理", ""),
            ("分析记录", ""),
            ("系统设置", "")
        ]

        # 仪表盘按钮
        self.dashboard_btn = QtWidgets.QPushButton(buttons_info[0][0])
        self.dashboard_btn.setCheckable(True)
        self.dashboard_btn.setChecked(True)
        self.dashboard_btn.clicked.connect(lambda: self.switch_content(0))
        menu_layout.addWidget(self.dashboard_btn)
        self.menu_buttons.addButton(self.dashboard_btn)

        # 用户管理按钮
        self.users_btn = QtWidgets.QPushButton(buttons_info[1][0])
        self.users_btn.setCheckable(True)
        self.users_btn.clicked.connect(lambda: self.switch_content(1))
        menu_layout.addWidget(self.users_btn)
        self.menu_buttons.addButton(self.users_btn)

        # 动作库按钮
        self.actions_btn = QtWidgets.QPushButton(buttons_info[2][0])
        self.actions_btn.setCheckable(True)
        self.actions_btn.clicked.connect(lambda: self.switch_content(2))
        menu_layout.addWidget(self.actions_btn)
        self.menu_buttons.addButton(self.actions_btn)

        # 分析记录按钮
        self.records_btn = QtWidgets.QPushButton(buttons_info[3][0])
        self.records_btn.setCheckable(True)
        self.records_btn.clicked.connect(lambda: self.switch_content(3))
        menu_layout.addWidget(self.records_btn)
        self.menu_buttons.addButton(self.records_btn)

        # 系统设置按钮
        self.settings_btn = QtWidgets.QPushButton(buttons_info[4][0])
        self.settings_btn.setCheckable(True)
        self.settings_btn.clicked.connect(lambda: self.switch_content(4))
        menu_layout.addWidget(self.settings_btn)
        self.menu_buttons.addButton(self.settings_btn)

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
        self.title_label = QtWidgets.QLabel("数据总览")
        top_layout.addWidget(self.title_label)

        # 用户信息
        user_frame = QtWidgets.QFrame()
        user_layout = QtWidgets.QHBoxLayout(user_frame)
        user_layout.setContentsMargins(0, 0, 0, 0)
        user_layout.setSpacing(10)

        self.user_avatar = QtWidgets.QPushButton()
        self.user_avatar.setFixedSize(36, 36)
        self.user_avatar.setStyleSheet("""
            QPushButton {
                border-radius: 18px;
                background-color: #3498db;
                color: white;
                font-size: 16px;
            }
        """)
        self.user_avatar.setText("管")
        user_layout.addWidget(self.user_avatar)

        self.user_name = QtWidgets.QLabel("管理员用户")
        user_layout.addWidget(self.user_name)

        top_layout.addWidget(user_frame, alignment=QtCore.Qt.AlignRight)

    def setup_main_content(self):
        """设置主内容区"""
        self.content_stack = QtWidgets.QStackedWidget()
        self.content_layout.addWidget(self.content_stack)

        # 添加仪表盘页面
        self.setup_dashboard_page()

        # 添加用户管理页面
        self.setup_users_page()

        # 添加动作库页面
        self.setup_actions_page()

        # 添加分析记录页面
        self.setup_records_page()

        # 添加系统设置页面
        self.setup_settings_page()

    def setup_dashboard_page(self):
        """设置仪表盘页面"""
        dashboard_page = QtWidgets.QWidget()
        dashboard_layout = QtWidgets.QVBoxLayout(dashboard_page)
        dashboard_layout.setContentsMargins(20, 20, 20, 20)
        dashboard_layout.setSpacing(15)

        # 数据卡片行
        self.setup_data_cards(dashboard_layout)

        # 图表行
        self.setup_chart_row(dashboard_layout)

        # 最近分析记录
        self.setup_recent_records(dashboard_layout)

        self.content_stack.addWidget(dashboard_page)

    def setup_data_cards(self, layout):
        """设置数据卡片"""
        card_frame = QtWidgets.QWidget()
        card_layout = QtWidgets.QHBoxLayout(card_frame)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(15)

        # 用户总数卡片
        user_card = self.create_data_card("#3498db", "👥 用户总数", "1,248", "较上月增长12%")
        card_layout.addWidget(user_card)

        # 动作总数卡片
        action_card = self.create_data_card("#2ecc71", "💪 动作总数", "42", "覆盖8种运动类型")
        card_layout.addWidget(action_card)

        # 分析总数卡片
        analysis_card = self.create_data_card("#e67e22", "📊 分析总数", "8,742", "今日完成126次")
        card_layout.addWidget(analysis_card)

        # 平均分卡片
        score_card = self.create_data_card("#9b59b6", "⭐ 平均得分", "86.5", "较上月提升2.3%")
        card_layout.addWidget(score_card)

        layout.addWidget(card_frame)

    def create_data_card(self, color, title, value, desc):
        """创建数据卡片"""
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
        card.setFixedHeight(100)

        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)
        card_layout.setSpacing(5)

        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
        card_layout.addWidget(title_label)

        value_label = QtWidgets.QLabel(value)
        value_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        card_layout.addWidget(value_label)

        desc_label = QtWidgets.QLabel(desc)
        desc_label.setStyleSheet("font-size: 12px; color: #95a5a6;")
        card_layout.addWidget(desc_label)

        return card

    def setup_chart_row(self, layout):
        """设置图表行"""
        chart_row = QtWidgets.QWidget()
        chart_layout = QtWidgets.QHBoxLayout(chart_row)
        chart_layout.setContentsMargins(0, 0, 0, 0)
        chart_layout.setSpacing(15)

        # 分析趋势图
        trend_chart_frame = QtWidgets.QFrame()
        trend_chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        trend_chart_frame.setMinimumHeight(300)

        trend_chart_layout = QtWidgets.QVBoxLayout(trend_chart_frame)
        trend_chart_layout.setContentsMargins(0, 0, 0, 0)

        trend_title = QtWidgets.QLabel("📈 分析趋势 (最近30天)")
        trend_title.setStyleSheet("font-size: 16px; padding: 15px;")
        trend_chart_layout.addWidget(trend_title)

        self.trend_chart_view = QChartView()
        self.trend_chart_view.setStyleSheet("background: transparent;")
        trend_chart_layout.addWidget(self.trend_chart_view)

        chart_layout.addWidget(trend_chart_frame, stretch=2)

        # 动作分布图
        dist_chart_frame = QtWidgets.QFrame()
        dist_chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        dist_chart_frame.setMinimumHeight(300)

        dist_chart_layout = QtWidgets.QVBoxLayout(dist_chart_frame)
        dist_chart_layout.setContentsMargins(0, 0, 0, 0)

        dist_title = QtWidgets.QLabel("📊 动作分布")
        dist_title.setStyleSheet("font-size: 16px; padding: 15px;")
        dist_chart_layout.addWidget(dist_title)

        self.dist_chart_view = QChartView()
        self.dist_chart_view.setStyleSheet("background: transparent;")
        dist_chart_layout.addWidget(self.dist_chart_view)

        chart_layout.addWidget(dist_chart_frame, stretch=1)

        layout.addWidget(chart_row)

    def setup_recent_records(self, layout):
        """设置最近分析记录"""
        records_frame = QtWidgets.QFrame()
        records_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)

        records_layout = QtWidgets.QVBoxLayout(records_frame)
        records_layout.setContentsMargins(0, 0, 0, 0)

        records_title = QtWidgets.QLabel("🕒 最近分析记录")
        records_title.setStyleSheet("font-size: 16px; padding: 15px;")
        records_layout.addWidget(records_title)

        # 创建表格
        self.recent_table = QtWidgets.QTableWidget()
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels(["用户", "动作", "得分", "时间", "状态"])
        self.recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        records_layout.addWidget(self.recent_table)
        layout.addWidget(records_frame, stretch=1)

    def setup_users_page(self):
        """设置用户管理页面"""
        users_page = QtWidgets.QWidget()
        users_layout = QtWidgets.QVBoxLayout(users_page)
        users_layout.setContentsMargins(20, 20, 20, 20)
        users_layout.setSpacing(15)

        # 搜索和操作栏
        search_frame = QtWidgets.QFrame()
        search_layout = QtWidgets.QHBoxLayout(search_frame)
        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("搜索用户...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #d9d9d9;
                border-radius: 4px;
            }
        """)
        search_layout.addWidget(self.search_input)

        search_btn = QtWidgets.QPushButton("搜索")
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                padding: 8px 15px;
            }
        """)
        search_layout.addWidget(search_btn)

        add_btn = QtWidgets.QPushButton("添加用户")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 8px 15px;
            }
        """)
        search_layout.addWidget(add_btn)

        users_layout.addWidget(search_frame)

        # 用户表格
        self.users_table = QtWidgets.QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels(["ID", "用户名", "注册时间", "分析次数", "平均分", "操作"])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        users_layout.addWidget(self.users_table, stretch=1)
        self.content_stack.addWidget(users_page)

    def setup_actions_page(self):
        """设置动作库页面"""
        actions_page = QtWidgets.QWidget()
        actions_layout = QtWidgets.QVBoxLayout(actions_page)
        actions_layout.setContentsMargins(20, 20, 20, 20)
        actions_layout.setSpacing(15)

        # 动作分类标签
        self.action_tabs = QtWidgets.QTabWidget()

        # 添加分类标签
        categories = ["全部", "上肢训练", "下肢训练", "核心训练", "全身训练", "拉伸运动"]
        for category in categories:
            tab = QtWidgets.QWidget()
            self.action_tabs.addTab(tab, category)

            tab_layout = QtWidgets.QVBoxLayout(tab)
            tab_layout.setContentsMargins(0, 0, 0, 0)

            # 动作表格
            action_table = QtWidgets.QTableWidget()
            action_table.setColumnCount(5)
            action_table.setHorizontalHeaderLabels(["动作名称", "难度", "标准视频", "关键点", "操作"])
            action_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            action_table.verticalHeader().setVisible(False)

            tab_layout.addWidget(action_table)

        actions_layout.addWidget(self.action_tabs)

        # 添加动作按钮
        add_action_btn = QtWidgets.QPushButton("添加新动作")
        add_action_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
            }
        """)
        actions_layout.addWidget(add_action_btn, alignment=QtCore.Qt.AlignRight)

        self.content_stack.addWidget(actions_page)

    def setup_records_page(self):
        """设置分析记录页面"""
        records_page = QtWidgets.QWidget()
        records_layout = QtWidgets.QVBoxLayout(records_page)
        records_layout.setContentsMargins(20, 20, 20, 20)
        records_layout.setSpacing(15)

        # 筛选条件
        filter_frame = QtWidgets.QFrame()
        filter_layout = QtWidgets.QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(0, 0, 0, 0)

        # 用户筛选
        user_filter = QtWidgets.QComboBox()
        user_filter.addItems(["所有用户", "用户A", "用户B", "用户C"])
        filter_layout.addWidget(user_filter)

        # 动作筛选
        action_filter = QtWidgets.QComboBox()
        action_filter.addItems(["所有动作", "深蹲", "俯卧撑", "引体向上"])
        filter_layout.addWidget(action_filter)

        # 日期筛选
        date_filter = QtWidgets.QDateEdit()
        date_filter.setCalendarPopup(True)
        date_filter.setDate(QtCore.QDate.currentDate())
        filter_layout.addWidget(date_filter)

        # 搜索按钮
        search_btn = QtWidgets.QPushButton("筛选")
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                padding: 8px 15px;
            }
        """)
        filter_layout.addWidget(search_btn)

        records_layout.addWidget(filter_frame)

        # 记录表格
        self.records_table = QtWidgets.QTableWidget()
        self.records_table.setColumnCount(7)
        self.records_table.setHorizontalHeaderLabels(["ID", "用户", "动作", "得分", "分析时间", "视频", "详情"])
        self.records_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.records_table.verticalHeader().setVisible(False)

        records_layout.addWidget(self.records_table, stretch=1)
        self.content_stack.addWidget(records_page)

    def setup_settings_page(self):
        """设置系统设置页面"""
        settings_page = QtWidgets.QWidget()
        settings_layout = QtWidgets.QVBoxLayout(settings_page)
        settings_layout.setContentsMargins(20, 20, 20, 20)
        settings_layout.setSpacing(15)

        # 设置选项卡片
        settings_card = QtWidgets.QFrame()
        settings_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
            QLabel {
                font-size: 14px;
            }
        """)

        card_layout = QtWidgets.QVBoxLayout(settings_card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(15)

        # 评分标准设置
        score_title = QtWidgets.QLabel("⚖️ 评分标准设置")
        score_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        card_layout.addWidget(score_title)

        score_form = QtWidgets.QFormLayout()
        score_form.setHorizontalSpacing(20)

        self.strictness_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.strictness_slider.setRange(1, 10)
        self.strictness_slider.setValue(7)
        score_form.addRow("评分严格度:", self.strictness_slider)

        self.auto_save = QtWidgets.QCheckBox("自动保存分析结果")
        self.auto_save.setChecked(True)
        score_form.addRow(self.auto_save)

        card_layout.addLayout(score_form)

        # 系统参数设置
        system_title = QtWidgets.QLabel("⚙️ 系统参数设置")
        system_title.setStyleSheet("font-size: 16px; font-weight: bold; padding-top: 15px;")
        card_layout.addWidget(system_title)

        system_form = QtWidgets.QFormLayout()
        system_form.setHorizontalSpacing(20)

        self.max_users = QtWidgets.QSpinBox()
        self.max_users.setRange(1, 10000)
        self.max_users.setValue(5000)
        system_form.addRow("最大用户数:", self.max_users)

        self.storage_path = QtWidgets.QLineEdit()
        self.storage_path.setText("C:/FitnessAnalysis/Data")
        system_form.addRow("存储路径:", self.storage_path)

        browse_btn = QtWidgets.QPushButton("浏览...")
        browse_btn.setFixedWidth(80)
        browse_btn.clicked.connect(self.select_storage_path)
        system_form.addRow("", browse_btn)

        card_layout.addLayout(system_form)

        # 保存按钮
        save_btn = QtWidgets.QPushButton("保存设置")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
                margin-top: 20px;
            }
        """)
        card_layout.addWidget(save_btn, alignment=QtCore.Qt.AlignRight)

        settings_layout.addWidget(settings_card)
        self.content_stack.addWidget(settings_page)

    def setup_charts(self):
        """初始化图表"""
        # 分析趋势图
        trend_chart = QChart()
        trend_chart.setTitle("分析趋势")
        trend_chart.setAnimationOptions(QChart.SeriesAnimations)

        # 动作分布图
        dist_chart = QChart()
        dist_chart.setTitle("动作分布")
        dist_chart.setAnimationOptions(QChart.SeriesAnimations)

        self.trend_chart_view.setChart(trend_chart)
        self.dist_chart_view.setChart(dist_chart)

    def load_sample_data(self):
        """加载示例数据"""
        # 加载最近分析记录
        self.recent_table.setRowCount(5)
        records = [
            ["张三", "深蹲", "89", "2023-06-15 14:30", "已完成"],
            ["李四", "俯卧撑", "76", "2023-06-15 15:12", "已完成"],
            ["王五", "引体向上", "92", "2023-06-15 16:45", "已完成"],
            ["赵六", "平板支撑", "85", "2023-06-15 17:30", "分析中"],
            ["钱七", "深蹲", "81", "2023-06-15 18:15", "已完成"]
        ]

        for row, record in enumerate(records):
            for col, data in enumerate(record):
                item = QTableWidgetItem(data)
                self.recent_table.setItem(row, col, item)

        # 加载用户数据
        self.users_table.setRowCount(8)
        users = [
            ["1001", "张三", "2023-01-15", "128", "87.5", "查看"],
            ["1002", "李四", "2023-02-20", "95", "82.3", "查看"],
            ["1003", "王五", "2023-03-05", "156", "91.2", "查看"],
            ["1004", "赵六", "2023-03-18", "72", "78.9", "查看"],
            ["1005", "钱七", "2023-04-10", "113", "85.6", "查看"],
            ["1006", "孙八", "2023-05-22", "64", "80.1", "查看"],
            ["1007", "周九", "2023-06-01", "37", "83.4", "查看"],
            ["1008", "吴十", "2023-06-10", "29", "79.8", "查看"]
        ]

        for row, user in enumerate(users):
            for col, data in enumerate(user):
                item = QTableWidgetItem(data)
                self.users_table.setItem(row, col, item)

        # 加载分析记录
        self.records_table.setRowCount(10)
        records = [
            ["20230615001", "张三", "深蹲", "89", "2023-06-15 14:30", "查看", "详情"],
            ["20230615002", "李四", "俯卧撑", "76", "2023-06-15 15:12", "查看", "详情"],
            ["20230615003", "王五", "引体向上", "92", "2023-06-15 16:45", "查看", "详情"],
            ["20230615004", "赵六", "平板支撑", "85", "2023-06-15 17:30", "查看", "详情"],
            ["20230615005", "钱七", "深蹲", "81", "2023-06-15 18:15", "查看", "详情"],
            ["20230615006", "孙八", "仰卧起坐", "78", "2023-06-15 19:00", "查看", "详情"],
            ["20230615007", "周九", "深蹲", "88", "2023-06-15 20:30", "查看", "详情"],
            ["20230615008", "吴十", "俯卧撑", "74", "2023-06-15 21:15", "查看", "详情"],
            ["20230615009", "张三", "引体向上", "91", "2023-06-15 22:00", "查看", "详情"],
            ["20230615010", "李四", "平板支撑", "83", "2023-06-15 23:45", "查看", "详情"]
        ]

        for row, record in enumerate(records):
            for col, data in enumerate(record):
                item = QTableWidgetItem(data)
                self.records_table.setItem(row, col, item)

        # 更新图表数据
        self.update_charts()

    def update_charts(self):
        """更新图表数据"""
        # 分析趋势图
        trend_chart = self.trend_chart_view.chart()
        trend_chart.removeAllSeries()

        # 生成30天的随机数据
        days = [str(i) for i in range(1, 31)]  # 生成1-30的数字作为X轴
        counts = [random.randint(20, 50) for _ in range(30)]
        scores = [random.randint(70, 95) for _ in range(30)]

        # 分析次数柱状图
        count_series = QBarSeries()
        count_set = QBarSet("分析次数")
        for count in counts:
            count_set.append(count)
        count_series.append(count_set)
        trend_chart.addSeries(count_series)

        # 平均分折线图
        score_series = QtCharts.QLineSeries()
        score_series.setName("平均分")
        for i, score in enumerate(scores):
            score_series.append(i, score)
        trend_chart.addSeries(score_series)

        # X轴 - 使用1-30的数字
        axisX = QBarCategoryAxis()
        axisX.append(days)
        trend_chart.setAxisX(axisX, count_series)
        trend_chart.setAxisX(axisX, score_series)

        # Y轴
        axisY = QtCharts.QValueAxis()
        axisY.setRange(0, 100)
        trend_chart.setAxisY(axisY, count_series)

        axisY2 = QtCharts.QValueAxis()
        axisY2.setRange(60, 100)
        trend_chart.addAxis(axisY2, QtCore.Qt.AlignRight)
        score_series.attachAxis(axisY2)

        # 动作分布图保持不变...
        dist_chart = self.dist_chart_view.chart()
        dist_chart.removeAllSeries()

        actions = ["深蹲", "俯卧撑", "引体向上", "平板支撑", "仰卧起坐", "其他"]
        counts = [random.randint(50, 150) for _ in actions]

        pie_series = QtCharts.QPieSeries()
        for action, count in zip(actions, counts):
            slice_ = pie_series.append(action, count)
            slice_.setLabelVisible(False)

        pie_series.setLabelsVisible(False)
        dist_chart.addSeries(pie_series)
        dist_chart.legend().setVisible(True)
        dist_chart.legend().setAlignment(QtCore.Qt.AlignRight)

    def select_storage_path(self):
        """选择存储路径"""
        path = QFileDialog.getExistingDirectory(self, "选择存储路径")
        if path:
            self.storage_path.setText(path)

    def switch_content(self, index):
        """切换内容页面"""
        self.content_stack.setCurrentIndex(index)
        titles = ["数据总览", "用户管理", "动作库管理", "分析记录", "系统设置"]
        self.title_label.setText(titles[index])

        # 如果是仪表盘页面，更新数据
        if index == 0:
            self.update_charts()


if __name__ == "__main__":
    import sys
    from PyQt5 import QtChart as QtCharts

    app = QtWidgets.QApplication(sys.argv)

    # 设置应用程序样式和调色板
    app.setStyle("Fusion")
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(240, 240, 240))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(50, 50, 50))
    app.setPalette(palette)


    class MockMainWindow:
        def close(self):
            pass


    window = AdminPage(MockMainWindow())
    window.resize(1800, 1100)
    window.setWindowTitle("健身动作分析管理系统 - 管理后台")
    window.show()
    sys.exit(app.exec_())
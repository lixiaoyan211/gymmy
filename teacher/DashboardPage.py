from PyQt5 import QtWidgets, QtGui, QtCore


class DashboardPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_connections()

    def setup_ui(self):
        """设置仪表盘页面UI"""
        self.setup_main_layout()
        self.setup_header()
        self.setup_stats_cards()
        self.setup_recent_activities()

    def setup_connections(self):
        """设置信号连接"""
        # 这里可以添加各种信号连接
        pass

    def setup_main_layout(self):
        """设置主布局"""
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)

    def setup_header(self):
        """设置页面标题区域"""
        header_layout = QtWidgets.QHBoxLayout()

        # 主标题
        self.title_label = QtWidgets.QLabel("教学仪表盘")
        self.title_label.setStyleSheet("""
            font-size: 24px; 
            font-weight: bold; 
            color: #2c3e50;
        """)

        # 刷新按钮
        self.refresh_btn = QtWidgets.QPushButton("刷新数据")
        self.refresh_btn.setIcon(QtGui.QIcon("icons/refresh.png"))
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)

        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.refresh_btn)

        self.main_layout.addLayout(header_layout)

    def setup_stats_cards(self):
        """设置统计卡片区域"""
        cards_container = QtWidgets.QWidget()
        cards_layout = QtWidgets.QHBoxLayout(cards_container)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(15)

        # 定义卡片数据
        stats_data = [
            {
                "title": "学生总数",
                "value": "45",
                "color": "#3498db",
                "icon": "图片/学生总数.png",
                "tooltip": "当前注册学生总数"
            },
            {
                "title": "动作库",
                "value": "42",
                "color": "#2ecc71",
                "icon": "图片/动作库.png",
                "tooltip": "动作库中标准动作数量"
            },
            {
                "title": "待批改",
                "value": "8",
                "color": "#e74c3c",
                "icon": "图片/待批改.png",
                "tooltip": "待批改的学生作业数量"
            },
            {
                "title": "平均分",
                "value": "86.5",
                "color": "#f39c12",
                "icon": "图片/平均分.png",
                "tooltip": "学生平均成绩"
            }
        ]

        # 创建卡片
        for data in stats_data:
            card = self.create_stat_card(**data)
            cards_layout.addWidget(card)

        self.main_layout.addWidget(cards_container)

    def create_stat_card(self, title, value, color, icon, tooltip=""):
        """创建统一的统计卡片组件"""
        card = QtWidgets.QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
                padding: 15px;
            }}
            QLabel#value {{
                color: {color};
            }}
        """)
        card.setToolTip(tooltip)

        # 卡片布局
        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(10, 10, 10, 10)
        card_layout.setSpacing(8)

        # 图标
        icon_label = QtWidgets.QLabel()
        pixmap = QtGui.QPixmap(icon)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(80, 80, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            icon_label.setPixmap(pixmap)
        icon_label.setAlignment(QtCore.Qt.AlignCenter)
        card_layout.addWidget(icon_label)

        # 标题
        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold;
            color: #7f8c8d;
        """)
        title_label.setAlignment(QtCore.Qt.AlignCenter)
        card_layout.addWidget(title_label)

        # 数值
        value_label = QtWidgets.QLabel(value)
        value_label.setObjectName("value")
        value_label.setStyleSheet("""
            font-size: 28px; 
            font-weight: bold;
        """)
        value_label.setAlignment(QtCore.Qt.AlignCenter)
        card_layout.addWidget(value_label)

        # 添加点击效果
        card.setCursor(QtCore.Qt.PointingHandCursor)
        card.mousePressEvent = lambda e: self.handle_stat_card_click(title)

        return card

    def setup_recent_activities(self):
        """设置最近活动区域"""
        container = QtWidgets.QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)

        container_layout = QtWidgets.QVBoxLayout(container)
        container_layout.setContentsMargins(15, 15, 15, 15)
        container_layout.setSpacing(10)

        # 标题和操作按钮
        header_layout = QtWidgets.QHBoxLayout()

        title = QtWidgets.QLabel("最近活动")
        title.setStyleSheet("""
            font-size: 18px; 
            font-weight: bold; 
            color: #2c3e50;
            border-bottom: 1px solid #eee; 
            padding-bottom: 10px;
        """)

        view_all_btn = QtWidgets.QPushButton("查看全部")
        view_all_btn.setStyleSheet("""
            QPushButton {
                color: #3498db;
                border: none;
                padding: 5px;
            }
            QPushButton:hover {
                text-decoration: underline;
            }
        """)

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(view_all_btn)
        container_layout.addLayout(header_layout)

        # 活动表格
        self.setup_activities_table(container_layout)

        self.main_layout.addWidget(container, stretch=1)

    def setup_activities_table(self, layout):
        """设置活动表格"""
        self.recent_table = QtWidgets.QTableWidget()
        self.recent_table.setColumnCount(5)  # 增加操作列
        self.recent_table.setHorizontalHeaderLabels(["学生", "动作", "提交时间", "状态", "操作"])
        self.recent_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.recent_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)

        # 设置自定义样式
        self.recent_table.setStyleSheet("""
            QTableWidget {
                border: none;
                alternate-background-color: #f9f9f9;
            }
            QTableWidget::item {
                padding: 8px;
            }
        """)
        self.recent_table.setAlternatingRowColors(True)

        # 加载示例数据
        self.load_recent_activities()

        layout.addWidget(self.recent_table)

    def load_recent_activities(self):
        """加载最近活动数据"""
        activities = [
            ["张三", "深蹲", "2023-05-15 14:30", "已分析", ""],
            ["李四", "卧推", "2023-05-15 13:45", "待批改", ""],
            ["王五", "硬拉", "2023-05-14 16:20", "已分析", ""],
            ["赵六", "引体向上", "2023-05-14 10:15", "已分析", ""],
            ["钱七", "深蹲", "2023-05-13 09:30", "待批改", ""]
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

    def handle_stat_card_click(self, card_title):
        """处理统计卡片点击事件"""
        # 这里可以添加卡片点击后的逻辑
        print(f"点击了卡片: {card_title}")
        # 例如: self.parent().switch_to_page(card_title)
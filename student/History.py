from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QDateTime
from zhipuai import ZhipuAI


class ChatWidget(QtWidgets.QWidget):
    """完整的聊天组件"""

    def __init__(self, contact_name="AI助手", icon_path="ai_icon.png"):
        super().__init__()
        self.contact_name = contact_name
        self.icon_path = icon_path
        self.setup_ui()
        self.setup_connections()

        # 初始化智谱AI客户端
        self.client = ZhipuAI(api_key="5f40bac83f0748bc8fd424e6382a995a.TJazSuwnptQxWsyv")
        self.ai_response_timer = QtCore.QTimer()
        self.ai_response_timer.timeout.connect(self.get_zhipu_response)
        self.conversation_history = []
        self.init_chat_history()

    def setup_ui(self):
        """设置UI界面"""
        self.setObjectName("ChatWidget")
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f7fa;
                font-family: 'Microsoft YaHei';
            }
        """)

        # 主垂直布局
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 聊天标题栏
        self.setup_chat_header()

        # 聊天消息区域
        self.setup_chat_area()

        # 消息输入区域
        self.setup_input_area()

    def setup_connections(self):
        """设置信号连接"""
        self.send_btn.clicked.connect(self.send_message)
        self.message_input.keyPressEvent = self.on_text_edit_key_press

    def setup_chat_header(self):
        """设置聊天标题栏"""
        self.chat_header = QtWidgets.QFrame()
        self.chat_header.setFixedHeight(60)
        self.chat_header.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QLabel {
                color: white;  /* 文字颜色设为白色 */
            }
        """)

        self.header_layout = QtWidgets.QHBoxLayout(self.chat_header)
        self.header_layout.setContentsMargins(20, 0, 20, 0)
        self.header_layout.setSpacing(15)

        # 联系人信息
        self.contact_info = QtWidgets.QWidget()
        self.contact_info.setStyleSheet("background-color: transparent;")
        self.contact_info_layout = QtWidgets.QHBoxLayout(self.contact_info)
        self.contact_info_layout.setContentsMargins(0, 0, 0, 0)
        self.contact_info_layout.setSpacing(12)

        # 圆形头像
        self.contact_avatar = QtWidgets.QLabel()
        self.contact_avatar.setFixedSize(42, 42)
        self.setup_circular_avatar(self.icon_path)

        # 联系人名称
        self.contact_name_label = QtWidgets.QLabel(self.contact_name)
        self.contact_name_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
                background-color: transparent;
            }
        """)

        self.contact_info_layout.addWidget(self.contact_avatar)
        self.contact_info_layout.addWidget(self.contact_name_label)
        self.contact_info_layout.addStretch()
        self.header_layout.addWidget(self.contact_info)

        # 功能按钮
        self.setup_header_buttons()
        self.main_layout.addWidget(self.chat_header)

    def setup_header_buttons(self):
        """设置标题栏按钮"""
        self.header_buttons = QtWidgets.QWidget()
        self.header_buttons.setStyleSheet("background-color: transparent;")
        self.header_buttons_layout = QtWidgets.QHBoxLayout(self.header_buttons)
        self.header_buttons_layout.setContentsMargins(0, 0, 0, 0)
        self.header_buttons_layout.setSpacing(15)

        # 创建按钮
        self.video_call_btn = self.create_header_button("📹", "视频通话")
        self.voice_call_btn = self.create_header_button("🎙", "语音通话")
        self.more_btn = self.create_header_button("⋮", "更多")

        self.header_buttons_layout.addWidget(self.video_call_btn)
        self.header_buttons_layout.addWidget(self.voice_call_btn)
        self.header_buttons_layout.addWidget(self.more_btn)
        self.header_layout.addWidget(self.header_buttons)

    def create_header_button(self, icon, tooltip):
        """创建标题栏按钮"""
        btn = QtWidgets.QPushButton(icon)
        btn.setFixedSize(36, 36)
        btn.setToolTip(tooltip)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 18px;
                font-size: 16px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QToolTip {
                font-size: 12px;
                padding: 5px;
            }
        """)
        return btn

    def setup_chat_area(self):
        """设置聊天消息区域"""
        self.chat_area = QtWidgets.QScrollArea()
        self.chat_area.setWidgetResizable(True)
        self.chat_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.chat_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #f5f7fa;
            }
            QScrollBar:vertical {
                width: 8px;
                background: #f5f7fa;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #d1d5db;
                min-height: 30px;
                border-radius: 4px;
            }
        """)

        self.chat_content = QtWidgets.QWidget()
        self.chat_content.setStyleSheet("background-color: #f5f7fa;")
        self.chat_layout = QtWidgets.QVBoxLayout(self.chat_content)
        self.chat_layout.setContentsMargins(25, 15, 25, 15)
        self.chat_layout.setSpacing(12)
        self.chat_layout.addStretch()

        self.chat_area.setWidget(self.chat_content)
        self.main_layout.addWidget(self.chat_area)

    def setup_input_area(self):
        """设置消息输入区域"""
        self.input_area = QtWidgets.QFrame()
        self.input_area.setFixedHeight(160)
        self.input_area.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-top: 1px solid #e5e7eb;
                border-bottom-left-radius: 8px;
                border-bottom-right-radius: 8px;
            }
        """)

        self.input_layout = QtWidgets.QVBoxLayout(self.input_area)
        self.input_layout.setContentsMargins(15, 10, 15, 15)
        self.input_layout.setSpacing(10)

        # 工具栏
        self.setup_toolbar()

        # 消息输入框
        self.message_input = QtWidgets.QTextEdit()
        self.message_input.setPlaceholderText("输入您的问题...")
        self.message_input.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 6px;
                padding: 12px;
                font-size: 15px;
                min-height: 60px;
            }
            QTextEdit:focus {
                border: 1px solid #3b82f6;
            }
        """)
        self.input_layout.addWidget(self.message_input)

        # 发送按钮
        self.send_btn = QtWidgets.QPushButton("发送")
        self.send_btn.setFixedHeight(36)
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
        """)

        btn_container = QtWidgets.QWidget()
        btn_layout = QtWidgets.QHBoxLayout(btn_container)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.addStretch()
        btn_layout.addWidget(self.send_btn)
        self.input_layout.addWidget(btn_container)
        self.main_layout.addWidget(self.input_area)

    def setup_toolbar(self):
        """设置工具栏"""
        self.toolbar = QtWidgets.QWidget()
        self.toolbar_layout = QtWidgets.QHBoxLayout(self.toolbar)
        self.toolbar_layout.setContentsMargins(0, 0, 0, 0)
        self.toolbar_layout.setSpacing(12)

        # 工具栏按钮
        buttons = [
            ("😊", "表情"),
            ("🖼", "图片"),
            ("📁", "文件"),
            ("🎤", "语音")
        ]

        for icon, tooltip in buttons:
            btn = QtWidgets.QPushButton(icon)
            btn.setFixedSize(32, 32)
            btn.setToolTip(tooltip)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 16px;
                    font-size: 14px;
                }
                QPushButton:hover {
                    opacity: 0.9;
                }
            """)
            self.toolbar_layout.addWidget(btn)

        self.toolbar_layout.addStretch()
        self.input_layout.addWidget(self.toolbar)

    def setup_circular_avatar(self, image_path):
        """设置圆形头像"""
        pixmap = QtGui.QPixmap(image_path)
        if not pixmap.isNull():
            mask = QtGui.QPixmap(42, 42)
            mask.fill(QtCore.Qt.transparent)

            painter = QtGui.QPainter(mask)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            painter.setBrush(QtCore.Qt.white)
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawEllipse(0, 0, 42, 42)
            painter.end()

            scaled = pixmap.scaled(42, 42, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
            self.contact_avatar.setPixmap(scaled)
            self.contact_avatar.setMask(mask.mask())

    def clear_chat_area(self):
        """清空聊天区域"""
        for i in reversed(range(self.chat_layout.count())):
            widget = self.chat_layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()
        self.chat_layout.addStretch()

    def init_chat_history(self):
        """初始化聊天历史记录"""
        self.add_message(self.contact_name, f"您好！这是对{self.contact_name}动作进行的分析窗口。",
                         QDateTime.currentDateTime(),
                         False)

    def send_message(self):
        """发送消息"""
        message = self.message_input.toPlainText().strip()
        if not message:
            return

        # 添加用户消息
        self.add_message("我", message, QDateTime.currentDateTime(), True)
        self.conversation_history.append({"role": "user", "content": message})

        # 清空输入框
        self.message_input.clear()

        # 添加"等待AI生成"提示
        self.add_loading_message()

        # 调用智谱AI接口
        self.ai_response_timer.start(100)

    def add_loading_message(self):
        """添加'等待AI生成'提示"""
        self.loading_message_id = "loading_" + str(QDateTime.currentMSecsSinceEpoch())

        # 创建消息气泡
        bubble = QtWidgets.QFrame()
        bubble.setObjectName(self.loading_message_id)
        bubble.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 10px;
                max-width: 700%;
            }
        """)

        # 消息布局
        bubble_layout = QtWidgets.QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(10, 10, 10, 10)
        bubble_layout.setSpacing(5)

        # 发送者名称
        sender_label = QtWidgets.QLabel(self.contact_name)
        sender_label.setStyleSheet("font-weight: bold; font-size: 24px;")
        bubble_layout.addWidget(sender_label)

        # 消息内容
        content_label = QtWidgets.QLabel("等待AI生成...")
        content_label.setStyleSheet("font-size: 24px; color: #888888; font-style: italic;")
        content_label.setWordWrap(True)
        bubble_layout.addWidget(content_label)

        # 添加到聊天区域
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble)
        self.scroll_to_bottom()

    def get_zhipu_response(self):
        """调用智谱AI接口获取回复"""
        self.ai_response_timer.stop()  # 停止定时器

        # 先移除"等待AI生成"提示
        self.remove_loading_message()

        try:
            # 使用新版API调用
            response = self.client.chat.completions.create(
                model="glm-4",  # 使用GLM-4模型
                messages=self.conversation_history,
                temperature=0.7,
                top_p=0.9
            )

            ai_response = response.choices[0].message.content
            self.add_message(self.contact_name, ai_response, QDateTime.currentDateTime(), False)
            self.conversation_history.append({"role": "assistant", "content": ai_response})

        except Exception as e:
            error_msg = f"AI服务暂时不可用: {str(e)}"
            self.add_message(self.contact_name, error_msg, QDateTime.currentDateTime(), False)
            print(f"智谱AI调用错误: {e}")

    def remove_loading_message(self):
        """移除'等待AI生成'提示"""
        if hasattr(self, 'loading_message_id'):
            loading_message = self.chat_content.findChild(QtWidgets.QFrame, self.loading_message_id)
            if loading_message:
                loading_message.deleteLater()

    def add_message(self, sender, content, timestamp, is_me):
        """添加消息到聊天区域"""
        # 创建消息气泡
        bubble = QtWidgets.QFrame()
        bubble.setStyleSheet("""
            QFrame {
                background-color: %s;
                border-radius: 8px;
                padding: 10px;
                max-width: 700%%;
            }
        """ % ("#95EC69" if is_me else "white"))

        # 消息布局
        bubble_layout = QtWidgets.QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(10, 10, 10, 10)
        bubble_layout.setSpacing(5)

        # 发送者名称
        if not is_me:
            sender_label = QtWidgets.QLabel(sender)
            sender_label.setStyleSheet("font-weight: bold; font-size: 20px;")
            bubble_layout.addWidget(sender_label)

        # 消息内容
        content_label = QtWidgets.QLabel(content)
        content_label.setStyleSheet("font-size: 24x;")
        content_label.setWordWrap(True)
        bubble_layout.addWidget(content_label)

        # 时间戳
        time_label = QtWidgets.QLabel(timestamp.toString("hh:mm"))
        time_label.setStyleSheet("font-size: 18px; color: #888888;")
        time_label.setAlignment(QtCore.Qt.AlignRight)
        bubble_layout.addWidget(time_label)

        # 添加到聊天区域
        if is_me:
            # 用户消息靠右
            container = QtWidgets.QWidget()
            container_layout = QtWidgets.QHBoxLayout(container)
            container_layout.setContentsMargins(0, 0, 0, 0)
            container_layout.addStretch()
            container_layout.addWidget(bubble)
            self.chat_layout.insertWidget(self.chat_layout.count() - 1, container)
        else:
            # AI消息靠左
            self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble)

        # 滚动到底部
        self.scroll_to_bottom()

    def scroll_to_bottom(self):
        """滚动到聊天区域底部"""
        scroll_bar = self.chat_area.verticalScrollBar()
        scroll_bar.setValue(scroll_bar.maximum())

    def on_text_edit_key_press(self, event):
        """处理键盘事件"""
        # 调用原始的keyPressEvent处理其他按键
        QtWidgets.QTextEdit.keyPressEvent(self.message_input, event)

        # 检查是否是回车键（但不包括Shift+Enter）
        if event.key() == QtCore.Qt.Key_Return and not event.modifiers() & QtCore.Qt.ShiftModifier:
            self.send_message()


class HistoryPage(QtWidgets.QWidget):
    """历史记录页面"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.load_sample_data()
        self.setup_connections()

    def setup_ui(self):
        """设置UI界面"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f3f4f6;
                font-family: 'Microsoft YaHei';
            }
        """)

        # 主水平布局
        main_layout = QtWidgets.QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # 左侧面板 - 历史记录
        left_panel = QtWidgets.QFrame()
        left_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #e5e7eb;
            }
        """)
        left_panel.setMinimumWidth(380)
        left_panel.setMaximumWidth(450)
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        left_layout.setContentsMargins(15, 15, 15, 15)
        left_layout.setSpacing(15)

        # 标题
        title_label = QtWidgets.QLabel("历史记录")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #1f2937;
                padding-bottom: 5px;
                border-bottom: 2px solid #3b82f6;
            }
        """)
        left_layout.addWidget(title_label)

        # 筛选区域
        self.setup_filter_area(left_layout)

        # 历史记录表格
        self.setup_history_table(left_layout)

        main_layout.addWidget(left_panel)

        # 右侧面板 - 聊天窗口
        right_panel = QtWidgets.QFrame()
        right_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #e5e7eb;
            }
        """)
        right_layout = QtWidgets.QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # 创建聊天窗口
        self.chat_widget = ChatWidget("AI健身助手", "ai_icon.png")
        right_layout.addWidget(self.chat_widget)

        main_layout.addWidget(right_panel, stretch=1)

    def setup_filter_area(self, layout):
        """设置筛选区域"""
        filter_frame = QtWidgets.QFrame()
        filter_frame.setStyleSheet("""
            QFrame {
                background-color: #f9fafb;
                border-radius: 6px;
                border: 1px solid #e5e7eb;
            }
        """)
        filter_layout = QtWidgets.QVBoxLayout(filter_frame)
        filter_layout.setContentsMargins(12, 12, 12, 12)
        filter_layout.setSpacing(12)

        # 动作筛选
        action_label = QtWidgets.QLabel("动作类型:")
        action_label.setStyleSheet("font-size: 14px; color: #4b5563;")
        filter_layout.addWidget(action_label)

        self.action_filter = QtWidgets.QComboBox()
        self.action_filter.addItems(["所有动作", "深蹲", "俯卧撑", "引体向上", "平板支撑", "仰卧起坐"])
        self.action_filter.setStyleSheet("""
            QComboBox {
                height: 36px;
                padding: 0 10px;
                border: 1px solid #e5e7eb;
                border-radius: 6px;
                font-size: 14px;
            }
            QComboBox:hover {
                border-color: #9ca3af;
            }
            QComboBox::drop-down {
                width: 30px;
                border: none;
            }
        """)
        filter_layout.addWidget(self.action_filter)

        # 日期筛选
        date_label = QtWidgets.QLabel("日期范围:")
        date_label.setStyleSheet("font-size: 14px; color: #4b5563;")
        filter_layout.addWidget(date_label)

        date_layout = QtWidgets.QHBoxLayout()
        date_layout.setSpacing(8)

        self.start_date = QtWidgets.QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QtCore.QDate.currentDate().addDays(-7))
        self.start_date.setStyleSheet("""
            QDateEdit {
                height: 36px;
                padding: 0 10px;
                border: 1px solid #e5e7eb;
                border-radius: 6px;
                font-size: 14px;
            }
        """)

        self.end_date = QtWidgets.QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QtCore.QDate.currentDate())
        self.end_date.setStyleSheet(self.start_date.styleSheet())

        date_layout.addWidget(self.start_date)
        date_layout.addWidget(QtWidgets.QLabel("至"))
        date_layout.addWidget(self.end_date)
        filter_layout.addLayout(date_layout)

        # 按钮区域
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(10)

        self.search_btn = QtWidgets.QPushButton("搜索")
        self.search_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                height: 36px;
                font-size: 14px;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)

        self.export_btn = QtWidgets.QPushButton("导出记录")
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 6px;
                height: 36px;
                font-size: 14px;
                padding: 0 20px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)

        btn_layout.addWidget(self.search_btn)
        btn_layout.addWidget(self.export_btn)
        filter_layout.addLayout(btn_layout)

        layout.addWidget(filter_frame)

    def setup_history_table(self, layout):
        """设置历史记录表格"""
        self.history_table = QtWidgets.QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels(["日期", "动作", "评分", "分析时间", "视频", "详情"])

        # 设置表格样式
        self.history_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #e5e7eb;
                border-radius: 6px;
                font-size: 14px;
                gridline-color: #e5e7eb;
                selection-background-color: #dbeafe;
                selection-color: #1e40af;
            }
            QHeaderView::section {
                background-color: #f3f4f6;
                padding: 8px;
                border: none;
                font-weight: bold;
                color: #374151;
            }
            QTableWidget::item {
                padding: 8px;
            }
        """)

        # 表格属性设置
        self.history_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.history_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.history_table.setAlternatingRowColors(True)

        layout.addWidget(self.history_table, stretch=1)

    def setup_connections(self):
        """设置信号连接"""
        self.search_btn.clicked.connect(self.on_search_clicked)
        self.export_btn.clicked.connect(self.on_export_clicked)

    def on_search_clicked(self):
        """搜索按钮点击事件"""
        action = self.action_filter.currentText()
        start_date = self.start_date.date().toString("yyyy-MM-dd")
        end_date = self.end_date.date().toString("yyyy-MM-dd")
        print(f"搜索: {action}, 从 {start_date} 到 {end_date}")

    def on_export_clicked(self):
        """导出按钮点击事件"""
        print("导出记录")

    def load_sample_data(self):
        """加载示例数据"""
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
                item = QtWidgets.QTableWidgetItem(data)
                if col == 2:  # 评分列
                    score = int(data)
                    if score >= 90:
                        item.setForeground(QtGui.QColor("#10b981"))  # 绿色
                    elif score >= 80:
                        item.setForeground(QtGui.QColor("#f59e0b"))  # 黄色
                    else:
                        item.setForeground(QtGui.QColor("#ef4444"))  # 红色
                self.history_table.setItem(row, col, item)


if __name__ == "__main__":
    import sys

    app = QtWidgets.QApplication(sys.argv)


    # 测试代码 - 需要配合主窗口使用
    class MockMainWindow:
        def switch_to_page(self, index):
            print(f"切换到页面: {index}")


    window = HistoryPage(MockMainWindow())
    window.resize(1200, 800)
    window.show()

    sys.exit(app.exec_())
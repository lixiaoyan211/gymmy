from PyQt5 import QtCore, QtGui, QtWidgets

class ActionLibraryPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """设置动作库页面"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题和操作按钮
        header_layout = QtWidgets.QHBoxLayout()

        title = QtWidgets.QLabel("动作库管理")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(10)

        self.add_btn = QtWidgets.QPushButton("添加动作")
        self.add_btn.setStyleSheet("background-color: #2ecc71;")
        self.add_btn.setIcon(QtGui.QIcon("icons/add.png"))

        self.import_btn = QtWidgets.QPushButton("批量导入")
        self.import_btn.setStyleSheet("background-color: #3498db;")
        self.import_btn.setIcon(QtGui.QIcon("icons/import.png"))

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.import_btn)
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
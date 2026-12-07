# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets


class ActionsPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """设置UI布局"""
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # 动作分类标签
        self.setup_action_tabs()

        # 添加动作按钮
        self.setup_add_button()

    def setup_action_tabs(self):
        """设置动作分类标签"""
        self.action_tabs = QtWidgets.QTabWidget()

        # 添加分类标签
        categories = ["全部", "上肢训练", "下肢训练", "核心训练", "全身训练", "拉伸运动"]
        for category in categories:
            tab = QtWidgets.QWidget()
            self.action_tabs.addTab(tab, category)

            # 每个标签页的布局
            tab_layout = QtWidgets.QVBoxLayout(tab)
            tab_layout.setContentsMargins(0, 0, 0, 0)

            # 动作表格
            action_table = QtWidgets.QTableWidget()
            action_table.setColumnCount(5)
            action_table.setHorizontalHeaderLabels(["动作名称", "难度", "标准视频", "关键点", "操作"])
            action_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
            action_table.verticalHeader().setVisible(False)

            tab_layout.addWidget(action_table)

        self.layout.addWidget(self.action_tabs)

    def setup_add_button(self):
        """设置添加动作按钮"""
        add_btn = QtWidgets.QPushButton("添加新动作")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
            }
        """)
        self.layout.addWidget(add_btn, alignment=QtCore.Qt.AlignRight)
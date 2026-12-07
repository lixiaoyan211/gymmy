# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets


class UsersPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_sample_data()

    def setup_ui(self):
        """设置UI布局"""
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # 搜索栏
        self.setup_search_bar()

        # 用户表格
        self.setup_user_table()

    def setup_search_bar(self):
        """设置搜索栏"""
        search_frame = QtWidgets.QFrame()
        search_layout = QtWidgets.QHBoxLayout(search_frame)
        search_layout.setContentsMargins(0, 0, 0, 0)

        # 搜索框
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

        # 搜索按钮
        search_btn = QtWidgets.QPushButton("搜索")
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                padding: 8px 15px;
            }
        """)
        search_layout.addWidget(search_btn)

        # 添加用户按钮
        add_btn = QtWidgets.QPushButton("添加用户")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 8px 15px;
            }
        """)
        search_layout.addWidget(add_btn)

        self.layout.addWidget(search_frame)

    def setup_user_table(self):
        """设置用户表格"""
        self.users_table = QtWidgets.QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels(["ID", "用户名", "注册时间", "分析次数", "平均分", "操作"])
        self.users_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        self.layout.addWidget(self.users_table, stretch=1)

    def load_sample_data(self):
        """加载示例数据"""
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
                item = QtWidgets.QTableWidgetItem(data)
                self.users_table.setItem(row, col, item)
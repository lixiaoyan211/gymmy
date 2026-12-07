# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets


class RecordsPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_sample_data()

    def setup_ui(self):
        """设置UI布局"""
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # 筛选条件
        self.setup_filters()

        # 记录表格
        self.setup_records_table()

    def setup_filters(self):
        """设置筛选条件"""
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

        self.layout.addWidget(filter_frame)

    def setup_records_table(self):
        """设置记录表格"""
        self.records_table = QtWidgets.QTableWidget()
        self.records_table.setColumnCount(7)
        self.records_table.setHorizontalHeaderLabels(["ID", "用户", "动作", "得分", "分析时间", "视频", "详情"])
        self.records_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.records_table.verticalHeader().setVisible(False)

        self.layout.addWidget(self.records_table, stretch=1)

    def load_sample_data(self):
        """加载示例数据"""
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
                item = QtWidgets.QTableWidgetItem(data)
                self.records_table.setItem(row, col, item)
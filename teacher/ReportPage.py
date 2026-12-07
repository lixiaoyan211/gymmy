from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog, QMessageBox
import os
import json


class ReportPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_report_data()
        self.setup_connections()

    def setup_ui(self):
        """设置成绩报告页面"""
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
            QComboBox {
                padding: 5px;
                border-radius: 4px;
                border: 1px solid #d9d9d9;
            }
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #d9d9d9;
            }
        """)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题和筛选区域
        self.setup_filter_section(layout)

        # 成绩表格区域
        self.setup_report_table(layout)

        # 图表区域
        self.setup_chart_section(layout)

    def setup_filter_section(self, layout):
        """设置筛选区域"""
        header_layout = QtWidgets.QHBoxLayout()

        # 标题
        title = QtWidgets.QLabel("成绩报告")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        # 筛选控件
        filter_layout = QtWidgets.QHBoxLayout()
        filter_layout.setSpacing(10)

        # 班级筛选
        self.class_combo = QtWidgets.QComboBox()
        self.class_combo.addItems(["全部班级", "健身1班", "健身2班", "私教班"])
        filter_layout.addWidget(QtWidgets.QLabel("班级:"))
        filter_layout.addWidget(self.class_combo)

        # 动作筛选
        self.action_combo = QtWidgets.QComboBox()
        self.action_combo.addItems(["全部动作", "深蹲", "卧推", "硬拉", "引体向上"])
        filter_layout.addWidget(QtWidgets.QLabel("动作:"))
        filter_layout.addWidget(self.action_combo)

        # 筛选按钮
        self.filter_btn = QtWidgets.QPushButton("筛选")
        self.filter_btn.setStyleSheet("background-color: #3498db;")
        self.filter_btn.setIcon(QtGui.QIcon("icons/filter.png"))
        filter_layout.addWidget(self.filter_btn)

        # 导出按钮
        self.export_btn = QtWidgets.QPushButton("导出报告")
        self.export_btn.setStyleSheet("background-color: #f39c12;")
        self.export_btn.setIcon(QtGui.QIcon("icons/export.png"))
        filter_layout.addWidget(self.export_btn)

        header_layout.addLayout(filter_layout)
        layout.addLayout(header_layout)

    def setup_report_table(self, layout):
        """设置成绩表格区域"""
        self.report_table = QtWidgets.QTableWidget()
        self.report_table.setColumnCount(6)
        self.report_table.setHorizontalHeaderLabels(["学号", "姓名", "班级", "动作", "得分", "分析时间"])
        self.report_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.report_table.verticalHeader().setVisible(False)
        self.report_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.report_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)

        # 设置表格样式
        self.report_table.setStyleSheet("""
            QTableWidget {
                alternate-background-color: #f9f9f9;
            }
            QTableWidget::item {
                padding: 5px;
            }
        """)

        layout.addWidget(self.report_table, stretch=1)

    def setup_chart_section(self, layout):
        """设置图表区域"""
        chart_frame = QtWidgets.QFrame()
        chart_frame.setFixedHeight(300)

        chart_layout = QtWidgets.QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(15, 15, 15, 15)

        # 图表标题
        chart_title = QtWidgets.QLabel("成绩分布图")
        chart_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #2c3e50; border-bottom: 1px solid #eee; padding-bottom: 10px;")
        chart_layout.addWidget(chart_title)

        # 图表占位区域
        self.chart_label = QtWidgets.QLabel("图表区域")
        self.chart_label.setAlignment(QtCore.Qt.AlignCenter)
        self.chart_label.setStyleSheet("font-size: 16px; color: #7f8c8d;")
        chart_layout.addWidget(self.chart_label, stretch=1)

        layout.addWidget(chart_frame)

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
                item.setTextAlignment(QtCore.Qt.AlignCenter)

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

    def setup_connections(self):
        """设置信号槽连接"""
        self.filter_btn.clicked.connect(self.apply_filters)
        self.export_btn.clicked.connect(self.export_report)

    def apply_filters(self):
        """应用筛选条件"""
        class_filter = self.class_combo.currentText()
        action_filter = self.action_combo.currentText()

        # 在实际应用中，这里应该根据筛选条件从数据库重新加载数据
        # 这里只是演示筛选逻辑
        for row in range(self.report_table.rowCount()):
            class_text = self.report_table.item(row, 2).text()
            action_text = self.report_table.item(row, 3).text()

            class_match = (class_filter == "全部班级") or (class_text == class_filter)
            action_match = (action_filter == "全部动作") or (action_text == action_filter)

            self.report_table.setRowHidden(row, not (class_match and action_match))

    def export_report(self):
        """导出成绩报告"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getSaveFileName(
            self, "导出成绩报告", "", "Excel 文件 (*.xlsx);;CSV 文件 (*.csv)"
        )

        if file_path:
            # 在实际应用中，这里应该实现导出逻辑
            QMessageBox.information(self, "导出成功", f"成绩报告已导出到: {file_path}")

    def update_chart(self):
        """更新图表显示"""
        # 在实际应用中，这里应该根据当前数据更新图表
        pass
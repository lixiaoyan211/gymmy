# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5 import QtChart
from PyQt5.QtChart import QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis, QValueAxis
from PyQt5.QtWidgets import QTableWidgetItem, QHeaderView
import random


class DashboardPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_sample_data()
        self.set_style()

    def set_style(self):
        """设置企业风格样式表"""
        self.setStyleSheet("""
            QWidget {
                font-family: 'Microsoft YaHei', Arial, sans-serif;
                background-color: #f5f7fa;
            }
            QLabel {
                color: #333333;
            }
            QFrame {
                background-color: white;
                border-radius: 8px;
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
        """)

    def setup_ui(self):
        """设置UI布局"""
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # 数据卡片
        self.setup_data_cards()

        # 图表行
        self.setup_charts()

        # 最近记录
        self.setup_recent_records()

    def setup_data_cards(self):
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

        self.layout.addWidget(card_frame)

    def create_data_card(self, color, title, value, desc):
        """创建单个数据卡片"""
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

        layout = QtWidgets.QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)

        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
        layout.addWidget(title_label)

        value_label = QtWidgets.QLabel(value)
        value_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(value_label)

        desc_label = QtWidgets.QLabel(desc)
        desc_label.setStyleSheet("font-size: 12px; color: #95a5a6;")
        layout.addWidget(desc_label)

        return card

    def setup_charts(self):
        """设置图表"""
        chart_row = QtWidgets.QWidget()
        chart_layout = QtWidgets.QHBoxLayout(chart_row)
        chart_layout.setContentsMargins(0, 0, 0, 0)
        chart_layout.setSpacing(15)

        # 分析趋势图
        self.trend_chart_frame = self.create_chart_frame("📈 分析趋势 (最近30天)")
        self.trend_chart_view = QChartView()
        self.trend_chart_view.setStyleSheet("background: transparent;")
        self.trend_chart_frame.layout().addWidget(self.trend_chart_view)
        chart_layout.addWidget(self.trend_chart_frame, stretch=2)

        # 动作分布图
        self.dist_chart_frame = self.create_chart_frame("📊 动作分布")
        self.dist_chart_view = QChartView()
        self.dist_chart_view.setStyleSheet("background: transparent;")
        self.dist_chart_frame.layout().addWidget(self.dist_chart_view)
        chart_layout.addWidget(self.dist_chart_frame, stretch=1)

        self.layout.addWidget(chart_row)

    def create_chart_frame(self, title):
        """创建图表框架"""
        frame = QtWidgets.QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        frame.setMinimumHeight(300)

        layout = QtWidgets.QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)

        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("font-size: 16px; padding: 15px;")
        layout.addWidget(title_label)

        return frame

    def setup_recent_records(self):
        """设置最近记录表格"""
        frame = QtWidgets.QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)

        layout = QtWidgets.QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)

        title = QtWidgets.QLabel("🕒 最近分析记录")
        title.setStyleSheet("font-size: 16px; padding: 15px;")
        layout.addWidget(title)

        # 创建表格
        self.recent_table = QtWidgets.QTableWidget()
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels(["用户", "动作", "得分", "时间", "状态"])
        self.recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        layout.addWidget(self.recent_table)
        self.layout.addWidget(frame, stretch=1)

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

        # 更新图表
        self.update_charts()

    def update_charts(self):
        """更新图表数据"""
        # 分析趋势图
        trend_chart = QChart()
        trend_chart.setTitle("分析趋势")
        trend_chart.setAnimationOptions(QChart.SeriesAnimations)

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
        score_series = QtChart.QLineSeries()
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
        axisY = QtChart.QValueAxis()
        axisY.setRange(0, 100)
        trend_chart.setAxisY(axisY, count_series)

        axisY2 = QtChart.QValueAxis()
        axisY2.setRange(60, 100)
        trend_chart.addAxis(axisY2, QtCore.Qt.AlignRight)
        score_series.attachAxis(axisY2)

        self.trend_chart_view.setChart(trend_chart)

        # 动作分布图
        dist_chart = QChart()
        dist_chart.setTitle("动作分布")
        dist_chart.setAnimationOptions(QChart.SeriesAnimations)

        actions = ["深蹲", "俯卧撑", "引体向上", "平板支撑", "仰卧起坐", "其他"]
        counts = [random.randint(50, 150) for _ in actions]

        pie_series = QtChart.QPieSeries()
        for action, count in zip(actions, counts):
            slice_ = pie_series.append(action, count)
            slice_.setLabelVisible(False)

        pie_series.setLabelsVisible(False)
        dist_chart.addSeries(pie_series)
        dist_chart.legend().setVisible(True)
        dist_chart.legend().setAlignment(QtCore.Qt.AlignRight)

        self.dist_chart_view.setChart(dist_chart)
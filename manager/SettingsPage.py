# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog


class SettingsPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """设置UI布局"""
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # 设置卡片
        self.setup_settings_card()

    def setup_settings_card(self):
        """设置系统设置卡片"""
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
        self.setup_score_settings(card_layout)

        # 系统参数设置
        self.setup_system_settings(card_layout)

        # 保存按钮
        self.setup_save_button(card_layout)

        self.layout.addWidget(settings_card)

    def setup_score_settings(self, layout):
        """设置评分标准"""
        score_title = QtWidgets.QLabel("⚖️ 评分标准设置")
        score_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(score_title)

        score_form = QtWidgets.QFormLayout()
        score_form.setHorizontalSpacing(20)

        self.strictness_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.strictness_slider.setRange(1, 10)
        self.strictness_slider.setValue(7)
        score_form.addRow("评分严格度:", self.strictness_slider)

        self.auto_save = QtWidgets.QCheckBox("自动保存分析结果")
        self.auto_save.setChecked(True)
        score_form.addRow(self.auto_save)

        layout.addLayout(score_form)

    def setup_system_settings(self, layout):
        """设置系统参数"""
        system_title = QtWidgets.QLabel("⚙️ 系统参数设置")
        system_title.setStyleSheet("font-size: 16px; font-weight: bold; padding-top: 15px;")
        layout.addWidget(system_title)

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

        layout.addLayout(system_form)

    def setup_save_button(self, layout):
        """设置保存按钮"""
        save_btn = QtWidgets.QPushButton("保存设置")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
                margin-top: 20px;
            }
        """)
        layout.addWidget(save_btn, alignment=QtCore.Qt.AlignRight)

    def select_storage_path(self):
        """选择存储路径"""
        path = QFileDialog.getExistingDirectory(self, "选择存储路径")
        if path:
            self.storage_path.setText(path)
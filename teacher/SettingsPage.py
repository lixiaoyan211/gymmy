from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog
import os


class SettingsPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """设置系统设置页面（增强版）"""
        # 主布局 - 使用QVBoxLayout确保内容可以扩展
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # 标题
        title = QtWidgets.QLabel("系统设置")
        title.setStyleSheet("""
            font-size: 24px; 
            font-weight: bold; 
            color: #2c3e50;
            padding-bottom: 10px;
            border-bottom: 2px solid #3498db;
        """)
        main_layout.addWidget(title)

        # 创建滚动区域
        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setWidgetResizable(True)  # 重要：允许内部widget调整大小
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)  # 无边框
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
            }
            QScrollBar:vertical {
                width: 10px;
                background: #f1f1f1;
            }
            QScrollBar::handle:vertical {
                background: #bdc3c7;
                min-height: 20px;
                border-radius: 5px;
            }
        """)

        # 创建内容widget - 这将包含所有设置内容
        content_widget = QtWidgets.QWidget()
        content_widget.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        scroll_area.setWidget(content_widget)

        # 将滚动区域添加到主布局
        main_layout.addWidget(scroll_area)

        # 内容widget的布局 - 使用QVBoxLayout
        content_layout = QtWidgets.QVBoxLayout(content_widget)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)

        # 表单布局 - 用于组织设置项
        form_layout = QtWidgets.QFormLayout()
        form_layout.setHorizontalSpacing(30)
        form_layout.setVerticalSpacing(20)
        form_layout.setLabelAlignment(QtCore.Qt.AlignRight)

        # ===== 个人信息部分 =====
        personal_info = QtWidgets.QLabel("<b>个人信息</b>")
        personal_info.setStyleSheet("font-size: 16px; color: #3498db;")
        form_layout.addRow(personal_info)

        # 姓名
        self.name_input = QtWidgets.QLineEdit()
        self.name_input.setPlaceholderText("请输入您的姓名")
        self.name_input.setStyleSheet("padding: 10px;")
        form_layout.addRow("姓名:", self.name_input)

        # 性别
        self.gender_combo = QtWidgets.QComboBox()
        self.gender_combo.addItems(["男", "女", "其他"])
        self.gender_combo.setStyleSheet("padding: 8px;")
        form_layout.addRow("性别:", self.gender_combo)

        # 联系电话
        self.phone_input = QtWidgets.QLineEdit()
        self.phone_input.setPlaceholderText("11位手机号码")
        self.phone_input.setValidator(QtGui.QRegExpValidator(QtCore.QRegExp("[0-9]{11}")))
        form_layout.addRow("联系电话:", self.phone_input)

        # 邮箱
        self.email_input = QtWidgets.QLineEdit()
        self.email_input.setPlaceholderText("example@domain.com")
        form_layout.addRow("电子邮箱:", self.email_input)

        # 头像设置
        avatar_layout = QtWidgets.QHBoxLayout()
        self.avatar_label = QtWidgets.QLabel()
        self.avatar_label.setFixedSize(80, 80)
        self.avatar_label.setStyleSheet("""
            border: 2px dashed #bdc3c7;
            border-radius: 40px;
            background-color: #ecf0f1;
        """)
        self.avatar_btn = QtWidgets.QPushButton("选择头像")
        self.avatar_btn.setStyleSheet("""
            QPushButton {
                padding: 8px;
                color: black;
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        self.avatar_btn.clicked.connect(self._select_avatar)
        avatar_layout.addWidget(self.avatar_label)
        avatar_layout.addWidget(self.avatar_btn)
        avatar_layout.addStretch()
        form_layout.addRow("头像设置:", avatar_layout)

        # ===== 系统设置部分 =====
        system_settings = QtWidgets.QLabel("<b>系统设置</b>")
        system_settings.setStyleSheet("font-size: 16px; color: #3498db;")
        form_layout.addRow(system_settings)

        # 界面主题
        self.theme_combo = QtWidgets.QComboBox()
        self.theme_combo.addItems(["默认主题", "深色主题", "蓝色主题", "绿色主题"])
        self.theme_combo.setCurrentIndex(0)
        form_layout.addRow("界面主题:", self.theme_combo)

        # 语言设置
        self.language_combo = QtWidgets.QComboBox()
        self.language_combo.addItems(["简体中文", "English", "日本語"])
        form_layout.addRow("界面语言:", self.language_combo)

        # 自动更新
        update_layout = QtWidgets.QHBoxLayout()
        self.auto_update = QtWidgets.QCheckBox("自动检查更新")
        self.auto_update.setChecked(True)
        self.update_frequency = QtWidgets.QComboBox()
        self.update_frequency.addItems(["每天", "每周", "每月"])
        self.update_frequency.setCurrentIndex(1)
        update_layout.addWidget(self.auto_update)
        update_layout.addWidget(self.update_frequency)
        update_layout.addStretch()
        form_layout.addRow("更新设置:", update_layout)

        # 通知设置
        self.notify_email = QtWidgets.QCheckBox("邮件通知")
        self.notify_sms = QtWidgets.QCheckBox("短信通知")
        self.notify_app = QtWidgets.QCheckBox("应用内通知")
        notify_layout = QtWidgets.QHBoxLayout()
        notify_layout.addWidget(self.notify_email)
        notify_layout.addWidget(self.notify_sms)
        notify_layout.addWidget(self.notify_app)
        notify_layout.addStretch()
        form_layout.addRow("通知方式:", notify_layout)

        # 将表单布局添加到内容布局
        content_layout.addLayout(form_layout)

        # ===== 按钮区域 =====
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(15)

        self.save_btn = QtWidgets.QPushButton("保存设置")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.save_btn.setIcon(QtGui.QIcon("icons/save.png"))

        self.reset_btn = QtWidgets.QPushButton("恢复默认")
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1c40f;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #f39c12;
            }
        """)
        self.reset_btn.setIcon(QtGui.QIcon("icons/reset.png"))

        self.cancel_btn = QtWidgets.QPushButton("取消")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        self.cancel_btn.setIcon(QtGui.QIcon("icons/cancel.png"))

        btn_layout.addStretch()
        btn_layout.addWidget(self.reset_btn)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.save_btn)

        # 将按钮布局添加到内容布局
        content_layout.addLayout(btn_layout)

        # 添加一个拉伸因子，使内容向上对齐
        content_layout.addStretch(1)

    def _select_avatar(self):
        """选择头像文件的内部方法"""
        file_dialog = QtWidgets.QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            None, "选择头像", "", "图片文件 (*.png *.jpg *.jpeg)"
        )
        if file_path:
            # 加载并显示头像
            pixmap = QtGui.QPixmap(file_path)
            self.avatar_label.setPixmap(
                pixmap.scaled(
                    80, 80,
                    QtCore.Qt.KeepAspectRatio,
                    QtCore.Qt.SmoothTransformation
                )
            )
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog
import os

class CollectPage(QtWidgets.QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.avatar_path = ""  # Store avatar path
        self.setup_ui()

    def setup_ui(self):
        """设置个人信息页面UI"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 个人信息卡片
        profile_frame = QtWidgets.QFrame()
        profile_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        profile_layout = QtWidgets.QVBoxLayout(profile_frame)
        profile_layout.setContentsMargins(20, 20, 20, 20)

        profile_title = QtWidgets.QLabel("👤 个人信息")
        profile_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        profile_layout.addWidget(profile_title)

        # 头像区域 (移动到标题下方)
        avatar_container = QtWidgets.QFrame()
        avatar_container_layout = QtWidgets.QVBoxLayout(avatar_container)
        avatar_container_layout.setContentsMargins(0, 10, 0, 20)  # 增加上下边距

        self.avatar_label = QtWidgets.QLabel()
        self.avatar_label.setFixedSize(120, 120)  # 放大头像尺寸
        self.avatar_label.setStyleSheet("""
            QLabel {
                border-radius: 60px;
                background-color: #3498db;
                color: white;
                font-size: 36px;
                qproperty-alignment: AlignCenter;
                border: 2px solid #3498db;
            }
        """)
        self.avatar_label.setText("学")

        # 将头像居中
        avatar_center_frame = QtWidgets.QFrame()
        avatar_center_layout = QtWidgets.QHBoxLayout(avatar_center_frame)
        avatar_center_layout.addWidget(self.avatar_label, 0, QtCore.Qt.AlignCenter)

        upload_avatar_btn = QtWidgets.QPushButton("上传头像")
        upload_avatar_btn.setStyleSheet("""
            QPushButton {
                padding: 5px;
                background-color: #3498db;
                color: white;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        upload_avatar_btn.clicked.connect(self.upload_avatar)
        upload_avatar_btn.setFixedWidth(120)  # 设置按钮宽度与头像一致

        avatar_container_layout.addWidget(avatar_center_frame)
        avatar_container_layout.addWidget(upload_avatar_btn, 0, QtCore.Qt.AlignCenter)
        profile_layout.addWidget(avatar_container)

        # 基本信息表单
        form_frame = QtWidgets.QFrame()
        form_layout = QtWidgets.QFormLayout(form_frame)
        form_layout.setHorizontalSpacing(20)
        form_layout.setVerticalSpacing(10)

        # 创建输入框
        self.name_edit = QtWidgets.QLineEdit()
        self.gender_combo = QtWidgets.QComboBox()
        self.gender_combo.addItems(["男", "女"])
        self.age_edit = QtWidgets.QLineEdit()
        self.height_edit = QtWidgets.QLineEdit()
        self.weight_edit = QtWidgets.QLineEdit()

        # 设置输入框固定宽度为 200 像素
        for edit in [self.name_edit, self.age_edit, self.height_edit, self.weight_edit]:
            edit.setFixedWidth(600)
        self.gender_combo.setFixedWidth(600)  # 设置 QComboBox 宽度

        # 添加表单行
        form_layout.addRow("昵称:", self.name_edit)
        form_layout.addRow("性别:", self.gender_combo)
        form_layout.addRow("年龄:", self.age_edit)
        form_layout.addRow("身高(cm):", self.height_edit)
        form_layout.addRow("体重(kg):", self.weight_edit)

        # 让表单整体居中
        form_frame.setLayout(form_layout)
        profile_layout.addWidget(form_frame, alignment=QtCore.Qt.AlignCenter)  # 居中

        # 保存按钮
        self.save_btn = QtWidgets.QPushButton("保存信息")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
                border-radius: 4px;
                color: white;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.save_btn.clicked.connect(self.save_information)
        profile_layout.addWidget(self.save_btn, alignment=QtCore.Qt.AlignRight)

        # 运动数据统计
        stats_title = QtWidgets.QLabel("🏆 运动数据统计")
        stats_title.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")
        profile_layout.addWidget(stats_title)

        stats_frame = QtWidgets.QFrame()
        stats_layout = QtWidgets.QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(15)

        # 创建统计卡片
        stats_cards = [
            ("总分析次数", "128", "#3498db"),
            ("平均得分", "86.5", "#2ecc71"),
            ("最佳动作", "深蹲", "#e67e22"),
            ("最佳成绩", "94", "#9b59b6")
        ]

        for title, value, color in stats_cards:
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
            card.setFixedHeight(80)

            card_layout = QtWidgets.QVBoxLayout(card)
            card_layout.setContentsMargins(15, 15, 15, 15)

            title_label = QtWidgets.QLabel(title)
            title_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
            card_layout.addWidget(title_label)

            value_label = QtWidgets.QLabel(value)
            value_label.setStyleSheet("font-size: 18px; font-weight: bold;")
            card_layout.addWidget(value_label)

            stats_layout.addWidget(card)

        profile_layout.addWidget(stats_frame)

        layout.addWidget(profile_frame)

    def upload_avatar(self):
        """上传头像"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            self, "选择头像", "", "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )

        if file_path:
            self.avatar_path = file_path
            self.set_avatar_image(self.avatar_label, file_path)

            # Update avatar in FirstPage if available
            if hasattr(self.main_window, 'first_page'):
                self.main_window.first_page.update_avatar(file_path)

    def set_avatar_image(self, label, image_path):
        """设置圆形头像，完全填充不留边"""
        # 加载原始图片
        original_pixmap = QtGui.QPixmap(image_path)

        # 创建一个与标签大小相同的方形pixmap
        size = min(label.width(), label.height())
        target_pixmap = QtGui.QPixmap(size, size)
        target_pixmap.fill(QtCore.Qt.transparent)

        # 缩放图片以完全覆盖目标区域
        scaled_pixmap = original_pixmap.scaled(
            size, size,
            QtCore.Qt.KeepAspectRatioByExpanding,
            QtCore.Qt.SmoothTransformation
        )

        # 创建圆形遮罩
        painter = QtGui.QPainter(target_pixmap)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)

        # 创建圆形路径
        path = QtGui.QPainterPath()
        path.addEllipse(0, 0, size, size)
        painter.setClipPath(path)

        # 计算居中绘制位置
        x = (scaled_pixmap.width() - size) / 2
        y = (scaled_pixmap.height() - size) / 2
        painter.drawPixmap(0, 0, scaled_pixmap, x, y, size, size)
        painter.end()

        label.setPixmap(target_pixmap)
        label.setText("")  # 移除"学"文字
        label.setStyleSheet("""
            QLabel {
                border-radius: %dpx;
                border: none;
            }
        """ % (size / 2))

    def save_information(self):
        """保存个人信息到文件"""
        # Change button appearance to show it's clicked
        self.save_btn.setText("✓ 保存成功")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                padding: 10px 15px;
                font-size: 14px;
                border-radius: 4px;
                color: white;
            }
        """)

        # Reset button after 2 seconds
        QtCore.QTimer.singleShot(2000, self.reset_save_button)

        info = {
            "昵称": self.name_edit.text(), "性别": self.gender_combo.currentText(),
            "年龄": self.age_edit.text(), "身高（cm）": self.height_edit.text(),
            "体重（kg）": self.weight_edit.text(),
            "头像路径": self.avatar_path
        }

        with open("information.txt", "w", encoding="utf-8") as f:
            for key, value in info.items():
                f.write(f"{key}: {value}\n")

        # Update FirstPage if available
        if hasattr(self.main_window, 'first_page'):
            self.main_window.first_page.update_info_display()

    def reset_save_button(self):
        """重置保存按钮状态"""
        self.save_btn.setText("保存信息")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                padding: 10px 15px;
                font-size: 14px;
                border-radius: 4px;
                color: white;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
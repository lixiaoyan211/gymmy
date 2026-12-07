# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QMessageBox
import os
import json
import subprocess

# 导入各页面模块
from DashboardPage import DashboardPage
from StudentManagementPage import StudentManagementPage
from ActionLibraryPage import ActionLibraryPage
from LessonPlanPage import LessonPlanPage
from ReportPage import ReportPage
from SettingsPage import SettingsPage


class TeacherDashboard(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("健身动作分析评分教学系统 - 教师端")
        self.resize(1800, 1100)
        self.setup_ui()

        # 设置企业风格样式表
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
            QTabWidget::pane {
                border: 1px solid #d9d9d9;
                background: white;
            }
            QTabBar::tab {
                background: #f5f7fa;
                padding: 8px;
                border: 1px solid #d9d9d9;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 2px solid #3498db;
            }
        """)

    def setup_ui(self):
        """设置主界面UI"""
        # 主窗口中心部件
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QtWidgets.QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 左侧导航栏
        self.setup_sidebar(main_layout)

        # 右侧内容区 - 使用垂直布局容器
        right_container = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # 添加顶部导航栏
        self.setup_top_navbar(right_layout)

        # 添加内容堆栈
        self.content_stack = QtWidgets.QStackedWidget()
        right_layout.addWidget(self.content_stack, stretch=1)

        main_layout.addWidget(right_container, stretch=1)

        # 初始化各功能页面
        self.setup_pages()

        # 默认显示仪表盘
        self.content_stack.setCurrentIndex(0)

    def setup_pages(self):
        """初始化各功能页面"""
        # 创建各页面实例
        self.dashboard_page = DashboardPage()
        self.student_management_page = StudentManagementPage()
        self.action_library_page = ActionLibraryPage()
        self.analysis_page = LessonPlanPage()
        self.report_page = ReportPage()
        self.settings_page = SettingsPage()

        # 添加到堆栈
        self.content_stack.addWidget(self.dashboard_page)
        self.content_stack.addWidget(self.student_management_page)
        self.content_stack.addWidget(self.action_library_page)
        self.content_stack.addWidget(self.analysis_page)
        self.content_stack.addWidget(self.report_page)
        self.content_stack.addWidget(self.settings_page)

    def setup_top_navbar(self, right_layout):
        """设置右侧内容区的顶部导航栏"""
        navbar = QtWidgets.QFrame()
        navbar.setFixedHeight(60)
        navbar.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom: 1px solid #d9d9d9;
            }
            QLabel {
                color: #333333;
                font-size: 18px;
                font-weight: bold;
            }
        """)

        nav_layout = QtWidgets.QHBoxLayout(navbar)
        nav_layout.setContentsMargins(20, 0, 20, 0)

        # 标题
        self.page_title = QtWidgets.QLabel("仪表盘")
        nav_layout.addWidget(self.page_title)

        # 用户信息
        user_frame = QtWidgets.QFrame()
        user_layout = QtWidgets.QHBoxLayout(user_frame)
        user_layout.setContentsMargins(0, 0, 0, 0)
        user_layout.setSpacing(10)

        user_avatar = QtWidgets.QPushButton()
        user_avatar.setFixedSize(36, 36)
        user_avatar.setStyleSheet("""
            QPushButton {
                border-radius: 18px;
                background-color: #3498db;
                color: white;
                font-size: 16px;
            }
        """)
        user_avatar.setText("教")
        user_layout.addWidget(user_avatar)

        user_name = QtWidgets.QLabel("教师用户")
        user_layout.addWidget(user_name)

        nav_layout.addWidget(user_frame, alignment=QtCore.Qt.AlignRight)
        right_layout.addWidget(navbar)

    def switch_page(self, index, title):
        """切换页面并更新标题"""
        self.content_stack.setCurrentIndex(index)
        self.page_title.setText(title)
        # 更新左侧导航按钮状态
        self.nav_btn_group.button(index).setChecked(True)

    def setup_sidebar(self, main_layout):
        """设置左侧导航栏"""
        sidebar = QtWidgets.QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: none;
            }
            QPushButton {
                text-align: left;
                padding: 12px 20px;
                font-size: 14px;
                color: white;
                border: none;
                border-radius: 0;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:checked {
                background-color: #3498db;
            }
        """)

        sidebar_layout = QtWidgets.QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(5)

        # 教师信息
        teacher_info = QtWidgets.QFrame()
        teacher_info.setStyleSheet("background-color: #34495e; border-radius: 4px;")
        teacher_layout = QtWidgets.QVBoxLayout(teacher_info)
        teacher_layout.setContentsMargins(10, 10, 10, 10)

        self.teacher_avatar = QtWidgets.QLabel()
        self.teacher_avatar.setFixedSize(60, 60)
        self.teacher_avatar.setStyleSheet("""
            QLabel {
                border-radius: 30px;
                background-color: white;
            }
        """)

        # 加载并设置圆形头像图片
        try:
            # 尝试加载图片
            pixmap = QtGui.QPixmap("图片/logo.jpg")
            if pixmap.isNull():
                raise FileNotFoundError("图片加载失败")

            # 修改这里：缩放图片到完全填充，不保持比例
            pixmap = pixmap.scaled(
                60, 60,
                QtCore.Qt.IgnoreAspectRatio,  # 忽略宽高比
                QtCore.Qt.SmoothTransformation
            )

            # 创建圆形遮罩
            rounded = QtGui.QPixmap(60, 60)
            rounded.fill(QtCore.Qt.transparent)

            painter = QtGui.QPainter(rounded)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            path = QtGui.QPainterPath()
            path.addEllipse(0, 0, 60, 60)
            painter.setClipPath(path)

            # 直接绘制缩放后的图片
            painter.drawPixmap(0, 0, pixmap)
            painter.end()

            self.teacher_avatar.setPixmap(rounded)

        except Exception as e:
            print(f"加载头像图片失败: {e}")
            # 创建默认头像
            default_pixmap = QtGui.QPixmap(60, 60)
            default_pixmap.fill(QtCore.Qt.transparent)
            painter = QtGui.QPainter(default_pixmap)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            painter.setBrush(QtGui.QBrush(QtGui.QColor("#3498db")))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawEllipse(0, 0, 60, 60)

            # 绘制用户图标
            font = painter.font()
            font.setPixelSize(24)
            painter.setFont(font)
            painter.setPen(QtGui.QPen(QtCore.Qt.white))
            painter.drawText(default_pixmap.rect(), QtCore.Qt.AlignCenter, "教")
            painter.end()

            self.teacher_avatar.setPixmap(default_pixmap)

        self.teacher_name = QtWidgets.QLabel("教师用户")
        self.teacher_name.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.teacher_role = QtWidgets.QLabel("专业版")
        self.teacher_role.setStyleSheet("color: #bdc3c7; font-size: 12px;")

        teacher_layout.addWidget(self.teacher_avatar, 0, QtCore.Qt.AlignHCenter)
        teacher_layout.addWidget(self.teacher_name, 0, QtCore.Qt.AlignHCenter)
        teacher_layout.addWidget(self.teacher_role, 0, QtCore.Qt.AlignHCenter)

        sidebar_layout.addWidget(teacher_info)
        sidebar_layout.addSpacing(20)

        # 导航按钮
        nav_buttons = [
            ("仪表盘", "icons/dashboard.png"),
            ("学生管理", "icons/students.png"),
            ("动作库", "icons/actions.png"),
            ("教案生成", "icons/analysis.png"),
            ("成绩报告", "icons/reports.png"),
            ("系统设置", "icons/settings.png")
        ]

        self.nav_btn_group = QtWidgets.QButtonGroup()

        for i, (text, icon) in enumerate(nav_buttons):
            btn = QtWidgets.QPushButton(text)
            btn.setCheckable(True)
            btn.setIcon(QtGui.QIcon(icon))
            btn.setIconSize(QtCore.QSize(20, 20))
            btn.clicked.connect(lambda _, idx=i, t=text: self.switch_page(idx, t))
            self.nav_btn_group.addButton(btn, i)
            sidebar_layout.addWidget(btn)

            if i == 0:
                btn.setChecked(True)

        sidebar_layout.addStretch()

        # 退出按钮
        logout_btn = QtWidgets.QPushButton("退出系统")
        logout_btn.clicked.connect(self.run_login_system)
        logout_btn.setIcon(QtGui.QIcon("icons/logout.png"))
        logout_btn.setIconSize(QtCore.QSize(20, 20))
        logout_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(logout_btn)

        main_layout.addWidget(sidebar)

    def run_login_system(self):
        """运行上一级文件夹中的login_system.py"""
        try:
            # 获取当前文件的目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # 获取上一级目录
            parent_dir = os.path.dirname(current_dir)
            # 构建login_system.py的完整路径
            login_system_path = os.path.join(parent_dir, "login_system.py")

            # 检查文件是否存在
            if not os.path.exists(login_system_path):
                QMessageBox.warning(self, "警告", "未找到登录系统文件！")
                return

            # 使用当前Python解释器运行login_system.py
            subprocess.Popen([sys.executable, login_system_path])

            # 关闭当前应用程序
            self.close()

        except Exception as e:
            QMessageBox.critical(self, "错误", f"运行登录系统失败: {str(e)}")


if __name__ == "__main__":
    import sys

    app = QtWidgets.QApplication(sys.argv)

    # 设置应用程序样式和调色板
    app.setStyle("Fusion")
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(240, 240, 240))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(50, 50, 50))
    app.setPalette(palette)

    window = TeacherDashboard()
    window.show()
    sys.exit(app.exec_())
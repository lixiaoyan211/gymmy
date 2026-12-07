# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets
from DashboardPage import DashboardPage
from UsersPage import UsersPage
from ActionsPage import ActionsPage
from RecordsPage import RecordsPage
from SettingsPage import SettingsPage
import os
import subprocess
from PyQt5.QtWidgets import QMessageBox


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("健身动作分析管理系统 - 管理后台")
        self.resize(1800, 1100)

        # 创建主窗口中心部件
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        self.main_layout = QtWidgets.QHBoxLayout(central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 初始化UI
        self.init_ui()

    def init_ui(self):
        # 创建左侧菜单
        self.create_left_menu()

        # 创建右侧内容区
        self.create_right_content()

    def create_left_menu(self):
        """创建左侧导航菜单"""
        self.left_menu = QtWidgets.QFrame()
        self.left_menu.setFixedWidth(250)
        self.left_menu.setStyleSheet("""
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
        self.main_layout.addWidget(self.left_menu)

        # 菜单布局
        menu_layout = QtWidgets.QVBoxLayout(self.left_menu)
        menu_layout.setContentsMargins(0, 20, 0, 20)
        menu_layout.setSpacing(5)

        # 用户信息区域
        self.create_user_info(menu_layout)

        # 菜单按钮
        self.create_menu_buttons(menu_layout)

        # 退出按钮
        self.create_logout_button(menu_layout)

    def create_user_info(self, layout):
        """创建用户信息区域"""
        user_info = QtWidgets.QFrame()
        user_info.setStyleSheet("background-color: #34495e; border-radius: 4px;")
        user_layout = QtWidgets.QVBoxLayout(user_info)
        user_layout.setContentsMargins(10, 10, 10, 10)

        # 用户头像
        self.user_avatar = QtWidgets.QLabel()
        self.user_avatar.setFixedSize(60, 60)
        self.user_avatar.setStyleSheet("""
            QLabel {
                border-radius: 30px;
                background-color: white;
            }
        """)
        self.create_default_avatar()

        # 用户信息
        self.user_name = QtWidgets.QLabel("管理员")
        self.user_name.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.user_role = QtWidgets.QLabel("专业版")
        self.user_role.setStyleSheet("color: #bdc3c7; font-size: 12px;")

        user_layout.addWidget(self.user_avatar, 0, QtCore.Qt.AlignHCenter)
        user_layout.addWidget(self.user_name, 0, QtCore.Qt.AlignHCenter)
        user_layout.addWidget(self.user_role, 0, QtCore.Qt.AlignHCenter)

        layout.addWidget(user_info)
        layout.addSpacing(20)

    def create_default_avatar(self):
        """创建默认头像"""
        default_pixmap = QtGui.QPixmap(60, 60)
        default_pixmap.fill(QtCore.Qt.transparent)
        painter = QtGui.QPainter(default_pixmap)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setBrush(QtGui.QBrush(QtGui.QColor("#3498db")))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(0, 0, 60, 60)

        font = painter.font()
        font.setPixelSize(24)
        painter.setFont(font)
        painter.setPen(QtGui.QPen(QtCore.Qt.white))
        painter.drawText(default_pixmap.rect(), QtCore.Qt.AlignCenter, "管")
        painter.end()

        self.user_avatar.setPixmap(default_pixmap)

    def create_menu_buttons(self, layout):
        """创建菜单按钮"""
        self.menu_buttons = QtWidgets.QButtonGroup(self)

        # 按钮列表
        buttons_info = [
            ("数据总览", "dashboard"),
            ("用户管理", "users"),
            ("动作库管理", "actions"),
            ("分析记录", "records"),
            ("系统设置", "settings")
        ]

        # 创建按钮
        for i, (text, _) in enumerate(buttons_info):
            btn = QtWidgets.QPushButton(text)
            btn.setCheckable(True)
            if i == 0:
                btn.setChecked(True)
            btn.clicked.connect(lambda _, idx=i: self.switch_page(idx))
            layout.addWidget(btn)
            self.menu_buttons.addButton(btn, i)

    def create_logout_button(self, layout):
        """创建退出按钮"""
        layout.addStretch()
        logout_btn = QtWidgets.QPushButton("退出系统")
        logout_btn.clicked.connect(self.run_login_system)
        logout_btn.clicked.connect(self.close)
        layout.addWidget(logout_btn)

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

    def create_right_content(self):
        """创建右侧内容区"""
        self.right_content = QtWidgets.QFrame()
        self.right_content.setStyleSheet("""
            QFrame {
                background-color: #f5f7fa;
                border: none;
            }
        """)
        self.main_layout.addWidget(self.right_content)

        # 内容区域布局
        self.content_layout = QtWidgets.QVBoxLayout(self.right_content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)

        # 创建顶部标题栏
        self.setup_top_bar()

        # 创建页面堆栈
        self.create_page_stack()

    def setup_top_bar(self):
        """设置顶部标题栏"""
        self.top_bar = QtWidgets.QFrame()
        self.top_bar.setFixedHeight(60)
        self.top_bar.setStyleSheet("""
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
        self.content_layout.addWidget(self.top_bar)

        # 标题栏布局
        top_layout = QtWidgets.QHBoxLayout(self.top_bar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        # 标题
        self.title_label = QtWidgets.QLabel("首页")
        top_layout.addWidget(self.title_label)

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
        user_avatar.setText("学")
        user_layout.addWidget(user_avatar)

        user_name = QtWidgets.QLabel("学生用户")
        user_layout.addWidget(user_name)

        top_layout.addWidget(user_frame, alignment=QtCore.Qt.AlignRight)

    def create_page_stack(self):
        """创建页面堆栈"""
        self.page_stack = QtWidgets.QStackedWidget()
        self.content_layout.addWidget(self.page_stack)

        # 创建各页面
        self.dashboard_page = DashboardPage()
        self.users_page = UsersPage()
        self.actions_page = ActionsPage()
        self.records_page = RecordsPage()
        self.settings_page = SettingsPage()

        # 添加到堆栈
        self.page_stack.addWidget(self.dashboard_page)
        self.page_stack.addWidget(self.users_page)
        self.page_stack.addWidget(self.actions_page)
        self.page_stack.addWidget(self.records_page)
        self.page_stack.addWidget(self.settings_page)

    def switch_page(self, index):
        """切换页面"""
        self.page_stack.setCurrentIndex(index)
        titles = ["数据总览", "用户管理", "动作库管理", "分析记录", "系统设置"]
        self.page_title.setText(titles[index])


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
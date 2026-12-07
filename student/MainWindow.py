from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QMessageBox
import Video
import History
import Homework
import Collect
import First
import os
import subprocess
import sys


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("健身动作分析系统 - 学生端")
        self.resize(1800, 1100)

        # 设置应用程序样式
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
                alternate-background-color: #f5f7fa;
                gridline-color: #e0e0e0;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 5px;
                border: none;
            }
            QTabWidget::pane {
                border: none;
            }
            QTabBar::tab {
                background: #e0e0e0;
                color: #333;
                padding: 8px 15px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #3498db;
                color: white;
            }
        """)

        self.setup_ui()

    def setup_ui(self):
        """设置主界面UI"""
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)

        # 主水平布局
        self.main_layout = QtWidgets.QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 添加左侧菜单
        self.setup_left_menu()

        # 添加右侧主内容区
        self.setup_right_content()

    def setup_left_menu(self):
        """设置左侧功能菜单"""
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

        # 添加用户信息区域
        user_info = QtWidgets.QFrame()
        user_info.setStyleSheet("background-color: #34495e; border-radius: 4px;")
        user_layout = QtWidgets.QVBoxLayout(user_info)
        user_layout.setContentsMargins(10, 10, 10, 10)

        self.user_avatar = QtWidgets.QLabel()
        self.user_avatar.setFixedSize(60, 60)
        self.user_avatar.setStyleSheet("""
            QLabel {
                border-radius: 30px;
                background-color: white;
            }
        """)

        # 加载并设置圆形头像图片
        try:
            pixmap = QtGui.QPixmap("photo/logo.jpg")
            if pixmap.isNull():
                raise FileNotFoundError("图片加载失败")

            pixmap = pixmap.scaled(
                60, 60,
                QtCore.Qt.IgnoreAspectRatio,
                QtCore.Qt.SmoothTransformation
            )

            rounded = QtGui.QPixmap(60, 60)
            rounded.fill(QtCore.Qt.transparent)

            painter = QtGui.QPainter(rounded)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            path = QtGui.QPainterPath()
            path.addEllipse(0, 0, 60, 60)
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, pixmap)
            painter.end()

            self.user_avatar.setPixmap(rounded)

        except Exception as e:
            print(f"加载头像图片失败: {e}")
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
            painter.drawText(default_pixmap.rect(), QtCore.Qt.AlignCenter, "学")
            painter.end()

            self.user_avatar.setPixmap(default_pixmap)

        self.user_name = QtWidgets.QLabel("学生用户")
        self.user_name.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.user_role = QtWidgets.QLabel("专业版")
        self.user_role.setStyleSheet("color: #bdc3c7; font-size: 12px;")

        user_layout.addWidget(self.user_avatar, 0, QtCore.Qt.AlignHCenter)
        user_layout.addWidget(self.user_name, 0, QtCore.Qt.AlignHCenter)
        user_layout.addWidget(self.user_role, 0, QtCore.Qt.AlignHCenter)

        menu_layout.addWidget(user_info)
        menu_layout.addSpacing(20)

        # 添加菜单按钮组
        self.menu_buttons = QtWidgets.QButtonGroup(self)

        # 创建按钮列表 (文本, 图标路径)
        buttons_info = [
            ("首页", ""),  # 新增首页按钮
            ("动作分析", ""),
            ("历史记录", ""),
            ("作业任务", ""),
            ("个人信息", "")
        ]

        # 首页按钮
        self.home_btn = QtWidgets.QPushButton(buttons_info[0][0])
        self.home_btn.setCheckable(True)
        self.home_btn.setChecked(True)  # 设置为默认选中
        self.home_btn.clicked.connect(lambda: self.switch_content(0))
        menu_layout.addWidget(self.home_btn)
        self.menu_buttons.addButton(self.home_btn)

        # 动作分析按钮
        self.analysis_btn = QtWidgets.QPushButton(buttons_info[1][0])
        self.analysis_btn.setCheckable(True)
        self.analysis_btn.clicked.connect(lambda: self.switch_content(1))
        menu_layout.addWidget(self.analysis_btn)
        self.menu_buttons.addButton(self.analysis_btn)

        # 历史记录按钮
        self.history_btn = QtWidgets.QPushButton(buttons_info[2][0])
        self.history_btn.setCheckable(True)
        self.history_btn.clicked.connect(lambda: self.switch_content(2))
        menu_layout.addWidget(self.history_btn)
        self.menu_buttons.addButton(self.history_btn)

        # 作业任务按钮
        self.homework_btn = QtWidgets.QPushButton(buttons_info[3][0])
        self.homework_btn.setCheckable(True)
        self.homework_btn.clicked.connect(lambda: self.switch_content(3))
        menu_layout.addWidget(self.homework_btn)
        self.menu_buttons.addButton(self.homework_btn)

        # 个人信息按钮
        self.profile_btn = QtWidgets.QPushButton(buttons_info[4][0])
        self.profile_btn.setCheckable(True)
        self.profile_btn.clicked.connect(lambda: self.switch_content(4))
        menu_layout.addWidget(self.profile_btn)
        self.menu_buttons.addButton(self.profile_btn)

        # 添加底部退出按钮
        menu_layout.addStretch()
        logout_btn = QtWidgets.QPushButton("退出系统")
        logout_btn.clicked.connect(self.run_login_system)
        logout_btn.clicked.connect(self.close)
        menu_layout.addWidget(logout_btn)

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

    def setup_right_content(self):
        """设置右侧内容区域"""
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

        # 添加顶部标题栏
        self.setup_top_bar()

        # 添加主内容区
        self.setup_main_content()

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

    def setup_main_content(self):
        """设置主内容区"""
        self.content_stack = QtWidgets.QStackedWidget()
        self.content_layout.addWidget(self.content_stack)

        # 添加各个功能页面
        self.first_page = First.FirstPage(self)  # 新增首页
        self.video_page = Video.VideoPage(self)
        self.history_page = History.HistoryPage(self)
        self.homework_page = Homework.HomeworkPage(self)
        self.collect_page = Collect.CollectPage(self)

        # 注意添加顺序与菜单按钮顺序一致
        self.content_stack.addWidget(self.first_page)
        self.content_stack.addWidget(self.video_page)
        self.content_stack.addWidget(self.history_page)
        self.content_stack.addWidget(self.homework_page)
        self.content_stack.addWidget(self.collect_page)

    def switch_content(self, index):
        """切换内容页面"""
        self.content_stack.setCurrentIndex(index)
        titles = ["首页", "动作分析", "历史记录", "作业任务", "个人信息"]
        self.title_label.setText(titles[index])


if __name__ == "__main__":
    import sys
    from PyQt5 import QtChart as QtCharts

    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
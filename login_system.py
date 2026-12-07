# login_system.py
import sys
import os
import json
import hashlib
import ctypes
from PyQt5 import QtCore, QtGui, QtWidgets
import subprocess

USER_DATA_FILE = "user_data.json"


class LoginWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.user_data = self.load_user_data()
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("健身动作智能评估系统 - 登录/注册")
        self.resize(350, 300)

        # 中心部件
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)

        # 主布局
        self.main_layout = QtWidgets.QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(20)

        # 选项卡
        self.tab_widget = QtWidgets.QTabWidget()
        self.login_tab = QtWidgets.QWidget()
        self.register_tab = QtWidgets.QWidget()

        self.tab_widget.addTab(self.login_tab, "登录")
        self.tab_widget.addTab(self.register_tab, "注册")
        self.main_layout.addWidget(self.tab_widget)

        # 设置登录界面
        self.setup_login_tab()
        # 设置注册界面
        self.setup_register_tab()

        # 状态标签
        self.status_label = QtWidgets.QLabel()
        self.status_label.setStyleSheet("color: red;")
        self.main_layout.addWidget(self.status_label)

    def setup_login_tab(self):
        """设置登录选项卡"""
        layout = QtWidgets.QVBoxLayout(self.login_tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 用户名
        self.login_username_label = QtWidgets.QLabel("用户名:")
        self.login_username_input = QtWidgets.QLineEdit()
        layout.addWidget(self.login_username_label)
        layout.addWidget(self.login_username_input)

        # 密码
        self.login_password_label = QtWidgets.QLabel("密码:")
        self.login_password_input = QtWidgets.QLineEdit()
        self.login_password_input.setEchoMode(QtWidgets.QLineEdit.Password)
        layout.addWidget(self.login_password_label)
        layout.addWidget(self.login_password_input)

        # 登录按钮
        self.login_btn = QtWidgets.QPushButton("登录")
        self.login_btn.clicked.connect(self.handle_login)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                font-size: 16px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        layout.addWidget(self.login_btn)
        layout.addStretch()

    def setup_register_tab(self):
        """设置注册选项卡"""
        layout = QtWidgets.QVBoxLayout(self.register_tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 用户名
        self.reg_username_label = QtWidgets.QLabel("用户名:")
        self.reg_username_input = QtWidgets.QLineEdit()
        layout.addWidget(self.reg_username_label)
        layout.addWidget(self.reg_username_input)

        # 密码
        self.reg_password_label = QtWidgets.QLabel("密码:")
        self.reg_password_input = QtWidgets.QLineEdit()
        self.reg_password_input.setEchoMode(QtWidgets.QLineEdit.Password)
        layout.addWidget(self.reg_password_label)
        layout.addWidget(self.reg_password_input)

        # 确认密码
        self.reg_confirm_label = QtWidgets.QLabel("确认密码:")
        self.reg_confirm_input = QtWidgets.QLineEdit()
        self.reg_confirm_input.setEchoMode(QtWidgets.QLineEdit.Password)
        layout.addWidget(self.reg_confirm_label)
        layout.addWidget(self.reg_confirm_input)

        # 身份选择
        self.role_group = QtWidgets.QGroupBox("选择身份")
        self.role_layout = QtWidgets.QHBoxLayout(self.role_group)

        self.role_student = QtWidgets.QRadioButton("学生")
        self.role_teacher = QtWidgets.QRadioButton("教师")
        self.role_admin = QtWidgets.QRadioButton("管理员")

        self.role_student.setChecked(True)

        self.role_layout.addWidget(self.role_student)
        self.role_layout.addWidget(self.role_teacher)
        self.role_layout.addWidget(self.role_admin)

        layout.addWidget(self.role_group)

        # 注册按钮
        self.register_btn = QtWidgets.QPushButton("注册")
        self.register_btn.clicked.connect(self.handle_register)
        self.register_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                padding: 10px;
                font-size: 16px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        layout.addWidget(self.register_btn)
        layout.addStretch()

    def load_user_data(self):
        """加载用户数据"""
        if not os.path.exists(USER_DATA_FILE):
            return {}

        try:
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}

    def save_user_data(self):
        """保存用户数据"""
        with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.user_data, f, ensure_ascii=False, indent=4)

    def hash_password(self, password):
        """密码哈希处理"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def handle_register(self):
        """处理注册逻辑"""
        username = self.reg_username_input.text().strip()
        password = self.reg_password_input.text().strip()
        confirm = self.reg_confirm_input.text().strip()

        # 验证输入
        if not username or not password or not confirm:
            self.status_label.setText("请填写所有字段!")
            return

        if password != confirm:
            self.status_label.setText("两次输入的密码不一致!")
            return

        if username in self.user_data:
            self.status_label.setText("用户名已存在!")
            return

        # 获取选择的身份
        role = ""
        if self.role_student.isChecked():
            role = "student"
        elif self.role_teacher.isChecked():
            role = "teacher"
        elif self.role_admin.isChecked():
            role = "admin"

        # 存储用户信息
        self.user_data[username] = {
            "password": self.hash_password(password),
            "role": role
        }

        self.save_user_data()
        self.status_label.setText("注册成功! 请切换到登录选项卡登录")

        # 清空输入
        self.reg_username_input.clear()
        self.reg_password_input.clear()
        self.reg_confirm_input.clear()

    def handle_login(self):
        """处理登录逻辑"""
        username = self.login_username_input.text().strip()
        password = self.login_password_input.text().strip()

        if not username or not password:
            self.status_label.setText("请输入用户名和密码!")
            return

        if username not in self.user_data:
            self.status_label.setText("用户名不存在!")
            return

        stored_password = self.user_data[username]["password"]
        if self.hash_password(password) != stored_password:
            self.status_label.setText("密码错误!")
            return

        # 登录成功，启动对应界面
        role = self.user_data[username]["role"]
        self.launch_interface(role, username)

    def launch_interface(self, role, username):
        """启动对应身份的界面"""
        self.close()

        try:
            if role == "student":
                self.run_student_interface(username)
            elif role == "teacher":
                self.run_teacher_interface(username)
            elif role == "admin":
                self.run_admin_interface(username)
        except Exception as e:
            QtWidgets.QMessageBox.critical(
                None,
                "错误",
                f"无法启动{role}界面: {str(e)}"
            )
            sys.exit(1)

    def run_student_interface(self, username):
        """运行学生界面 - 安全版本"""
        try:
            # 获取绝对路径
            script_dir = os.path.dirname(os.path.abspath(__file__))
            student_dir = os.path.join(script_dir, "学生侧")
            main_window_path = os.path.join(student_dir, "MainWindow.py")

            # 验证文件存在
            if not os.path.exists(main_window_path):
                raise FileNotFoundError(
                    f"学生界面程序不存在于: {main_window_path}\n"
                    f"请检查目录结构是否正确"
                )

            # 打印调试信息（可选）
            print(f"[DEBUG] 启动学生界面: {main_window_path}")

            # 使用子进程启动（保持原逻辑）
            subprocess.Popen(
                [sys.executable, main_window_path],
                cwd=student_dir  # 工作目录设为学生侧文件夹
            )
            sys.exit(0)

        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "错误", f"无法启动学生界面: {str(e)}")
            sys.exit(1)

    def run_teacher_interface(self, username):
        """运行教师界面 - 安全版本"""
        try:
            # 获取绝对路径
            script_dir = os.path.dirname(os.path.abspath(__file__))
            teacher_dir = os.path.join(script_dir, "教师侧")
            teacher_path = os.path.join(teacher_dir, "MainWindow.py")

            # 验证文件存在
            if not os.path.exists(teacher_path):
                raise FileNotFoundError(
                    f"教师界面程序不存在于: {teacher_path}\n"
                    f"请检查目录结构是否正确"
                )

            # 打印调试信息（可选）
            print(f"[DEBUG] 启动教师界面: {teacher_path}")

            # 使用子进程启动（保持原逻辑）
            subprocess.Popen(
                [sys.executable, teacher_path],
                cwd=teacher_dir  # 工作目录设为教师侧文件夹
            )
            sys.exit(0)

        except Exception as e:
            error_msg = (
                f"无法启动教师界面\n"
                f"错误类型: {type(e).__name__}\n"
                f"详细信息: {str(e)}\n"
                f"当前工作目录: {os.getcwd()}"
            )
            QtWidgets.QMessageBox.critical(
                None,
                "致命错误",
                error_msg
            )
            sys.exit(1)

    def run_admin_interface(self, username):
        """运行管理员界面 - 安全版本"""
        try:
            # 获取绝对路径
            script_dir = os.path.dirname(os.path.abspath(__file__))
            admin_dir = os.path.join(script_dir, "管理侧")
            admin_path = os.path.join(admin_dir, "Management.py")

            # 验证文件存在
            if not os.path.exists(admin_path):
                raise FileNotFoundError(
                    f"管理员界面程序不存在于: {admin_path}\n"
                    f"请检查目录结构是否正确"
                )

            # 打印调试信息（可选）
            print(f"[DEBUG] 启动管理员界面: {admin_path}")

            # 使用子进程启动
            subprocess.Popen(
                [sys.executable, admin_path],
                cwd=admin_dir  # 工作目录设为管理侧文件夹
            )
            sys.exit(0)

        except Exception as e:
            error_msg = (
                f"无法启动管理员界面\n"
                f"错误类型: {type(e).__name__}\n"
                f"详细信息: {str(e)}\n"
                f"当前工作目录: {os.getcwd()}\n"
                f"预期路径: {admin_path}"
            )
            QtWidgets.QMessageBox.critical(
                None,
                "致命错误",
                error_msg
            )
            sys.exit(1)


if __name__ == "__main__":
    # Windows高DPI支持
    if hasattr(QtCore.Qt, 'AA_EnableHighDpiScaling'):
        QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    if hasattr(QtCore.Qt, 'AA_UseHighDpiPixmaps'):
        QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)

    # 防止Windows平台崩溃
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("fitness.login")

    app = QtWidgets.QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
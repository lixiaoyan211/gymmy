from PyQt5 import QtWidgets, QtGui, QtCore
from PyQt5.QtWidgets import QMessageBox


class StudentManagementPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """设置学生管理页面"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题和操作按钮
        header_layout = QtWidgets.QHBoxLayout()

        title = QtWidgets.QLabel("学生管理")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(10)

        add_btn = QtWidgets.QPushButton("添加学生")
        add_btn.setStyleSheet("background-color: #2ecc71;")
        add_btn.setIcon(QtGui.QIcon("icons/add.png"))
        add_btn.clicked.connect(self.add_student)

        import_btn = QtWidgets.QPushButton("批量导入")
        import_btn.setStyleSheet("background-color: #3498db;")
        import_btn.setIcon(QtGui.QIcon("icons/import.png"))

        export_btn = QtWidgets.QPushButton("导出数据")
        export_btn.setStyleSheet("background-color: #f39c12;")
        export_btn.setIcon(QtGui.QIcon("icons/export.png"))

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(import_btn)
        btn_layout.addWidget(export_btn)
        header_layout.addLayout(btn_layout)

        layout.addLayout(header_layout)

        # 搜索栏
        search_layout = QtWidgets.QHBoxLayout()
        search_layout.setSpacing(10)

        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("输入学生姓名/学号搜索...")
        self.search_input.setStyleSheet("padding: 8px; border-radius: 4px; border: 1px solid #d9d9d9;")

        search_btn = QtWidgets.QPushButton("搜索")
        search_btn.setStyleSheet("background-color: #3498db;")
        search_btn.setIcon(QtGui.QIcon("icons/search.png"))
        search_btn.clicked.connect(self.search_students)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)
        layout.addLayout(search_layout)

        # 学生表格
        self.student_table = QtWidgets.QTableWidget()
        self.student_table.setColumnCount(6)
        self.student_table.setHorizontalHeaderLabels(["学号", "姓名", "性别", "班级", "联系方式", "操作"])
        self.student_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.student_table.verticalHeader().setVisible(False)
        self.student_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)

        layout.addWidget(self.student_table, stretch=1)

        # 加载示例数据
        self.load_student_table()

    def load_student_table(self):
        """加载学生表格数据"""
        students = [
            ["2023001", "张三", "男", "健身1班", "13800138001"],
            ["2023002", "李四", "女", "健身2班", "13800138002"],
            ["2023003", "王五", "男", "私教班", "13800138003"],
            ["2023004", "赵六", "男", "健身1班", "13800138004"],
            ["2023005", "钱七", "女", "健身2班", "13800138005"]
        ]

        self.student_table.setRowCount(len(students))
        for row, student in enumerate(students):
            for col, data in enumerate(student):
                item = QtWidgets.QTableWidgetItem(data)
                self.student_table.setItem(row, col, item)

            # 添加操作按钮
            btn_widget = QtWidgets.QWidget()
            btn_layout = QtWidgets.QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(0, 0, 0, 0)

            edit_btn = QtWidgets.QPushButton()
            edit_btn.setIcon(QtGui.QIcon("icons/edit.png"))
            edit_btn.setIconSize(QtCore.QSize(16, 16))
            edit_btn.setStyleSheet("border: none;")
            edit_btn.clicked.connect(lambda _, r=row: self.edit_student(r))

            delete_btn = QtWidgets.QPushButton()
            delete_btn.setIcon(QtGui.QIcon("icons/delete.png"))
            delete_btn.setIconSize(QtCore.QSize(16, 16))
            delete_btn.setStyleSheet("border: none;")
            delete_btn.clicked.connect(lambda _, r=row: self.delete_student(r))

            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(delete_btn)
            self.student_table.setCellWidget(row, 5, btn_widget)

    def add_student(self):
        """添加学生"""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("添加学生")
        dialog.resize(400, 300)

        layout = QtWidgets.QVBoxLayout(dialog)

        form = QtWidgets.QFormLayout()

        id_input = QtWidgets.QLineEdit()
        name_input = QtWidgets.QLineEdit()
        gender_combo = QtWidgets.QComboBox()
        gender_combo.addItems(["男", "女"])
        class_input = QtWidgets.QLineEdit()
        phone_input = QtWidgets.QLineEdit()

        form.addRow("学号:", id_input)
        form.addRow("姓名:", name_input)
        form.addRow("性别:", gender_combo)
        form.addRow("班级:", class_input)
        form.addRow("电话:", phone_input)

        layout.addLayout(form)

        btn_layout = QtWidgets.QHBoxLayout()
        confirm_btn = QtWidgets.QPushButton("确认")
        confirm_btn.setStyleSheet("background-color: #2ecc71; color: white;")
        cancel_btn = QtWidgets.QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #95a5a6; color: white;")

        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            # 实际应用中这里应该将数据保存到数据库
            QMessageBox.information(self, "成功", "学生信息已添加")

    def edit_student(self, row):
        """编辑学生信息"""
        # 获取当前行的数据
        items = [self.student_table.item(row, col).text() for col in range(5)]

        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("编辑学生信息")
        dialog.resize(400, 300)

        layout = QtWidgets.QVBoxLayout(dialog)

        form = QtWidgets.QFormLayout()

        id_input = QtWidgets.QLineEdit(items[0])
        name_input = QtWidgets.QLineEdit(items[1])
        gender_combo = QtWidgets.QComboBox()
        gender_combo.addItems(["男", "女"])
        gender_combo.setCurrentText(items[2])
        class_input = QtWidgets.QLineEdit(items[3])
        phone_input = QtWidgets.QLineEdit(items[4])

        form.addRow("学号:", id_input)
        form.addRow("姓名:", name_input)
        form.addRow("性别:", gender_combo)
        form.addRow("班级:", class_input)
        form.addRow("电话:", phone_input)

        layout.addLayout(form)

        btn_layout = QtWidgets.QHBoxLayout()
        confirm_btn = QtWidgets.QPushButton("保存")
        confirm_btn.setStyleSheet("background-color: #3498db; color: white;")
        cancel_btn = QtWidgets.QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #95a5a6; color: white;")

        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            # 更新表格数据
            self.student_table.item(row, 0).setText(id_input.text())
            self.student_table.item(row, 1).setText(name_input.text())
            self.student_table.item(row, 2).setText(gender_combo.currentText())
            self.student_table.item(row, 3).setText(class_input.text())
            self.student_table.item(row, 4).setText(phone_input.text())

            QMessageBox.information(self, "成功", "学生信息已更新")

    def delete_student(self, row):
        """删除学生"""
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除学生 {self.student_table.item(row, 1).text()} 吗?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.student_table.removeRow(row)
            QMessageBox.information(self, "成功", "学生信息已删除")

    def search_students(self):
        """搜索学生"""
        keyword = self.search_input.text().strip().lower()

        if not keyword:
            # 显示所有行
            for row in range(self.student_table.rowCount()):
                self.student_table.setRowHidden(row, False)
            return

        # 搜索学号或姓名
        for row in range(self.student_table.rowCount()):
            id_text = self.student_table.item(row, 0).text().lower()
            name_text = self.student_table.item(row, 1).text().lower()

            if keyword in id_text or keyword in name_text:
                self.student_table.setRowHidden(row, False)
            else:
                self.student_table.setRowHidden(row, True)
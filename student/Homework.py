from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QDateTime
from zhipuai import ZhipuAI


class HomeworkPage(QtWidgets.QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.client = ZhipuAI(api_key="5f40bac83f0748bc8fd424e6382a995a.TJazSuwnptQxWsyv")
        self.current_question = None
        self.current_answer = None
        self.setup_ui()
        self.load_sample_data()
        self.generate_new_question()
        self.setStyleSheet("QPushButton { color: black; }")

    def setup_ui(self):
        """设置作业任务页面UI"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 作业列表
        hw_frame = QtWidgets.QFrame()
        hw_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        hw_layout = QtWidgets.QVBoxLayout(hw_frame)
        hw_layout.setContentsMargins(15, 15, 15, 15)

        hw_title = QtWidgets.QLabel("📝 我的作业")
        hw_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        hw_layout.addWidget(hw_title)

        # 作业表格
        self.hw_table = QtWidgets.QTableWidget()
        self.hw_table.setColumnCount(5)
        self.hw_table.setHorizontalHeaderLabels(["作业名称", "动作", "要求", "截止时间", "状态"])
        self.hw_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.hw_table.verticalHeader().setVisible(False)
        self.hw_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        hw_layout.addWidget(self.hw_table)

        # 刷新按钮
        refresh_btn = QtWidgets.QPushButton("刷新作业列表")
        refresh_btn.setStyleSheet("padding: 8px 15px;")
        hw_layout.addWidget(refresh_btn, alignment=QtCore.Qt.AlignRight)

        layout.addWidget(hw_frame)

        # 测试区域
        test_frame = QtWidgets.QFrame()
        test_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        test_layout = QtWidgets.QVBoxLayout(test_frame)
        test_layout.setContentsMargins(15, 15, 15, 15)

        test_title = QtWidgets.QLabel("🧠 健身知识小测试")
        test_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        test_layout.addWidget(test_title)

        # 问题显示区域
        self.question_label = QtWidgets.QLabel()
        self.question_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                padding: 10px;
                border: 1px solid #d9d9d9;
                border-radius: 4px;
                min-height: 60px;
            }
        """)
        self.question_label.setWordWrap(True)
        test_layout.addWidget(self.question_label)

        # 选项按钮组
        self.option_buttons = []
        self.button_group = QtWidgets.QButtonGroup()
        for i in range(4):
            btn = QtWidgets.QPushButton()
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    padding: 10px;
                    border: 1px solid #d9d9d9;
                    border-radius: 4px;
                    margin-top: 5px;
                    color: black !important;
                }
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
            """)
            btn.clicked.connect(lambda _, idx=i: self.check_answer(idx))
            self.button_group.addButton(btn, i)
            self.option_buttons.append(btn)
            test_layout.addWidget(btn)

        # 答案解析区域
        self.explanation_text = QtWidgets.QTextEdit()
        self.explanation_text.setReadOnly(True)
        self.explanation_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #d9d9d9;
                border-radius: 4px;
                padding: 10px;
                min-height: 80px;
                margin-top: 10px;
            }
        """)
        self.explanation_text.setPlaceholderText("选择答案后显示解析...")
        test_layout.addWidget(self.explanation_text)

        # 下一题按钮
        self.next_question_btn = QtWidgets.QPushButton("下一题")
        self.next_question_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                padding: 10px 15px;
                font-size: 14px;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:disabled {
                background-color: #94a3b8;
            }
        """)
        self.next_question_btn.clicked.connect(self.generate_new_question)
        test_layout.addWidget(self.next_question_btn, alignment=QtCore.Qt.AlignRight)

        layout.addWidget(test_frame)

    def load_sample_data(self):
        """加载示例数据"""
        # 加载作业数据
        self.hw_table.setRowCount(3)
        homeworks = [
            ["基础训练1", "深蹲", "完成3组，每组10次", "2023-06-20", "未提交"],
            ["上肢力量", "俯卧撑", "完成4组，每组15次", "2023-06-25", "已提交"],
            ["核心训练", "平板支撑", "保持2分钟，3组", "2023-06-18", "已过期"]
        ]

        for row, hw in enumerate(homeworks):
            for col, data in enumerate(hw):
                item = QtWidgets.QTableWidgetItem(data)
                self.hw_table.setItem(row, col, item)

    def generate_new_question(self):
        """生成新的健身知识问题"""
        # 设置按钮为"等待中"并禁用
        self.next_question_btn.setText("等待中...")
        self.next_question_btn.setEnabled(False)
        QtWidgets.QApplication.processEvents()  # 强制更新UI

        # 清空当前问题和解析
        self.explanation_text.clear()
        self.question_label.setText("正在生成问题，请稍候...")
        QtWidgets.QApplication.processEvents()  # 强制更新UI

        # 禁用所有选项按钮
        for btn in self.option_buttons:
            btn.setEnabled(False)
            btn.setText("")
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    padding: 10px;
                    border: 1px solid #d9d9d9;
                    border-radius: 4px;
                    margin-top: 5px;
                    color: black !important;
                }
            """)
        QtWidgets.QApplication.processEvents()  # 强制更新UI

        # 使用线程或异步方式调用AI，避免界面冻结
        QtCore.QTimer.singleShot(0, self.generate_question_with_ai)

    def generate_question_with_ai(self):
        """实际调用AI生成问题的函数"""
        try:
            # 使用智谱AI生成健身知识问题
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[
                    {
                        "role": "user",
                        "content": "请生成一个关于健身或运动科学的选择题，要求：\n"
                                   "1. 问题要有专业性但不要太难\n"
                                   "2. 提供4个选项，其中一个是正确答案\n"
                                   "3. 格式如下：\n"
                                   "问题：...\n"
                                   "A. ...\n"
                                   "B. ...\n"
                                   "C. ...\n"
                                   "D. ...\n"
                                   "答案：X\n"
                                   "解析：..."
                    }
                ],
                temperature=0.7
            )

            # 处理AI响应
            self.process_ai_response(response.choices[0].message.content)

        except Exception as e:
            self.question_label.setText(f"生成问题失败: {str(e)}")
            print(f"智谱AI调用错误: {e}")
            # 即使出错也要恢复按钮状态
            self.next_question_btn.setText("下一题")
            self.next_question_btn.setEnabled(True)
            QtWidgets.QApplication.processEvents()  # 强制更新UI

    def process_ai_response(self, content):
        """处理AI返回的问题内容"""
        lines = content.split('\n')
        question = ""
        options = []
        answer = ""
        explanation = []
        parsing_explanation = False

        for line in lines:
            line = line.strip()
            if line.startswith("问题："):
                question = line[3:].strip()
            elif line.startswith(("A.", "B.", "C.", "D.")):
                options.append(line[2:].strip())
            elif line.startswith("答案："):
                answer = line[3:].strip().upper()
            elif line.startswith("解析："):
                parsing_explanation = True
                explanation.append(line[3:].strip())
            elif parsing_explanation:
                explanation.append(line)

        if question and len(options) == 4 and answer and explanation:
            self.current_question = question
            self.current_answer = answer
            self.current_explanation = "\n".join(explanation)

            self.question_label.setText(question)
            for i, option in enumerate(options):
                self.option_buttons[i].setText(f"{chr(65 + i)}. {option}")
                self.option_buttons[i].setEnabled(True)
        else:
            self.question_label.setText("问题格式不正确，请重试")
            print("AI返回的问题格式不正确:", content)

        # 只有在问题完全替换后才恢复按钮状态
        self.next_question_btn.setText("下一题")
        self.next_question_btn.setEnabled(True)
        QtWidgets.QApplication.processEvents()  # 强制更新UI

    def check_answer(self, option_idx):
        """检查用户选择的答案"""
        selected_option = chr(65 + option_idx)

        for i, btn in enumerate(self.option_buttons):
            btn.setEnabled(False)
            if chr(65 + i) == self.current_answer:
                btn.setStyleSheet("""
                    QPushButton {
                        text-align: left;
                        padding: 10px;
                        border: 2px solid #2ecc71;
                        border-radius: 4px;
                        margin-top: 5px;
                        background-color: #e8f8f0;
                    }
                """)
            elif i == option_idx:
                btn.setStyleSheet("""
                    QPushButton {
                        text-align: left;
                        padding: 10px;
                        border: 2px solid #e74c3c;
                        border-radius: 4px;
                        margin-top: 5px;
                        background-color: #fae8e6;
                    }
                """)

        if selected_option == self.current_answer:
            feedback = "✅ 回答正确！"
        else:
            feedback = f"❌ 回答错误，正确答案是 {self.current_answer}"

        self.explanation_text.setHtml(f"""
            <p style='font-weight: bold;'>{feedback}</p>
            <p style='font-weight: bold;'>解析：</p>
            <p>{self.current_explanation}</p>
        """)

        self.next_question_btn.setEnabled(True)
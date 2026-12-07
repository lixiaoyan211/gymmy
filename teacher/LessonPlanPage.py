from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QDateTime
from zhipuai import ZhipuAI
import os
from docx import Document


class LessonPlanPage(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_connections()

        # 初始化智谱AI客户端
        self.client = ZhipuAI(api_key="5f40bac83f0748bc8fd424e6382a995a.TJazSuwnptQxWsyv")
        self.ai_response_timer = QtCore.QTimer()
        self.ai_response_timer.timeout.connect(self.generate_lesson_plan)
        self.current_plan_content = ""

        # 确保教案目录存在
        if not os.path.exists("教案"):
            os.makedirs("教案")

    def setup_ui(self):
        """设置教案生成页面"""
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题
        title = QtWidgets.QLabel("AI运动教案生成")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)

        # 输入区域
        input_layout = QtWidgets.QHBoxLayout()
        input_layout.setSpacing(15)

        # 大纲输入框
        self.syllabus_input = QtWidgets.QTextEdit()
        self.syllabus_input.setPlaceholderText("请输入课程大纲或要求...")
        self.syllabus_input.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #d9d9d9;
                border-radius: 8px;
                padding: 15px;
                font-size: 18px;
                min-height: 100px;
            }
        """)
        input_layout.addWidget(self.syllabus_input)

        # 知识库输入框
        self.knowledge_input = QtWidgets.QTextEdit()
        self.knowledge_input.setPlaceholderText("请输入相关知识库内容...")
        self.knowledge_input.setStyleSheet(self.syllabus_input.styleSheet())
        input_layout.addWidget(self.knowledge_input)

        layout.addLayout(input_layout)

        # 控制按钮区域
        control_layout = QtWidgets.QHBoxLayout()
        control_layout.setSpacing(15)

        self.generate_btn = QtWidgets.QPushButton("生成教案")
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.generate_btn.setIcon(QtGui.QIcon("icons/generate.png"))

        self.regenerate_btn = QtWidgets.QPushButton("再次生成")
        self.regenerate_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        self.regenerate_btn.setIcon(QtGui.QIcon("icons/refresh.png"))
        self.regenerate_btn.setEnabled(False)

        self.download_btn = QtWidgets.QPushButton("下载教案")
        self.download_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.download_btn.setIcon(QtGui.QIcon("icons/download.png"))
        self.download_btn.setEnabled(False)

        control_layout.addWidget(self.generate_btn)
        control_layout.addWidget(self.regenerate_btn)
        control_layout.addWidget(self.download_btn)
        control_layout.addStretch()

        layout.addLayout(control_layout)

        # 教案显示区域
        self.plan_display = QtWidgets.QTextEdit()
        self.plan_display.setReadOnly(True)
        self.plan_display.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #d9d9d9;
                border-radius: 8px;
                padding: 15px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.plan_display, stretch=1)

        # 状态栏
        self.status_bar = QtWidgets.QStatusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #f5f7fa;
                border-top: 1px solid #d9d9d9;
                padding: 5px;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.status_bar)

    def setup_connections(self):
        """设置信号连接"""
        self.generate_btn.clicked.connect(self.start_generating)
        self.regenerate_btn.clicked.connect(self.start_generating)
        self.download_btn.clicked.connect(self.save_lesson_plan)

    def start_generating(self):
        """开始生成教案"""
        syllabus = self.syllabus_input.toPlainText().strip()
        knowledge = self.knowledge_input.toPlainText().strip()

        if not syllabus and not knowledge:
            self.status_bar.showMessage("请输入课程大纲或知识库内容", 3000)
            return

        # 禁用按钮并显示生成状态
        self.generate_btn.setEnabled(False)
        self.regenerate_btn.setEnabled(False)
        self.regenerate_btn.setText("生成中...")
        self.status_bar.showMessage("正在生成教案，请稍候...")

        # 清空之前的教案
        self.plan_display.clear()
        self.current_plan_content = ""

        # 启动定时器调用AI生成
        self.ai_response_timer.start(100)

    def generate_lesson_plan(self):
        """调用AI生成教案"""
        self.ai_response_timer.stop()  # 停止定时器

        syllabus = self.syllabus_input.toPlainText().strip()
        knowledge = self.knowledge_input.toPlainText().strip()

        try:
            # 构建提示词
            prompt = f"""根据以下课程大纲和相关知识库，生成一份详细的运动教案：

            【课程大纲】
            {syllabus}

            【相关知识库】
            {knowledge}

            请按照以下结构组织教案内容：
            1. 教学目标：明确本节课要达到的教学目标
            2. 教学内容：详细的知识点讲解
            3. 教学步骤：分步骤的教学流程，包括时间分配
            4. 实训练习：具体的练习内容和指导要点
            5. 考核内容：设计3-5个考核题目及参考答案
            6. 教学建议：针对可能出现的问题给出建议

            要求：内容专业、条理清晰、可操作性强。"""

            # 调用智谱AI接口
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                top_p=0.9
            )

            ai_response = response.choices[0].message.content
            self.current_plan_content = ai_response
            self.plan_display.setPlainText(ai_response)

            # 更新状态和按钮
            self.status_bar.showMessage("教案生成完成", 3000)
            self.generate_btn.setEnabled(True)
            self.regenerate_btn.setEnabled(True)
            self.regenerate_btn.setText("再次生成")
            self.download_btn.setEnabled(True)

        except Exception as e:
            error_msg = f"教案生成失败: {str(e)}"
            self.status_bar.showMessage(error_msg, 5000)
            self.plan_display.setPlainText(error_msg)
            self.generate_btn.setEnabled(True)
            self.regenerate_btn.setEnabled(True)
            self.regenerate_btn.setText("再次生成")

    def save_lesson_plan(self):
        """保存教案为Word文档"""
        if not self.current_plan_content:
            self.status_bar.showMessage("没有可保存的教案内容", 3000)
            return

        try:
            # 生成文件名
            timestamp = QDateTime.currentDateTime().toString("yyyyMMdd_hhmmss")
            filename = f"教案/运动教案_{timestamp}.docx"

            # 创建Word文档
            doc = Document()

            # 添加标题
            doc.add_heading('运动教案', level=0)

            # 添加内容
            for line in self.current_plan_content.split('\n'):
                if line.strip() == "":
                    continue
                if line.strip().endswith('：') or line.strip().endswith(':'):
                    doc.add_heading(line.strip(), level=1)
                else:
                    doc.add_paragraph(line)

            # 保存文档
            doc.save(filename)

            self.status_bar.showMessage(f"教案已保存到: {filename}", 5000)

        except Exception as e:
            self.status_bar.showMessage(f"保存失败: {str(e)}", 5000)
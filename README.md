# AI 私教——基于人体姿态估计的健身动作智能评估系统

<p align="center">
  <strong>AI Personal Trainer: Fitness Action Recognition and Intelligent Assessment System</strong>
</p>

<p align="center">
  基于计算机视觉与深度学习的人体运动分析系统，实现健身动作识别、动作质量评估与智能化训练辅助。
</p>

---

## 项目简介

本项目面向智能健身与运动辅助教学场景，设计并实现了一套基于人体姿态估计的健身动作智能评估系统。

系统通过摄像头或本地视频获取人体运动数据，利用 **YOLOv8-Pose** 提取人体骨骼关键点，构建人体姿态时序序列；结合关节角度计算、动态时间规整（DTW）及 LSTM 系列模型，对用户动作进行匹配与质量评估，从动作角度准确性、完整性、流畅性和稳定性等维度分析运动表现。

同时，系统集成智谱 GLM-4 大语言模型，提供 AI 健身助手、运动知识问答及教学辅助功能，为用户提供更加智能化的健身体验。

系统采用 Python + PyQt5 开发桌面应用，包含学生端、教师端和管理员端三个功能模块。

## 核心功能

### 1. 学生端

- **运动数据采集：** 支持摄像头实时采集和本地视频导入。
- **人体姿态检测：** 利用 YOLOv8-Pose 识别人体关键点，实时绘制人体骨架。
- **动作智能分析：** 提取人体关节角度序列，与标准动作进行匹配。
- **动作质量评估：** 从角度准确性、动作完整性、流畅性和稳定性等维度分析运动表现。
- **历史记录：** 查看运动分析记录及相关信息。
- **AI 健身助手：** 基于 GLM-4 实现健身知识对话。
- **智能健身问答：** 利用大语言模型生成健身知识选择题。
- **个人信息管理：** 支持个人资料及头像管理。

### 2. 教师端

- **教学数据看板：** 展示学生数量、动作库及教学统计信息。
- **学生管理：** 查看和维护学生信息。
- **标准动作库：** 管理健身动作及相关标准动作资料。
- **智能教案生成：** 利用大语言模型辅助生成运动教学方案。
- **成绩报告：** 查看和管理运动评估结果。
- **系统设置：** 提供教师端相关配置功能。

### 3. 管理员端

- 用户管理与权限维护
- 健身动作库管理
- 系统数据总览
- 动作分析记录管理
- 系统设置

## 核心技术方案

### 1. 人体姿态估计

采用 YOLOv8-Pose 进行人体姿态检测。

- 输入：RGB 视频帧。
- 输出：人体检测结果及 COCO 格式的 17 个关键点坐标。
- 关键点：包括肩部、肘部、腕部、髋部、膝部和踝部等。
- 置信度过滤：过滤低置信度关键点。

通过人体关键点构建骨骼结构，为后续人体运动分析提供基础数据。

### 2. 动作匹配与时序分析

基于人体关键点计算左右肘关节和左右膝关节角度，构建人体关节角度时序序列。

采用动态时间规整算法（DTW），对用户动作与数据库中的标准动作进行序列匹配，计算动作相似度，降低不同用户动作执行速度和序列长度差异带来的影响。

### 3. 动作质量评估

基于 PyTorch 构建多个 LSTM 时序模型，对人体运动序列进行分析：

| 评估维度 | 核心方法 | 评估内容 |
|---|---|---|
| 角度准确性 | LSTM Autoencoder | 基于用户与标准动作的特征表示进行相似度评估 |
| 动作完整性 | Completeness LSTM | 判断动作完成阶段 |
| 动作流畅性 | LSTM Autoencoder | 根据序列重构误差分析动作流畅程度 |
| 动作稳定性 | Stability Predictor | 根据时序预测误差分析运动稳定性 |

综合评分采用以下权重：

- 角度准确性：40%
- 动作完整性：30%
- 动作流畅性：30%

注：当前代码中稳定性作为独立分项输出，尚未纳入综合分计算。

### 4. 大语言模型辅助教学

集成智谱 GLM-4 模型，通过 API 调用实现：

- AI 健身知识问答。
- 健身知识选择题生成。
- 运动教学方案生成。

## 技术栈

| 类别 | 技术 |
|---|---|
| 开发语言 | Python |
| 桌面应用开发 | PyQt5、PyQtChart |
| 人体姿态估计 | YOLOv8-Pose |
| 深度学习框架 | PyTorch |
| 时序分析 | LSTM、DTW |
| 图像与视频处理 | OpenCV |
| 科学计算 | NumPy、SciPy、Scikit-learn |
| 数据库 | MySQL |
| 大语言模型 | Zhipu GLM-4 API |

## 项目结构

```text
gymmy/
│
├── login_system.py              # 登录与注册模块
│
├── student/                     # 学生端
│   ├── MainWindow.py            # 学生端主界面
│   ├── Video.py                 # 视频采集与动作分析界面
│   ├── pose_detection.py        # YOLOv8-Pose 姿态检测
│   ├── History.py               # 历史记录与 AI 助手
│   ├── Homework.py              # 智能健身问答
│   ├── Collect.py               # 个人信息管理
│   └── First.py                 # 学生端首页
│
├── teacher/                     # 教师端
│   ├── MainWindow.py
│   ├── DashboardPage.py
│   ├── StudentManagementPage.py
│   ├── ActionLibraryPage.py
│   ├── LessonPlanPage.py
│   ├── ReportPage.py
│   └── SettingsPage.py
│
├── manager/                     # 管理员端
│   ├── MainWindow.py
│   ├── DashboardPage.py
│   ├── UsersPage.py
│   ├── ActionsPage.py
│   ├── RecordsPage.py
│   └── SettingsPage.py
│
├── marking_system/              # 动作评估算法模块
│   ├── LocalVideo.py            # 本地视频动作评估
│   ├── sequence_analysis.py     # 动作序列分析
│   ├── performance_rating_final3.py
│   ├── yolov8s-pose.pt          # 姿态估计模型
│   ├── completeness_lstm.pth    # 动作完整性模型
│   ├── smoothness_ae.pth        # LSTM 自编码器
│   ├── stability_pred.pth       # 稳定性预测模型
│   └── scaler.pkl               # 特征标准化器
│
└── test/                        # 测试视频及相关素材
```

## 环境配置

### 1. Python 环境

建议使用 Python 3.9 创建独立环境：

```bash
conda create -n gymmy python=3.9 -y
conda activate gymmy
```

### 2. 安装依赖

```bash
pip install PyQt5 PyQtChart
pip install numpy scipy scikit-learn
pip install opencv-python ultralytics
pip install mysql-connector-python dtaidistance
pip install zhipuai python-docx
```

根据本机 CUDA 环境安装对应版本的 PyTorch：

```bash
pip install torch torchvision
```

注意：当前姿态检测代码部分位置指定使用 GPU 0，若使用 CPU 环境，需要将对应推理代码中的 `device='0'` 修改为 `device='cpu'`。

### 3. MySQL 数据库配置

动作评估模块使用 MySQL 存储标准动作及其关节角度序列。

需要提前创建数据库：

```sql
CREATE DATABASE action_db;
```

算法模块使用以下数据表：

| 数据表 | 主要字段 | 作用 |
|---|---|---|
| action | action_id、name、is_standard | 存储动作信息及标准动作标识 |
| action_frame | action_id、frame_id、frame_number | 存储动作帧信息 |
| frame_angle | frame_id、angle_name、angle_value | 存储各帧关节角度 |

需要提前导入标准动作数据，供 DTW 算法进行动作匹配。

**注意：** 当前仓库未提供完整的数据库初始化 SQL 脚本，需根据上述字段及代码中的查询语句自行准备数据库。数据库连接参数需要根据本地 MySQL 配置修改。

### 4. 大语言模型配置

系统中的 AI 助手、智能问答及教案生成模块使用智谱 GLM-4 API。

需要准备有效的智谱 API Key，并安装 `zhipuai` SDK。

建议将代码中的明文 API Key 改为环境变量读取：

```python
import os
from zhipuai import ZhipuAI

client = ZhipuAI(
    api_key=os.getenv("ZHIPUAI_API_KEY")
)
```

Windows PowerShell 设置环境变量：

```powershell
$env:ZHIPUAI_API_KEY="你的API_KEY"
```

## 系统运行

当前可以分别启动三个角色的桌面界面。

**学生端：**

```bash
cd student
python MainWindow.py
```

**教师端：**

```bash
cd teacher
python MainWindow.py
```

**管理员端：**

```bash
cd manager
python MainWindow.py
```

注意：上述命令从对应目录启动，以保证相对路径下的模型文件和界面资源能够正常加载。

当前 `login_system.py` 中的角色启动路径仍引用旧的中文目录名称，与仓库现有的 `student`、`teacher`、`manager` 目录不一致。使用统一登录入口前，需要先修正对应路径。

## 系统演示

**系统操作演示视频：** 待补充。

<!-- 上传系统操作演示视频后，在这里添加视频链接。 -->


## License

License 尚未指定。如需公开发布或允许他人使用、修改和分发代码，建议在仓库中添加相应的 LICENSE 文件。

# 智能教育辅助系统 / Intelligent Education Assistance System

> 基于 PyQt5 的教育管理系统，集成人脸识别登录、AI作业生成与批改 GPT智能对话、语音输入、成绩可视化分析等功能。

> PyQt5-based education management system featuring face recognition login, AI-powered homework generation & grading, GPT-powered chat, voice input (Baidu ASR), and grade analytics with charts.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 🎯 项目概述

这是一个本科毕业设计项目，构建了一套完整的智能教育辅助系统。系统分为**学生端**和**教师端**两大模块，支持教学管理、作业智能生成、AI答疑、成绩可视化等核心功能。

---

## ✨ 核心功能

### 👨‍🎓 学生端

| 功能 | 说明 |
|------|------|
| **人脸识别登录** | 使用 `face_recognition` 库进行人脸比对认证 |
| **个人信息管理** | 查看/上传头像、个人信息、身份证、考号等 |
| **成绩可视化** | 饼图（个人/班级平均分对比）+ 折线图（成绩走势） |
| **作业管理** | 查看AI生成的作业、提交答案、查看教师批改 |
| **交流区** | 师生实时聊天、历史记录、搜索功能 |

### 👨‍🏫 教师端

| 功能 | 说明 |
|------|------|
| **身份认证** | 密码登录 + 人脸识别双重验证 |
| **学生管理** | 添加/编辑/删除学生信息、批量管理 |
| **AI作业生成** | 点击生成AI作业题目，自动入库 |
| **AI作业批改** | 教师批改后学生可查看评语 |
| **GPT智能对话** | 内置GPT-3.5教学助理，实时答疑 |
| **语音输入** | 百度ASR语音识别，解放双手 |
| **一对一/群聊** | 支持师生私聊和班级群聊 |
| **成绩管理** | 录入成绩、可视化分析（grade_statistics模块）|

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────┐
│                   MainApplication                     │
│              (PyQt5 主窗口 + 登录切换)                 │
└──────────────┬──────────────────────┬────────────────┘
               │                      │
        ┌──────▼──────┐       ┌──────▼──────┐
        │  StudentLogin │       │ TeacherLogin │
        └──────┬──────┘       └──────┬──────┘
               │                      │
    ┌──────────┼──────────┐   ┌─────────┼──────────┐
    │          │          │   │         │          │
┌───▼───┐ ┌────▼───┐ ┌───▼───▼──┐ ┌───▼────────▼──┐
│Student │ │Student │ │Communi-  │ │TeacherComm-   │
│ Info   │ │Home-   │ │ cation   │ │Center         │
│        │ │work    │ │Center    │ │(AI/GPT/Chat)  │
└────────┘ └────────┘ └──────────┘ └───────────────┘
```

---

## 🛠️ 技术栈

| 类别 | 技术 |
|------|------|
| **GUI框架** | PyQt5 |
| **数据库** | MySQL (pymysql) |
| **AI - 人脸识别** | `face_recognition` / OpenCV |
| **AI - 智能作业** | GPT-3.5-turbo (OpenAI API) |
| **AI - 本地模型** | GPT4All / ChatGLM-6B (可选，本地部署) |
| **语音识别** | 百度ASR (`baidu-aip`) |
| **数据可视化** | Matplotlib (饼图、折线图) |
| **打包工具** | PyInstaller |

---

## 📦 安装依赖

```bash
pip install PyQt5==5.15.10
pip install pymysql
pip install face_recognition
pip install opencv-python
pip install baidu-aip
pip install matplotlib
pip install pyaudio
pip install openai
pip install requests
```

> **提示**：部分依赖（如 `face_recognition`）在 Windows/macOS 上安装较复杂，请参考 [face_recognition 安装指南](https://github.com/ageitgey/face_recognition#installation)。

---

## ⚙️ 配置说明

### 1. 数据库配置

代码中 MySQL 连接信息（`localhost / root / mmmmmm / test`）位于：

- `student_module/student_login.py`
- `student_module/student_info.py`
- `student_module/communication_center.py`
- `student_module/homework_management.py`
- `teacher_module/TeacherLogin.py`
- `teacher_module/communicationcenter_teacher.py`

**请根据本地环境修改** `password='mmmmmm'` 和 `database='test'`。

### 2. 数据库建表

参考以下建表语句创建数据库和表结构：

```sql
CREATE DATABASE IF NOT EXISTS test DEFAULT CHARSET utf8mb4;

-- 学生登录表
CREATE TABLE students (
    stuid VARCHAR(20) PRIMARY KEY,
    password VARCHAR(100) NOT NULL
);

-- 学生信息表
CREATE TABLE stuinfo (
    stuid VARCHAR(20) PRIMARY KEY,
    nickname VARCHAR(50),
    identicalcard VARCHAR(20),
    gender VARCHAR(10),
    birthday DATE
);

-- 考试信息表
CREATE TABLE examinfo (
    stuid VARCHAR(20),
    name VARCHAR(50),
    id_card VARCHAR(20),
    exam_number VARCHAR(50),
    birthday DATE,
    photo BLOB,
    introduction TEXT
);

-- 成绩主表
CREATE TABLE stuinfo_main (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stuid VARCHAR(20),
    subject VARCHAR(50),
    score FLOAT,
    exam_date DATE,
    exam_location VARCHAR(100)
);

-- 聊天消息表
CREATE TABLE chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    message TEXT,
    timestamp DATETIME,
    nickname VARCHAR(50),
    stuid VARCHAR(20),
    tid INT
);

-- AI交互表
CREATE TABLE ai_interactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_message TEXT,
    ai_response TEXT,
    username VARCHAR(50),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- AI作业表
CREATE TABLE ai_homework (
    id INT AUTO_INCREMENT PRIMARY KEY,
    class VARCHAR(20),
    stuname VARCHAR(50),
    user_question TEXT,
    ai_generated_question TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 学生答案表
CREATE TABLE student_answers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20),
    question_id INT,
    answer TEXT,
    correction_comment TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 师生一对一聊天表
CREATE TABLE newchat (
    id INT AUTO_INCREMENT PRIMARY KEY,
    chat_name VARCHAR(100),
    student_stuid VARCHAR(20),
    group_type VARCHAR(20),
    sender_type VARCHAR(50)
);

-- 师生聊天消息表
CREATE TABLE student_chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stuid VARCHAR(20),
    chat_name VARCHAR(100),
    message TEXT,
    message_image LONGBLOB,
    sender_type VARCHAR(50),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 3. 百度ASR配置（如需语音功能）

在 `teacher_module/communicationcenter_teacher.py` 中修改：

```python
APP_ID = 'your_app_id'
API_KEY = 'your_api_key'
SECRET_KEY = 'your_secret_key'
```

请前往 [百度AI开放平台](https://ai.baidu.com/) 申请语音识别服务。

### 4. OpenAI API配置（如需GPT功能）

在 `teacher_module/communicationcenter_teacher.py` 中修改：

```python
self.openai_api_key = "sk-your-api-key"
self.api_url = 'https://api.132006.xyz/v1/chat/completions'  # 或使用官方 endpoint
```

---

## 🚀 运行方式

### 方式一：直接运行

```bash
cd intelligent-education-system
python main.py
```

### 方式二：打包为可执行文件

```bash
pip install pyinstaller
pyinstaller main.spec
```

---

## 📁 项目结构

```
intelligent-education-system/
├── main.py                           # 主程序入口（登录切换）
├── db.py                             # 人脸识别模块
├── student_module/                    # 学生端模块
│   ├── student_login.py               # 学生登录
│   ├── student_info.py                # 学生信息/成绩可视化
│   ├── communication_center.py        # 交流中心（聊天/作业）
│   └── homework_management.py         # 作业管理
├── teacher_module/                    # 教师端模块
│   ├── TeacherLogin.py               # 教师登录（密码+人脸）
│   ├── communicationcenter_teacher.py # 教师通信中心（AI对话/GPT/语音）
│   ├── left_click_script.py          # AI作业生成脚本
│   ├── right_click_script.py         # AI作业批改脚本
│   ├── new_chat_dialog.py            # 新建聊天对话框
│   └── newchat.py                    # 聊天管理
├── grade_statistics/                  # 成绩管理系统（独立子模块）
│   ├── main.py                        # 成绩管理主程序
│   ├── AddAdmin.py                    # 添加管理员
│   ├── EditAdmin.py                   # 编辑管理员
│   ├── login.py                       # 成绩系统登录
│   ├── Students.csv                   # 学生数据
│   └── Grade.csv                     # 成绩数据
├── assets/                           # 资源文件（图标/图片）
│   ├── fuck.png                       # 主窗口图标
│   ├── switch.png                     # 切换按钮
│   ├── teacher.png                    # 教师图标
│   ├── login.png / logins.png         # 登录图标
│   ├── PASDD.png / passward.png       # 密码图标
│   ├── microphone.png / send.png      # 语音/发送按钮
│   ├── 121.jpg                        # 人脸识别注册照片
│   └── soundwave.gif                  # 录音动画
├── index.html                        # 详情页Web内容
└── requirements.txt                  # 依赖列表
```

---

## ⚠️ 注意事项

1. **大模型文件**：本仓库**不包含** GPT4All / ChatGLM-6B 等大模型文件（约 7GB+），如有需要请自行下载并放置在 `gpt4all/` 和 `chatglm-6b/` 目录下。

2. **关于本地大模型的说明**：本项目完成于 **2023年**（2024届本科毕业设计）。在当时，本地大模型尚属少数玩家的探索领域，主流方案多为调用第三方 API（OpenAI GPT、百度文心等）来实现 AI 功能。项目预留了 GPT4All / ChatGLM-6B 等本地模型接口，但实际部署时以 API 方式为主。如需完整本地化，可将 `gpt4all/` 和 `chatglm-6b/` 目录下的模型文件补充完整即可。

2. **硬编码路径**：原项目部分代码包含 Windows 硬编码路径，已将此类路径标记，请根据实际环境修改。

3. **数据库安全**：`db.py` 中的密码（`mmmmmm`）为明文存储，请勿用于生产环境。

4. **API密钥**：代码中包含百度ASR和OpenAI API密钥（为原项目实际使用值），请替换为你自己的密钥。

---

## 📝 原项目信息

- **Author / 作者**：kndhjk
- **Type / 类型**：Undergraduate Graduation Project / 本科毕业设计
- **Year / 时间**：2023 (Class of 2024 / 2024届)
- **Tech Stack / 技术方向**：PyQt5 Desktop App + AI LLM Integration (API-first, local models optional) / PyQt5桌面应用 + AI大模型集成（API调用为主，本地模型为辅）

---

## 📄 License

MIT License - 详见 [LICENSE](LICENSE) 文件

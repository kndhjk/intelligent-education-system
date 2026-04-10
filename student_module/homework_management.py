import pymysql
from PyQt5 import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *


class HomeworkManagement(QWidget):
    def __init__(self, stuid=None, nickname=None):
        super().__init__()
        self.stuid = stuid
        self.nickname = nickname
        self.initUI()
        self.answers = {}  # 初始化存储答案的字典
        self.loadQuestions()  # 加载作业内容
        self.questionDisplay.setContextMenuPolicy(Qt.CustomContextMenu)
        self.questionDisplay.customContextMenuRequested.connect(self.onContextMenurequested)

        print(self.nickname, self.stuid)


    def initUI(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)  #在控件中添加空格间距

        # 计时器
        self.timerLabel = QLabel("00:00:00")
        self.timerLabel.setFont(QFont('Arial', 16, QFont.Bold))
        self.timer = QTimer()
        self.time = QTime(0, 0, 0)
        self.timer.timeout.connect(self.updateTimer)
        layout.addWidget(self.timerLabel, alignment=Qt.AlignCenter)

        # 问题展示
        self.questionDisplay = QTextEdit()
        self.questionDisplay.setFont(QFont('Arial', 14))
        self.questionDisplay.setReadOnly(True)
        self.questionDisplay.setPlaceholderText("题目将在此显示...")
        self.questionDisplay.setMaximumHeight(200)  # 设置最大高度
        layout.addWidget(self.questionDisplay)

        # 输入回答
        self.answerInput = QTextEdit()
        self.answerInput.setFont(QFont('Arial', 14))
        self.answerInput.setPlaceholderText("在此输入你的答案...")
        self.answerInput.setMinimumHeight(200)  # 最小高度
        layout.addWidget(self.answerInput)

        # 切换题目
        buttonLayout = QHBoxLayout()
        self.prevButton = QPushButton("上一题")
        self.prevButton.clicked.connect(self.previousQuestion)  # 连接到上一题的方法
        self.nextButton = QPushButton("下一题")
        self.nextButton.clicked.connect(self.nextQuestion)  # 连接到下一题的方法
        self.viewFeedbackButton = QPushButton("查看批改")
        self.viewFeedbackButton.clicked.connect(self.viewTeacherFeedback)  # 连接到查看批改的方法
        self.submitButton = QPushButton("提交作业")
        self.submitButton.clicked.connect(self.submitHomework)
        buttonLayout.addWidget(self.prevButton)
        buttonLayout.addWidget(self.nextButton)
        buttonLayout.addWidget(self.viewFeedbackButton)  # 将查看批改按钮添加到布局中
        buttonLayout.addStretch()  # 在题目和提交按钮中间添加间距
        buttonLayout.addWidget(self.submitButton)
        layout.addLayout(buttonLayout)

        # 线程区域
        self.progressBar = QProgressBar()
        self.progressBar.setMaximum(100)  # 最大接收100个问题
        self.progressBar.setValue(0)  # 初始问题
        layout.addWidget(self.progressBar)

        self.setLayout(layout)
        self.timer.start(1000)  # 每秒更新

    def connect_to_database(self):
        return pymysql.connect(host='localhost',
                               user='root',
                               password='mmmmmm',
                               database='test',
                               charset='utf8mb4',
                               cursorclass=pymysql.cursors.DictCursor)

    def onContextMenurequested(self, position):
        contextMenu = QMenu()
        refreshAction = contextMenu.addAction("刷新")
        action = contextMenu.exec_(self.questionDisplay.mapToGlobal(position))

        if action == refreshAction:
            self.loadQuestions()

    def viewTeacherFeedback(self):
        # 获取当前问题的ID
        current_question_id = self.questions[self.current_question_index]['id']
        # 获取学生ID的前8位
        class_identifier = self.stuid[:8]
        # 连接数据库
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 查询教师批改意见
                sql = """
                SELECT sa.correction_comment, ah.ai_generated_question
                FROM student_answers sa
                JOIN ai_homework ah ON sa.question_id = ah.id
                WHERE sa.student_id = %s AND sa.question_id = %s AND ah.class = %s
                """
                cursor.execute(sql, (self.stuid, current_question_id, class_identifier))
                result = cursor.fetchone()
                if result and result['correction_comment']:
                    correction_comment = result['correction_comment']
                    ai_generated_question = result['ai_generated_question']
                    # 显示教师批改意见和AI生成的问题
                    dialog = QDialog(self)
                    dialog.setWindowTitle("查看批改")
                    dialogWidth = 400
                    dialogHeight = 200
                    dialog.resize(dialogWidth, dialogHeight)  # 设置对话框的大小

                    # 获取“查看批改”按钮的位置
                    buttonPos = self.viewFeedbackButton.mapToGlobal(self.viewFeedbackButton.pos())

                    # 计算对话框应该显示的位置，使其相对于按钮居中
                    # 计算对话框应该显示的位置，使其位于按钮上方并居中
                    dialogX = buttonPos.x() + (self.viewFeedbackButton.width() / 2) - (dialogWidth / 2)
                    dialogY = buttonPos.y() - dialogHeight-470  # 修改为位于按钮上方

                    # 防止对话框显示在屏幕外
                    screenGeometry = QApplication.desktop().screenGeometry()
                    dialogX = max(dialogX, screenGeometry.x())
                    dialogY = max(dialogY, screenGeometry.y())
                    dialogX = min(dialogX, screenGeometry.width() - dialogWidth)
                    dialogY = min(dialogY, screenGeometry.height() - dialogHeight)

                    dialog.move(dialogX, dialogY)  # 更新对话框位置使其居中

                    # 对话框的布局和内容设置...
                    layout = QVBoxLayout(dialog)

                    scrollArea = QScrollArea(dialog)
                    scrollArea.setWidgetResizable(True)

                    contentWidget = QWidget()
                    scrollArea.setWidget(contentWidget)

                    contentLayout = QVBoxLayout(contentWidget)

                    feedback_message = f"AI生成的问题: {ai_generated_question}\n教师批改意见: {correction_comment}"
                    messageLabel = QLabel(feedback_message)
                    messageLabel.setWordWrap(True)
                    contentLayout.addWidget(messageLabel)

                    layout.addWidget(scrollArea)

                    okButton = QPushButton("确定", dialog)
                    okButton.clicked.connect(dialog.accept)
                    layout.addWidget(okButton)

                    dialog.exec_()
                else:
                    # 当没有找到相关的批改信息时直接显示警告框“你好”
                    QMessageBox.warning(self, "未找到批改信息", "该作业尚未提交或请等待教师批改")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"查询批改信息时发生错误: {e}")
        finally:
            connection.close()

    def loadQuestions(self):
        class_identifier = self.stuid[:8]
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 查询班级和学生姓名或全班的记录
                sql = "SELECT id,user_question, ai_generated_question FROM ai_homework WHERE class = %s AND (stuname = %s OR stuname = '全班') ORDER BY timestamp"
                cursor.execute(sql, (class_identifier, self.nickname))
                result = cursor.fetchall()

                # 如果有结果，显示第一个问题，初始化一个索引来追踪当前显示的问题
                if result:
                    self.current_question_index = 0
                    self.questions = [{'id': item['id'], 'user_question': item['user_question'], 'ai_generated_question': item['ai_generated_question']} for item in result]

                    self.updateQuestionDisplay()
                    self.progressBar.setMaximum(len(self.questions))
                else:
                    self.questionDisplay.setText("没有相关的问题。")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载问题时发生错误: {e}")
        finally:
            connection.close()

    def filter_content(self, content):
        end_keyword = "新生成的题目的参考答案"

        # 找到“新生成的题目的参考答案”关键词的位置
        end_index = content.find(end_keyword)

        # 如果找到关键词，截取到该位置；否则保留全部内容
        filtered_content = content[:end_index] if end_index != -1 else content

        return filtered_content

    def updateQuestionDisplay(self):
        # 显示当前索引的问题
        if self.questions and 0 <= self.current_question_index < len(self.questions):
            question = self.questions[self.current_question_index]
            # 先显示 user_question
            user_question_text = f"用户问题: {question['user_question']}\n"
            # 应用内容过滤
            filtered_ai_generated_question = self.filter_content(question['ai_generated_question'])
            # 拼接并显示 ai_generated_question
            ai_generated_question_text = f"AI 生成的问题: {filtered_ai_generated_question}"
            # 设置文本到展示区
            display_text = user_question_text + ai_generated_question_text
            self.questionDisplay.setText(display_text)

            # 加载对应问题的答案，如果之前未输入，则显示空
            self.answerInput.setText(self.answers.get(question['id'], ""))

        else:
            self.questionDisplay.setText("没有更多的问题。")

    def previousQuestion(self):
        if self.current_question_index > 0:
            # 保存当前答案
            current_question_id = self.questions[self.current_question_index]['id']
            self.answers[current_question_id] = self.answerInput.toPlainText()

            # 切换到前一个问题
            self.current_question_index -= 1
            self.updateQuestionDisplay()
            self.progressBar.setValue(self.current_question_index + 1)

    def nextQuestion(self):
        if self.current_question_index < len(self.questions) - 1:
            # 保存当前答案
            current_question_id = self.questions[self.current_question_index]['id']
            self.answers[current_question_id] = self.answerInput.toPlainText()

            # 切换到下一个问题
            self.current_question_index += 1
            self.updateQuestionDisplay()
            self.progressBar.setValue(self.current_question_index + 1)

    def updateTimer(self):
        self.time = self.time.addSecs(1)
        self.timerLabel.setText(self.time.toString("hh:mm:ss"))

    def submitHomework(self):
        # 获取数据库连接
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 遍历保存的答案
                for question_id, answer_text in self.answers.items():
                    # 准备SQL语句
                    sql = """
                    INSERT INTO student_answers (student_id, question_id, answer, timestamp)
                    VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
                    """
                    # 执行SQL语句
                    cursor.execute(sql, (self.stuid, question_id, answer_text))
                # 提交到数据库执行
                connection.commit()
            # 显示提交成功信息
            QMessageBox.information(self, "提交成功", "作业已成功提交！")
        except Exception as e:
            # 若出现异常，显示错误信息
            QMessageBox.critical(self, "提交失败", f"提交作业时发生错误: {e}")
        finally:
            # 关闭数据库连接
            connection.close()

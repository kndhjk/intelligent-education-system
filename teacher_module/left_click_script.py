import sys
import threading

import openai
import pymysql
import requests
from PyQt5.QtGui import QMovie, QPixmap
from PyQt5.QtWidgets import QApplication, QDialog, QVBoxLayout, QLabel, QTextEdit, QHBoxLayout, QPushButton, QCheckBox, \
    QMessageBox, QComboBox
from PyQt5.QtCore import QPropertyAnimation, QRect, Qt, QEvent


class UpdateUIEvent(QEvent):
    EVENT_TYPE = QEvent.Type(QEvent.registerEventType())

    def __init__(self, result, saveUserQuestion, saveAIGenerated, user_question, ai_generated_question, difficulty_level, teacher_name, student_name, class_info):
        super().__init__(UpdateUIEvent.EVENT_TYPE)
        self.result = result
        self.saveUserQuestion = saveUserQuestion
        self.saveAIGenerated = saveAIGenerated
        self.user_question = user_question
        self.ai_generated_question = ai_generated_question
        self.difficulty_level = difficulty_level
        self.teacher_name = teacher_name
        self.student_name = student_name
        self.class_info = class_info  # 新增属性以存储班级信息


class AnimatedDialog(QDialog):
    def __init__(self, start_x, start_y, username, parent=None):
        super().__init__(parent, Qt.WindowCloseButtonHint | Qt.WindowTitleHint)
        self.username = username  # 将用户名保存为实例变量
        self.setModal(False)
        self.openai_api_key = "YOUR_OPENAI_API_KEY_HERE"
        self.api_url = 'https://api.132006.xyz/v1/chat/completions'
        self.start_x = start_x - 160
        self.start_y = start_y - 100
        self.init_ui()

    def init_ui(self):
        self.dialog_width = 500
        self.dialog_height = 400
        self.setGeometry(self.start_x, self.start_y, self.dialog_width // 4, self.dialog_height // 4)
        self.setWindowTitle("AI 作业")

        layout = QVBoxLayout()

        self.questionInput = QTextEdit(self)
        self.questionInput.setPlaceholderText("请输入题目...")
        layout.addWidget(self.questionInput)
        # 用户输入框存入数据库的复选框
        self.saveUserQuestionCheckBox = QCheckBox("将用户题目存入数据库")
        layout.addWidget(self.saveUserQuestionCheckBox)

        # AI生成内容存入数据库的复选框
        self.saveAIGeneratedCheckBox = QCheckBox("将AI生成内容存入数据库")
        layout.addWidget(self.saveAIGeneratedCheckBox)

        # 创建一个QLabel用于显示旁边的文本
        self.loadingTextLabel = QLabel("题目生成中...", self)
        self.loadingTextLabel.setGeometry(250, 160, 200, 30)  # 根据需要调整位置和大小
        self.loadingTextLabel.hide()  # 初始时隐藏文本

        # 创建一个QLabel用于显示图片
        self.imageLabel = QLabel(self)
        self.imageLabel.setGeometry(220, 160, 30, 30)  # 根据需要调整位置和大小
        self.imageLabel.setPixmap(QPixmap("./teacher_module/ai222.png"))  # 设置图片
        self.imageLabel.hide()  # 初始时隐藏图片

        # 创建一个QLabel用于显示GIF动画
        self.loadingGifLabel = QLabel(self)
        self.loadingGifLabel.setGeometry(310, 100, 150, 150)  # 设置GIF的位置和大小
        self.loadingGif = QMovie("./teacher_module/Spinner-1s-74px.gif")
        self.loadingGifLabel.setMovie(self.loadingGif)
        self.loadingGifLabel.hide()  # 初始时隐藏GIF

        self.resultDisplay = QTextEdit(self)
        self.resultDisplay.setPlaceholderText("题目难度评级和生成的题目将显示在这里...")
        self.resultDisplay.setReadOnly(True)
        layout.addWidget(self.resultDisplay)

        buttonLayout = QHBoxLayout()
        # 创建班级选择器
        self.studentComboBox = QComboBox(self)
        buttonLayout.addWidget(self.studentComboBox)
        self.classComboBox = QComboBox(self)
        self.studentComboBox.addItem("选择推送作业的具体学生")
        self.classComboBox.addItem("选择要推送作业的班级")
        self.classComboBox.addItems([f"{i}班" for i in range(1, 100)])  # 生成1班到99班的选项
        layout.addWidget(self.classComboBox)  # 将班级选择器添加到布局
        self.classComboBox.currentIndexChanged.connect(self.onClassComboBoxChanged)  # 当选择改变时触发
        self.generateButton = QPushButton("生成题目", self)
        self.generateButton.clicked.connect(self.onGenerateButtonClicked)

        buttonLayout.addWidget(self.generateButton)
        layout.addLayout(buttonLayout)

        self.setLayout(layout)

    def onClassComboBoxChanged(self):

        class_number = self.classComboBox.currentText().strip("班")  # 获取当前选中的班级编号
        class_identifier = f"2210512{class_number}"  # 构建班级标识符
        self.update_class_students_combobox(class_identifier)

    def fetch_class_students(self, class_identifier):
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                sql = "SELECT stuid, name FROM examinfo WHERE stuid LIKE %s"
                # 使用LIKE操作符匹配班级标识符
                cursor.execute(sql, (f"{class_identifier}%",))
                results = cursor.fetchall()
                return results
        except Exception as e:
            QMessageBox.critical(self, "错误", f"数据库查询时发生错误: {e}")
        finally:
            connection.close()

    def update_class_students_combobox(self, class_identifier):
        # 首先清除下拉框现有的内容
        self.studentComboBox.clear()
        students = self.fetch_class_students(class_identifier)
        if not students:
            self.studentComboBox.addItem("班级不存在，请重新选择")
            QMessageBox.warning(self, "警告", "班级不存在，请重新选择班级。")
            return
        else:
            # 在下拉框最上面添加一个"全班"选项
            self.studentComboBox.addItem("全班")

            # 将获取到的学生添加到下拉框中
            for student in students:
                self.studentComboBox.addItem(student['name'])

    def onGenerateButtonClicked(self):
        # 检查问题输入框是否为空
        question = self.questionInput.toPlainText().strip()
        if not question:
            QMessageBox.warning(self, "警告", "请输入题目。")
            return

        # 检查是否选择了保存到数据库的选项以及是否选择了班级和学生
        if self.saveUserQuestionCheckBox.isChecked() or self.saveAIGeneratedCheckBox.isChecked():
            # 检查是否选择了班级和学生
            if self.classComboBox.currentText() == "选择要推送作业的班级" or self.studentComboBox.currentText() == "选择推送作业的具体学生":
                QMessageBox.warning(self, "警告", "保存到数据库时必须选择班级和学生。")
                return

            # 检查班级是否存在
            if self.studentComboBox.itemText(0) == "班级不存在，请重新选择":
                QMessageBox.warning(self, "警告", "所选班级不存在，请重新选择班级。")
                return

        self.startLoadingAnimation()
        self.generateQuestion()

    def get_students_from_db(self, class_identifier):
        # 建立数据库连接
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 执行查询，使用LIKE操作符来匹配班级号
                # 假设stuid是一个字符串，我们要匹配的是第8位数字
                class_pattern = f"2210512{class_identifier}%"  # 例如，如果class_identifier是3，则匹配的是22105123%
                sql = "SELECT name FROM examinfo WHERE stuid LIKE %s"
                cursor.execute(sql, (class_pattern,))
                # 提取查询结果
                students = [row['name'] for row in cursor.fetchall()]
                return students
        except Exception as e:
            print(f"数据库查询失败: {e}")
            return []
        finally:
            connection.close()

    def startLoadingAnimation(self):
        self.loadingGif.start()
        self.loadingGifLabel.show()
        self.loadingTextLabel.show()  # 显示文本
        self.imageLabel.show()  # 显示图片

    def start_animation(self):

        screen_rect = QApplication.desktop().screenGeometry()
        # 动画结束位置为屏幕中心
        end_x = (screen_rect.width() - self.dialog_width) // 2
        end_y = (screen_rect.height() - self.dialog_height) // 2
        end_rect = QRect(end_x, end_y, self.dialog_width, self.dialog_height)

        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(500)
        # 从较小尺寸开始动画
        self.animation.setStartValue(QRect(self.start_x, self.start_y, self.dialog_width // 2, self.dialog_height // 2))
        # 动画结束时扩展到正常尺寸
        self.animation.setEndValue(end_rect)
        self.animation.start()

    def closeEvent(self, event):
        # 重写关闭事件
        event.ignore()  # 忽略原本的关闭事件

        # 创建一个新的动画，使得对话框缩小到起始位置
        self.closingAnimation = QPropertyAnimation(self, b"geometry")
        self.closingAnimation.setDuration(500)
        self.closingAnimation.setStartValue(QRect(self.x(), self.y(), self.dialog_width, self.dialog_height))
        # 确保结束尺寸不小于对话框的最小尺寸
        end_width = max(self.dialog_width // 4, self.minimumWidth())
        end_height = max(self.dialog_height // 4, self.minimumHeight())
        self.closingAnimation.setEndValue(QRect(self.start_x, self.start_y, end_width, end_height))

        # 动画结束后关闭对话框
        self.closingAnimation.finished.connect(self.realClose)
        self.closingAnimation.start()

    def realClose(self):
        # 真正关闭对话框的方法
        self.accept()  # 使用 accept 而不是 close 以触发 QDialog 的 accepted 信号
    def connect_to_database(self):
        return pymysql.connect(host='localhost',
                               user='root',
                               password='mmmmmm',
                               database='test',
                               charset='utf8mb4',
                               cursorclass=pymysql.cursors.DictCursor)

    def call_chatgpt_api(self, question):
        try:
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.openai_api_key }'
            }
            request_data = {
                'messages': [
                    {"role": "system",
                     "content": "AI助教，您的任务是分析用户提供的题目，首先给出该题目的难度评级并给出大致参考答案，然后基于该难度生成一个全新的类似难度的题目，并给出大致参考答案。回答问题的顺序不要错位！你的回答只能是‘题目难度评级’：‘(里面是题目的难度等级--简单-中等--困难---超纲)’，‘该题目参考答案’：‘（里面是你给出的该题目参考答案）’，‘生成的类似难度的新题目’：‘（根据原本的题目重新出一个类似难度的新题目，必须有题目，而不是简单的评级）’，‘新生成的题目的参考答案’：‘（给出你出的题目的答案！）’"},
                    {"role": "user", "content": question}
                ],
                'model': 'gpt-3.5-turbo',
                'stream': False
            }
            response = requests.post(self.api_url, headers=headers, json=request_data)
            data = response.json()

            # 确保 data 包含 'choices' 且其非空
            if 'choices' in data and len(data['choices']) > 0:
                first_choice = data['choices'][0]
                # 确保 first_choice 包含 'message' 和 'content'
                if 'message' in first_choice and 'content' in first_choice['message']:
                    content = first_choice['message']['content'].strip()
                    # 进一步的处理逻辑...
                    return {"new_question": content}
                else:
                    print("响应的结构不包含预期的 'message' 或 'content' 键。")
            else:
                print("响应的 choices 是空的。")
        except Exception as e:
            print(f"与ChatGPT API交互时发生错误: {e}")

        return None

    def parse_ai_response(self, content):
        # 这里是解析函数，根据实际情况调整
        lines = content.split('\n')
        difficulty = "未知"
        new_question = "无法生成新题目。"
        for line in lines:
            if line.startswith("难度评级："):
                difficulty = line.split("难度评级：")[1].strip()
            elif line.startswith("生成的题目："):
                new_question = line.split("生成的题目：")[1].strip()
        return {"difficulty": difficulty, "new_question": new_question}

    def generateQuestion(self):
        self.startLoadingAnimation()
        question = self.questionInput.toPlainText()
        if not question:
            QMessageBox.warning(self, "警告", "请先输入一个题目。")
            self.finishLoadingAnimation()
            return

        # 使用线程来调用API
        threading.Thread(target=self.call_chatgpt_api_and_update_ui, args=(question,)).start()

    def call_chatgpt_api_and_update_ui(self, question):
        teacher_name = self.username  # 从实例变量获取用户名
        selected_student = self.studentComboBox.currentText()
        selected_class_number = self.classComboBox.currentText().strip("班")
        selected_class_identifier = f"2210512{selected_class_number}"  # 构建班级标识符

        # 当选择全班时，将学生名称设为全班，并将班级标识符传递给saveToDatabase
        print(selected_class_identifier)
        student_name = "全班" if selected_student == "全班" else selected_student
        class_info = selected_class_identifier if selected_student == "全班" else selected_class_identifier

        try:
            response = self.call_chatgpt_api(question)
            difficulty = response.get("difficulty", "未知") if response else "未知"
            new_question = response.get("new_question", "无法生成新题目。") if response else "无法生成新题目。"
        except Exception as e:
            difficulty = "错误"
            new_question = str(e)
        finally:
            # 使用自定义事件在主线程中更新UI，并传递额外的参数
            QApplication.instance().postEvent(self, UpdateUIEvent("", self.saveUserQuestionCheckBox.isChecked(),
                                                                  self.saveAIGeneratedCheckBox.isChecked(), question,
                                                                  new_question, difficulty, teacher_name, student_name,
                                                                  class_info))

    def finishLoadingAnimation(self):
        self.loadingGif.stop()
        self.loadingGifLabel.hide()
        self.loadingTextLabel.hide()  # 隐藏文本
        self.imageLabel.hide()  # 隐藏图片

    def customEvent(self, event):
        # 处理自定义事件来更新UI
        if event.type() == UpdateUIEvent.EVENT_TYPE:
            self.finishLoadingAnimation()
            result = f" {event.ai_generated_question}"
            self.resultDisplay.setText(result)
            if event.saveUserQuestion or event.saveAIGenerated:
                self.saveToDatabase(event.user_question if event.saveUserQuestion else None,
                                    event.ai_generated_question if event.saveAIGenerated else None,
                                    event.difficulty_level, event.teacher_name, event.student_name, event.class_info)

    def saveToDatabase(self, user_question, ai_generated_question, difficulty_level, teacher_name, student_name,
                       class_info):
        self.teacher_name = self.username
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                sql = "INSERT INTO ai_homework (user_question, ai_generated_question, difficulty_level, name, stuname, class) VALUES (%s, %s, %s, %s, %s, %s)"
                cursor.execute(sql, (
                user_question, ai_generated_question, difficulty_level, teacher_name, student_name, class_info))
                connection.commit()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存到数据库时发生错误: {e}")
        finally:
            connection.close()





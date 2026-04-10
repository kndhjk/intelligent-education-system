import sys
import threading

import openai
import pymysql
from PyQt5.QtGui import QMovie
from PyQt5.QtWidgets import QApplication, QDialog, QVBoxLayout, QLabel, QTextEdit, QHBoxLayout, QPushButton, QCheckBox, \
    QMessageBox
from PyQt5.QtCore import QPropertyAnimation, QRect, Qt, QEvent


class UpdateUIEvent(QEvent):
    EVENT_TYPE = QEvent.Type(QEvent.registerEventType())

    def __init__(self, result, saveUserQuestion, saveAIGenerated, user_question, ai_generated_question, difficulty_level):
        super().__init__(UpdateUIEvent.EVENT_TYPE)
        self.result = result
        self.saveUserQuestion = saveUserQuestion
        self.saveAIGenerated = saveAIGenerated
        self.user_question = user_question
        self.ai_generated_question = ai_generated_question
        self.difficulty_level = difficulty_level
class AnimatedDialog(QDialog):
    def __init__(self, start_x, start_y, parent=None):
        super().__init__(parent, Qt.WindowCloseButtonHint | Qt.WindowTitleHint)
        self.setModal(False)
        # 设置对话框出现的起始位置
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
        # 创建一个QLabel用于显示GIF动画
        self.loadingGifLabel = QLabel(self)
        self.loadingGifLabel.setGeometry(300, 110, 150, 150)  # 设置GIF的位置和大小
        self.loadingGif = QMovie("C:/Users/kndhjk/PycharmProjects/graduatedDesign/teacher_module/Spinner-1s-74px.gif")
        self.loadingGifLabel.setMovie(self.loadingGif)
        self.loadingGifLabel.hide()  # 初始时隐藏GIF

        self.resultDisplay = QTextEdit(self)
        self.resultDisplay.setPlaceholderText("题目难度评级和生成的题目将显示在这里...")
        self.resultDisplay.setReadOnly(True)
        layout.addWidget(self.resultDisplay)

        buttonLayout = QHBoxLayout()
        self.generateButton = QPushButton("生成题目", self)
        self.generateButton.clicked.connect(self.onGenerateButtonClicked)

        buttonLayout.addWidget(self.generateButton)
        layout.addLayout(buttonLayout)

        self.setLayout(layout)

    def onGenerateButtonClicked(self):
        self.startLoadingAnimation()
        self.generateQuestion()


    def startLoadingAnimation(self):
        self.loadingGif.start()
        self.loadingGifLabel.show()

    def start_animation(self):
        # self.loadingGif.start()
        # self.loadingGifLabel.show()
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
            # 初始化OpenAI
            openai.api_key = 'YOUR_OPENAI_API_KEY_HERE'

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system",
                     "content": "AI助教，您的任务是分析用户提供的题目，首先给出该题目的难度评级并给出大致参考答案，然后基于该难度生成一个全新的类似难度的题目，并给出大致参考答案。你的回答只能是‘题目难度评级’：‘’，‘该题目参考答案’：‘’，‘生成的类似难度的新题目’：‘’，‘新生成的题目的参考答案’：‘’"},
                    {"role": "user", "content": question},
                ]
            )

            # 确保 response.choices 包含元素
            if response.choices and len(response.choices) > 0:
                first_choice = response.choices[0]
                # 确保 first_choice 包含 'message' 和 'content'
                if 'message' in first_choice and 'content' in first_choice['message']:
                    content = first_choice['message']['content'].strip()
                    # 进一步的处理逻辑...
                    return {"difficulty": "示例难度", "new_question": content}
                else:
                    print("响应的结构不包含预期的 'message' 或 'content' 键。")
            else:
                print("响应的 choices 是空的。")
        except Exception as e:
            print(f"与ChatGPT API交互时发生错误: {e}")

        return None

    def parse_ai_response(self, content):
        # 这里是一个简单的示例解析函数，根据实际情况调整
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
        try:
            response = self.call_chatgpt_api(question)
            if response:
                difficulty = response.get("difficulty", "未知")
                new_question = response.get("new_question", "无法生成新题目。")
                result = f"题目难度评级：{difficulty}\n生成的题目：{new_question}"
                self.resultDisplay.setText(result)
                # 检查是否需要将数据保存到数据库
                if self.saveUserQuestionCheckBox.isChecked() or self.saveAIGeneratedCheckBox.isChecked():
                    self.saveToDatabase(question if self.saveUserQuestionCheckBox.isChecked() else None,
                                        new_question if self.saveAIGeneratedCheckBox.isChecked() else None,
                                        difficulty)
            else:
                QMessageBox.warning(self, "警告", "无法从AI获取响应。")
        except Exception as e:
            result = f"与ChatGPT API交互时发生错误: {str(e)}"
        finally:
            # 使用自定义事件在主线程中更新UI
            QApplication.instance().postEvent(self, UpdateUIEvent(result, self.saveUserQuestionCheckBox.isChecked(),
                                                                  self.saveAIGeneratedCheckBox.isChecked(), question,
                                                                  response.get('new_question', '无法生成新题目。'),
                                                                  response.get('difficulty', '未知')))
    def finishLoadingAnimation(self):
        self.loadingGif.stop()
        self.loadingGifLabel.hide()

    def customEvent(self, event):
        # 处理自定义事件来更新UI
        if event.type() == UpdateUIEvent.EVENT_TYPE:
            self.finishLoadingAnimation()
            result = event.result
            self.resultDisplay.setText(f"题目难度评级：{result['difficulty']}\n生成的题目：{result['new_question']}")
            if event.saveUserQuestion or event.saveAIGenerated:
                self.saveToDatabase(event.user_question if event.saveUserQuestion else None,
                                    event.ai_generated_question if event.saveAIGenerated else None,
                                    event.difficulty_level)
    def saveToDatabase(self, user_question, ai_generated_question, difficulty_level):
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                sql = "INSERT INTO ai_homework (user_question, ai_generated_question, difficulty_level) VALUES (%s, %s, %s)"
                cursor.execute(sql, (user_question, ai_generated_question, difficulty_level))
                connection.commit()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存到数据库时发生错误: {e}")
        finally:
            connection.close()

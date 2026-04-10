import sys

import pymysql
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

class CorrectionDialog(QDialog):
    def connect_to_database(self):
        return pymysql.connect(host='localhost',
                               user='root',
                               password='mmmmmm',
                               database='test',
                               charset='utf8mb4',
                               cursorclass=pymysql.cursors.DictCursor)
    def __init__(self, question, answer, start_x, start_y, answer_id, parent=None):
        super().__init__(parent)
        self.setGeometry(start_x, start_y, 600, 400)  # 初始位置和尺
        self.answer_id = answer_id  # 保存 answer_id
        self.start_x = start_x
        self.start_y = start_y
        self.setWindowTitle("批改详情")
        self.init_ui(question, answer)
        self.start_animation(start_x, start_y)  # 使用传入的位置参数开始动画

    def init_ui(self, question, answer):
        layout = QVBoxLayout(self)

        # 问题详情展示区域
        self.questionDisplay = QTextEdit()
        self.questionDisplay.setText(question)
        self.questionDisplay.setReadOnly(True)
        layout.addWidget(QLabel("问题详情："))
        layout.addWidget(self.questionDisplay)

        # 学生答案展示区域
        self.answerDisplay = QTextEdit()
        self.answerDisplay.setText(answer)
        self.answerDisplay.setReadOnly(True)
        layout.addWidget(QLabel("学生答案："))
        layout.addWidget(self.answerDisplay)

        # 批改方式选择区域
        self.correctionMethodLabel = QLabel("批改方式：")
        layout.addWidget(self.correctionMethodLabel)

        self.correctionMethodCombo = QComboBox()
        self.correctionMethodCombo.addItems(["选择批改方式", "正确", "部分正确", "错误", "其他"])
        layout.addWidget(self.correctionMethodCombo)

        # 批改意见输入区域
        self.correctionCommentLabel = QLabel("批改意见：")
        layout.addWidget(self.correctionCommentLabel)

        self.correctionCommentInput = QTextEdit()
        layout.addWidget(self.correctionCommentInput)

        # # 操作按钮区域
        # buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        # buttonBox.accepted.connect(self.accept)
        # buttonBox.rejected.connect(self.reject)

        # 保存批改结果按钮
        self.saveCorrectionButton = QPushButton("保存批改结果")
        layout.addWidget(self.saveCorrectionButton)
        self.saveCorrectionButton.clicked.connect(self.saveCorrection)

    def saveCorrection(self):
        correctionMethod = self.correctionMethodCombo.currentText()
        correctionComment = self.correctionCommentInput.toPlainText()
        # 判断批改方式是否为"选择批改方式"，如果是，则提示用户选择一个批改方式
        if correctionMethod == "选择批改方式":
            QMessageBox.warning(self, "警告", "请选择一个批改方式。")
            return

        # 拼接批改方式和批改意见
        combinedComment = f"{correctionMethod}: {correctionComment}"

        # 假设 answer_id 是当前正在批改的答案ID
     # 需要你根据实际逻辑设置这个值

        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 更新批改意见和批改时间
                sql = "UPDATE student_answers SET correction_comment=%s, correction_timestamp=NOW() WHERE id=%s"
                cursor.execute(sql, (combinedComment, self.answer_id))
                connection.commit()
                QMessageBox.information(self, "成功", "批改结果已保存。")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存批改结果时出错: {e}")
        finally:
            connection.close()

    def start_animation(self, start_x, start_y):
        screen_rect = QApplication.desktop().screenGeometry()
        end_x = (screen_rect.width() - self.width()) // 2
        end_y = (screen_rect.height() - self.height()) // 2
        end_rect = QRect(end_x, end_y, self.width(), self.height())

        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(500)
        self.animation.setStartValue(QRect(start_x, start_y, self.width() // 2, self.height() // 2))
        self.animation.setEndValue(end_rect)
        self.animation.start()

    def closeEvent(self, event):
        # 忽略事件默认的关闭行为
        event.ignore()
        # 开始关闭动画
        self.start_closing_animation()

    def start_closing_animation(self):
        # 使用打开动画的起始位置和尺寸来设置关闭动画
        end_rect = QRect(self.start_x, self.start_y, 0, 0)
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(500)
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(end_rect)
        self.animation.finished.connect(self.realClose)

        self.animation.start()

    def realClose(self):
        self.accept()  # 对于QDialog，使用accept()来确保正确关闭并返回

class setupContextMenu(QDialog):
    def connect_to_database(self):
        return pymysql.connect(host='localhost',
                               user='root',
                               password='mmmmmm',
                               database='test',
                               charset='utf8mb4',
                               cursorclass=pymysql.cursors.DictCursor)

    def __init__(self, start_x, start_y, username, parent=None):
        super().__init__(parent, Qt.WindowCloseButtonHint | Qt.WindowTitleHint)
        self.username = username  # 将用户名保存为实例变量
        self.setModal(False)
        self.start_x = start_x - 160
        self.start_y = start_y - 100
        self.init_ui()

    def init_ui(self):
        self.dialog_width = 800
        self.dialog_height = 600
        self.setGeometry(self.start_x, self.start_y, self.dialog_width, self.dialog_height)
        self.setWindowTitle("批改作业！！！")

        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)

        self.treeWidget = QTreeWidget()
        self.treeWidget.setHeaderLabels(["学生ID", "题目简述", "提交时间", "操作"])
        self.treeWidget.setFont(QFont('Arial', 10))
        layout.addWidget(self.treeWidget)

        # 调整列宽
        self.treeWidget.setColumnWidth(0, 100)
        self.treeWidget.setColumnWidth(1, 200)
        self.treeWidget.setColumnWidth(2, 150)
        # 第四列的宽度将通过按钮大小自动调整

        self.loadData()
        self.setLayout(layout)

    def loadData(self):
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                sql = """
                                 SELECT sa.id AS answer_id, sa.student_id, sa.question_id, ah.user_question, ah.ai_generated_question, sa.answer, sa.timestamp
FROM student_answers sa
JOIN ai_homework ah ON sa.question_id = ah.id
WHERE sa.correction_comment IS NULL
ORDER BY sa.student_id, sa.timestamp

                               """
                cursor.execute(sql)
                results = cursor.fetchall()

                student_items = {}
                for row in results:
                    student_id = row['student_id']
                    answer_id = row['answer_id']  # 获取回答ID
                    question_id = row['question_id']  # 获取问题ID
                    question_summary = f"{row['user_question']} / {row['ai_generated_question']}"
                    timestamp = row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')

                    if student_id not in student_items:
                        student_item = QTreeWidgetItem(self.treeWidget)
                        student_item.setText(0, student_id)
                        student_item.setExpanded(True)
                        student_items[student_id] = student_item
                    else:
                        student_item = student_items[student_id]

                    child_item = QTreeWidgetItem(student_item)
                    child_item.setText(1, question_summary)
                    child_item.setText(2, timestamp)

                    btn = QPushButton("查看详情")
                    btn.clicked.connect(lambda _,  aid=answer_id,sid=student_id, qid=question_id: self.showDetails(aid,sid, qid))
                    self.treeWidget.setItemWidget(child_item, 3, btn)
        except Exception as e:
            print(f"加载数据时出错: {e}")
        finally:
            connection.close()

    def showDetails(self,answer_id, student_id, question_id):
        # student_id = student_id[:8]
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 查询学生的答案
                sql_answer = "SELECT answer FROM student_answers WHERE id=%s"
                cursor.execute(sql_answer, (answer_id,))
                answer_result = cursor.fetchone()
                print(answer_result)

                # 查询问题详情
                sql_question = "SELECT user_question, ai_generated_question FROM ai_homework WHERE id=%s"
                cursor.execute(sql_question, (question_id,))
                question_result = cursor.fetchone()
                print(question_result)

                if answer_result and question_result:
                    answer = answer_result['answer']
                    question = f"{question_result['user_question']} / {question_result['ai_generated_question']}"
                    start_x, start_y = self.geometry().x(), self.geometry().y()
                    dialog = CorrectionDialog(question, answer, start_x, start_y, answer_id, self)
                    dialog.exec_()
                else:
                    print("未找到对应的答案或问题详情")
        except Exception as e:
            print(f"查询详情时出错: {e}")
        finally:
            connection.close()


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

if __name__ == '__main__':
    app = QApplication(sys.argv)
    dialog = setupContextMenu()
    dialog.show()
    sys.exit(app.exec_())

import base64

from PyQt5.QtGui import QIcon, QColor, QFont
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton, QTabWidget, QMenu, QAction, \
    QMessageBox, QApplication, QDialog, QHBoxLayout, QComboBox
from PyQt5.QtCore import QDateTime, QSize
import sys
import pymysql
import pymysql.cursors
from graduatedDesign.student_module.homework_management import HomeworkManagement


def create_db_connection():
    return pymysql.connect(host='localhost',
                           user='root',
                           password='mmmmmm',
                           database='test',
                           charset='utf8mb4',)

def create_db_connection1():
    return pymysql.connect(host='localhost',
                           user='root',
                           password='mmmmmm',
                           database='test',
                           charset='utf8mb4',
                           cursorclass=pymysql.cursors.DictCursor)


class CommunicationCenter(QWidget):
    def __init__(self, student_id):
        super().__init__()
        self.student_id = student_id
        self.stuid = student_id  # Define stuid before calling initUI()
        self.nickname = self.getStudentNickname(self.student_id)  # Define nickname before calling initUI()
        self.initUI()  # Now initUI can use self.stuid and self.nickname
        self.loadChatHistory()
        self.chatHistory.setToolTip("将鼠标移动到界面边缘右键查看更多功能")
        print('communication_center的student_id', self.student_id)
        print(self.nickname)


    def onTabChanged(self, index):
        if index == 0:  # 交流区是第一个标签
            self.loadChatHistory()

    def initUI(self):
        self.groupComboBox = None
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self.chatTab = QWidget()
        self.teacherCommentsTab = QWidget()
        self.homeworkTab = QWidget()

        self.tabs.addTab(self.chatTab, "交流区")
        self.tabs.currentChanged.connect(self.onTabChanged)

        self.tabs.addTab(self.teacherCommentsTab, "教师评语")
        self.tabs.addTab(self.homeworkTab, "作业管理")
        self.initHomeworkTab()

        # 交流区界面设置
        self.chatLayout = QVBoxLayout(self.chatTab)
        self.chatHistory = QTextEdit()
        self.chatHistory.setReadOnly(True)
        self.chatInput = QLineEdit()
        self.chatSendButton = QPushButton("发送")
        self.chatSendButton.clicked.connect(self.sendChatMessage)
        self.chatLayout.addWidget(self.chatHistory)
        self.chatLayout.addWidget(self.chatInput)
        self.chatLayout.addWidget(self.chatSendButton)

        # 教师评语界面设置
        self.teacherCommentsLayout = QVBoxLayout(self.teacherCommentsTab)

        # 创建磁贴的水平布局并添加到教师评语布局中
        tilesLayout = QHBoxLayout()
        self.oneToOneGroupButton = QPushButton("单组")
        self.oneToOneGroupButton.setToolTip("点击查看一对一聊天组")
        self.oneToOneGroupButton.setIcon(
            QIcon('./teacher_module/onetoone.png'))  # 设置图标路径
        self.oneToOneGroupButton.setIconSize(QSize(32, 32))  # 设置图标大小
        self.oneToOneGroupButton.clicked.connect(self.showOneToOneGroupOptions)
        tilesLayout.addWidget(self.oneToOneGroupButton)

        self.groupButton = QPushButton("群组")
        self.groupButton.setToolTip("点击查看多对一聊天组")
        self.groupButton.setIcon(
            QIcon('./teacher_module/groupchat.png'))  # 设置图标路径
        self.groupButton.setIconSize(QSize(32, 32))  # 设置图标大小
        self.groupButton.clicked.connect(self.loadGroup)
        tilesLayout.addWidget(self.groupButton)

        # 先添加磁贴布局
        self.teacherCommentsLayout.addLayout(tilesLayout)

        # 再添加教师评语文本框
        self.teacherComments = QTextEdit()
        self.teacherComments.setReadOnly(True)
        self.teacherCommentsLayout.addWidget(self.teacherComments)

        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def initHomeworkTab(self):
        # 创建 HomeworkManagement 实例时传入 student_id 和 nickname
        self.homeworkManagement = HomeworkManagement(self.stuid, self.nickname)
        print(self.nickname)
        layout = QVBoxLayout(self.homeworkTab)
        layout.addWidget(self.homeworkManagement)
        self.homeworkTab.setLayout(layout)

    def showOneToOneGroupOptions(self):
        # 如果已经存在下拉框，先移除
        if self.groupComboBox is not None:
            self.teacherCommentsLayout.removeWidget(self.groupComboBox)
            self.groupComboBox.deleteLater()
            self.groupComboBox = None

        # 创建新的下拉框并加载一对一聊天组
        self.groupComboBox = QComboBox()
        self.groupComboBox.currentIndexChanged.connect(self.loadSelectedGroupChat)
        self.teacherCommentsLayout.insertWidget(1, self.groupComboBox)  # 将下拉框插入到布局中

        # 加载一对一聊天组到下拉框
        self.loadOneToOneGroup()

    def loadOneToOneGroup(self):
        self.groupComboBox.clear()
        connection = create_db_connection1()
        try:
            with connection.cursor() as cursor:
                sql = "SELECT DISTINCT chat_name FROM newchat WHERE student_stuid = %s AND group_type = 'one-to-one'"
                cursor.execute(sql, (self.stuid,))
                for row in cursor.fetchall():
                    self.groupComboBox.addItem(row['chat_name'])
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载聊天组时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def loadSelectedGroupChat(self):
        chat_name = self.groupComboBox.currentText()
        self.teacherComments.clear()  # 清空教师评语的 QTextEdit 控件
        connection = create_db_connection1()
        try:
            with connection.cursor() as cursor:
                sql = "SELECT message, message_image, sender_type FROM student_chat_messages WHERE chat_name = %s AND stuid = %s"
                cursor.execute(sql, (chat_name, self.stuid))
                for row in cursor.fetchall():
                    message = row['message']
                    image_data = row['message_image']
                    sender_type = str(row['sender_type']) if row['sender_type'] else '我'
                    message_prefix = f"{sender_type}: "

                    if message:
                        # 显示文本消息
                        self.appendMessageToChatHistory(message_prefix + message, is_teacher=bool(row['sender_type']),
                                                        target_display=self.teacherComments)

                    if image_data:
                        # 显示图片消息
                        image_base64 = base64.b64encode(image_data).decode('utf-8')
                        image_html = f'<img src="data:image/png;base64,{image_base64}" width="200" />'
                        self.appendMessageToChatHistory(message_prefix + image_html,
                                                        is_teacher=bool(row['sender_type']),
                                                        target_display=self.teacherComments, is_image=True)
        except Exception as e:
            # QMessageBox.critical(self, "错误", f"加载聊天记录时发生错误: {e}")
            print("不影响运行的错误")
        finally:
            if connection:
                connection.close()

    def appendMessageToChatHistory(self, message, is_teacher=False, target_display=None, is_image=False,
                                   image_data=None):
        if target_display is None:
            target_display = self.teacherComments  # 默认使用教师评语 QTextEdit

        # 定义消息前缀，这将用于图片消息的发送者名称显示
        prefix = "<b><span style='color:red;'>教师</span></b> " if is_teacher else "<b><span style='color:skyblue;'>祖国的花朵==></span></b>"

        # 插入消息到显示区
        if is_image and image_data:
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            image_html = f"{prefix}<img src='data:image/png;base64,{image_base64}' width='200' />"
            target_display.insertHtml(image_html)  # 使用insertHtml来插入带有格式的文本和图片
        else:
            if is_teacher:
                # 对于文本消息，如果是教师发送，使用红色加粗的样式
                target_display.setTextColor(QColor('red'))
                target_display.setFontWeight(QFont.Bold)
                target_display.setFontPointSize(12)
            else:
                target_display.setTextColor(QColor('black'))
                target_display.setFontWeight(QFont.Normal)
                target_display.setFontPointSize(10)
            target_display.append(prefix + message)  # 对文本消息添加前缀

        # 恢复默认文本样式，以便后续消息正常显示
        target_display.setTextColor(QColor('black'))
        target_display.setFontWeight(QFont.Normal)
        target_display.setFontPointSize(10)

    def loadGroup(self):
        # 实现加载群组聊天记录的逻辑
        pass
    def contextMenuEvent(self, event):
        self.menu = QMenu(self)
        self.historyAction = QAction("历史记录", self)
        self.teacherCommentsAction = QAction("教师评语", self)
        self.menu.addAction(self.historyAction)
        self.menu.addAction(self.teacherCommentsAction)

        # 连接菜单动作
        self.historyAction.triggered.connect(self.showHistory)
        self.teacherCommentsAction.triggered.connect(self.showTeacherComments)

        # 显示菜单
        self.menu.exec_(event.globalPos())

    def getStudentNickname(self, student_id):
        # 连接到数据库
        db = pymysql.connect(host='localhost', user='root', password='mmmmmm',database='test')
        try:
            with db.cursor() as cursor:
                # 执行 SQL 查询
                cursor.execute("SELECT nickname FROM stuinfo WHERE stuid = %s", (student_id,))
                result = cursor.fetchone()
                return result[0] if result else "未知用户"
        except pymysql.MySQLError as e:
            print(f"数据库错误: {e}")
            return "未知用户"
        finally:
            db.close()

    def sendChatMessage(self):
        message = self.chatInput.text().strip()
        if message:
            current_time = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss")
            formatted_message = f"[{current_time}] {self.nickname}: {message}"
            self.chatHistory.append(formatted_message)
            self.saveMessageToDatabase(message, current_time,self.nickname,self.stuid)
            self.chatInput.clear()
            # 这里可以添加代码将消息保存到数据库

    def saveMessageToDatabase(self, message, timestamp,nickname,stuid):
        try:
            db = create_db_connection()
            with db.cursor() as cursor:
                sql = "INSERT INTO chat_messages (message, timestamp,nickname,stuid) VALUES (%s, %s,%s,%s)"
                cursor.execute(sql, (message, timestamp,nickname,stuid))
                db.commit()
        except pymysql.MySQLError as e:
            print(f"Error saving message to database: {e}")
        finally:
            db.close()

    def showHistory(self):
        # 显示历史记录
        self.historyDialog = HistoryDialog()
        self.historyDialog.show()

    def loadChatHistory(self):
        try:
            db = create_db_connection()
            with db.cursor() as cursor:
                # 确保查询包括 tid 字段
                sql = "SELECT message, timestamp, nickname, tid FROM chat_messages ORDER BY timestamp ASC"
                cursor.execute(sql)
                self.chatHistory.clear()  # 先清空现有聊天记录
                for row in cursor.fetchall():
                    message = row[0]  # message 对应元组中的第一个元素
                    timestamp = row[1]  # timestamp 对应元组中的第二个元素
                    nickname = row[2]  # nickname 对应元组中的第三个元素
                    tid = row[3]  # tid 对应元组中的第四个元素

                    # 根据是否有 tid 来决定消息的显示样式
                    if tid:
                        # 教师消息
                        formatted_message = f"[{timestamp}] <b><span style='color: red;'>【教师】</span>{nickname}</b>: {message}"
                    else:
                        # 学生消息
                        formatted_message = f"[{timestamp}] {nickname}: {message}"

                    self.chatHistory.append(formatted_message)

                # 滚动到最底部
                self.chatHistory.verticalScrollBar().setValue(self.chatHistory.verticalScrollBar().maximum())
        except Exception as e:
            print(f"Error loading chat history from database: {e}")
        finally:
            if db and db.open:
                db.close()

    def showTeacherComments(self):
        # 显示教师评语
        QMessageBox.information(self, "教师评语", "这里可以显示教师的评语。")



class HistoryDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("历史记录")
        self.resize(600, 400)

        # 布局
        layout = QVBoxLayout(self)

        # 搜索框
        self.searchInput = QLineEdit()
        self.searchInput.setPlaceholderText("搜索关键词...")
        self.searchButton = QPushButton("搜索")
        self.searchButton.clicked.connect(self.performSearch)

        # 历史记录显示
        self.historyDisplay = QTextEdit()
        self.historyDisplay.setReadOnly(True)

        # 布局设置
        layout.addWidget(self.searchInput)
        layout.addWidget(self.searchButton)
        layout.addWidget(self.historyDisplay)

        # 加载历史记录
        self.loadHistory()

    def loadHistory(self):
        # 加载并显示历史记录的逻辑
        try:
            db = create_db_connection()
            with db.cursor() as cursor:
                cursor.execute("SELECT message, timestamp,nickname FROM chat_messages ORDER BY timestamp ASC")
                for message, timestamp,nickname in cursor.fetchall():
                    formatted_message = f"[{timestamp}] {nickname}: {message}"
                    self.historyDisplay.append(formatted_message)
        except pymysql.MySQLError as e:
            print(f"Error loading history from database: {e}")
        finally:
            db.close()
        pass

    def performSearch(self):
        search_query = self.searchInput.text().strip()
        if not search_query:
            self.loadHistory()
            return

        # 构建模糊搜索的 SQL 查询
        search_query = f"%{search_query}%"
        try:
            db = create_db_connection()
            with db.cursor() as cursor:
                # 注意：为了防止 SQL 注入，使用参数化查询
                cursor.execute(
                    "SELECT message, timestamp, nickname, stuid FROM chat_messages WHERE message LIKE %s OR nickname LIKE %s OR stuid LIKE %s ORDER BY timestamp ASC",
                    (search_query, search_query, search_query))
                self.historyDisplay.clear()  # 清除当前的显示内容
                for message, timestamp, nickname, stuid in cursor.fetchall():
                    formatted_message = f"[{timestamp}] {nickname} ({stuid}): {message}"
                    self.historyDisplay.append(formatted_message)
        except pymysql.MySQLError as e:
            print(f"Error searching in chat history: {e}")
        finally:
            db.close()

# 测试代码
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CommunicationCenter()
    ex.show()
    sys.exit(app.exec_())

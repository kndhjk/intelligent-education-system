from PyQt5.QtWidgets import *
import pymysql

class NewChatDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("新建聊天")
        self.layout = QVBoxLayout(self)

        # 聊天名称输入
        self.chatNameEdit = QLineEdit(self)
        self.layout.addWidget(QLabel("聊天名称:"))
        self.layout.addWidget(self.chatNameEdit)

        # 学生筛选输入
        self.studentFilterEdit = QLineEdit(self)
        self.layout.addWidget(QLabel("筛选学生(stuid或姓名):"))
        self.layout.addWidget(self.studentFilterEdit)
        self.studentFilterEdit.textChanged.connect(self.filterStudents)

        # 学生列表
        self.studentList = QListWidget(self)
        self.layout.addWidget(self.studentList)
        self.populateStudents()  # 填充学生列表

        # 确认按钮
        self.buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel, self)
        self.layout.addWidget(self.buttonBox)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

    def connect_to_database(self):
        return pymysql.connect(host='localhost', user='root',password='mmmmmm', db='test', charset='utf8mb4', cursorclass=pymysql.cursors.DictCursor)

    def populateStudents(self):
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 执行 SQL 查询以获取所有学生的 stuid 和 nickname
                cursor.execute("SELECT stuid, nickname FROM stuinfo")
                self.studentList.clear()  # 清空列表
                for row in cursor.fetchall():
                    displayText = f"{row['nickname']} ({row['stuid']})"
                    self.studentList.addItem(displayText)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"从数据库获取学生列表时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def filterStudents(self, text):
        self.studentList.clear()
        if not text.strip():
            # 如果没有输入文本，重新加载所有学生
            self.populateStudents()
            return

        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 使用 LIKE 操作符来实现模糊匹配
                sql = "SELECT stuid, nickname FROM stuinfo WHERE nickname LIKE %s OR stuid LIKE %s"
                search_pattern = f"%{text}%"
                cursor.execute(sql, (search_pattern, search_pattern))
                for row in cursor.fetchall():
                    displayText = f"{row['nickname']} ({row['stuid']})"
                    self.studentList.addItem(displayText)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"筛选学生时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def getChatName(self):
        return self.chatNameEdit.text()

    def getSelectedStudent(self):
        currentItem = self.studentList.currentItem()
        if currentItem:
            # 从列表项文本中提取stuid
            return currentItem.text().split("(")[-1].strip(")")
        return None

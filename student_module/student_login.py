import sys
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox, QApplication, QHBoxLayout
from PyQt5.QtGui import QFont, QPixmap, QIcon
from PyQt5.QtCore import *
from graduatedDesign.student_module.student_info import StudentInfo
import pymysql

class StudentLogin(QWidget):
    loginSuccessful = pyqtSignal()
    def __init__(self):
        super().__init__()
        self.initUI()
        self.student_id = None  # 添加一个成员变量来存储 student_id

    def initUI(self):
        self.setGeometry(300, 300, 300, 200)
        self.setWindowTitle('学生登录')
        self.setWindowIcon(QIcon('./logins.png'))  # 设置窗口图标

        # 创建布局
        layout = QVBoxLayout()

        # 标题
        title = QLabel('学生登录')
        title.setFont(QFont('Arial', 20))
        title.setAlignment(Qt.AlignCenter)

        # 用户名输入区域
        usernameLayout = QHBoxLayout()
        usernameIcon = QLabel()
        usernameIcon.setPixmap(QPixmap('./logins.png').scaled(24, 24))
        self.usernameInput = QLineEdit()
        self.usernameInput.setPlaceholderText('请输入用户名')
        usernameLayout.addWidget(usernameIcon)
        usernameLayout.addWidget(self.usernameInput)

        # 密码输入区域
        passwordLayout = QHBoxLayout()
        passwordIcon = QLabel()
        passwordIcon.setPixmap(QPixmap('./PASDD.png').scaled(24, 24))
        self.passwordInput = QLineEdit()
        self.passwordInput.setEchoMode(QLineEdit.Password)
        self.passwordInput.setPlaceholderText('请输入密码')
        passwordLayout.addWidget(passwordIcon)
        passwordLayout.addWidget(self.passwordInput)

        # 登录按钮
        self.loginButton = QPushButton('登录')
        self.loginButton.setFont(QFont('Arial', 12))
        self.loginButton.clicked.connect(self.checkCredentials)

        # 添加控件到布局
        layout.addWidget(title)
        layout.addLayout(usernameLayout)
        layout.addLayout(passwordLayout)
        layout.addWidget(self.loginButton)

        # 设置主布局
        self.setLayout(layout)

    def checkCredentials(self):
        username = self.usernameInput.text()
        password = self.passwordInput.text()

        try:
            # 尝试数据库连接和验证
            db = pymysql.connect(host='localhost', user='root', password='mmmmmm',database='test')
            cursor = db.cursor()
            query = "SELECT * FROM students WHERE stuid = %s AND password = %s"
            cursor.execute(query, (username, password))
            result = cursor.fetchone()

            if result:
                QMessageBox.information(self, '登录成功', '登录成功！')
                # 登录成功后的操作
                self.infoWindow = StudentInfo(username)  # 创建 StudentInfo 窗口
                self.infoWindow.show()  # 显示 StudentInfo 窗口
                self.student_id = username
                # print(student_id)
                # 假设登录验证成功

                self.loginSuccessful.emit()

                self.close()  # 关闭当前登录窗口
            else:
                QMessageBox.warning(self, '登录失败', '用户名或密码不正确！')

            db.close()

        except pymysql.Error as e:
            QMessageBox.warning(self, '数据库错误', str(e))
        except Exception as e:
            QMessageBox.warning(self, '错误', '发生了一个错误：' + str(e))

    def getStudentId(self):
        return self.student_id
# 测试代码
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = StudentLogin()
    ex.show()
    sys.exit(app.exec_())

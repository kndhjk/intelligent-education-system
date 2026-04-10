from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import pymysql
import subprocess
from graduatedDesign.db import FaceRecognitionApp
import cv2
import face_recognition
from graduatedDesign.teacher_module.communicationcenter_teacher import TeacherCommunicationCenter
class TeacherLogin(QWidget):
    loginSuccessful = pyqtSignal()  # 定义信号，传递字符串参数


    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()

    def initUI(self):
        self.setGeometry(300, 300, 350, 220)  # 调整窗口大小
        self.setWindowTitle('教师登录')

        mainLayout = QVBoxLayout()

        # 用户名行
        usernameLayout = QHBoxLayout()
        usernameIcon = QLabel()
        usernameIcon.setPixmap(QPixmap('./login.png').scaled(30, 30))  # 调整图标大小和路径
        self.usernameInput = QLineEdit()
        usernameLayout.addWidget(usernameIcon)
        usernameLayout.addWidget(self.usernameInput)

        # 密码行
        passwordLayout = QHBoxLayout()
        passwordIcon = QLabel()
        passwordIcon.setPixmap(QPixmap('./passward.png').scaled(30, 30))  # 调整图标大小和路径
        self.passwordInput = QLineEdit()
        self.passwordInput.setEchoMode(QLineEdit.Password)
        passwordLayout.addWidget(passwordIcon)
        passwordLayout.addWidget(self.passwordInput)

        # 登录按钮
        self.loginButton = QPushButton('登录')
        self.loginButton.clicked.connect(self.checkCredentials)

        # 教师图片区域
        teacherImageLayout = QHBoxLayout()
        teacherImage = QLabel()
        teacherImage.setPixmap(QPixmap('./teacher.png').scaled(200, 210))  # 调整图片大小和路径
        teacherImage.setAlignment(Qt.AlignCenter)  # 图片居中显示
        teacherImageLayout.addWidget(teacherImage)

        # 添加布局
        mainLayout.addLayout(teacherImageLayout)
        mainLayout.addLayout(usernameLayout)
        mainLayout.addLayout(passwordLayout)
        mainLayout.addWidget(self.loginButton)

        self.setLayout(mainLayout)

    def openTeacherCommunicationCenter(self, username):
        # 创建并显示教师通信中心界面
        self.teacherCommCenter = TeacherCommunicationCenter(username)
        self.teacherCommCenter.show()

    def openFaceRecognition(self):
        self.faceRecognitionApp = FaceRecognitionApp()
        self.faceRecognitionApp.loginSuccessful.connect(self.onFaceRecognitionSuccess)  # 连接信号到槽
        self.faceRecognitionApp.show()

    def onFaceRecognitionSuccess(self):
        script_path = "C:/Users/kndhjk/PycharmProjects/graduatedDesign/grade_statistics/src/login.py"
        subprocess.Popen(["pythonw", script_path])
        self.loginSuccessful.emit()
        # self.close()  # 关闭当前窗口

    def openTeacherCommunicationCenter(self, username):
        self.teacherCommCenter = TeacherCommunicationCenter(username)
        self.teacherCommCenter.show()
        self.loginSuccessful.emit()
        self.close()
    def checkCredentials(self):
        username = self.usernameInput.text()
        password = self.passwordInput.text()
        # 检查是否为特殊账号和密码组合
        if username == "admin" and password == "mmmmmm":
            self.openFaceRecognition()
            # # 使用subprocess运行另一个脚本
            # script_path = "C:/Users/kndhjk/PycharmProjects/graduatedDesign/grade_statistics/src/login.py"
            # subprocess.Popen(["pythonw", script_path])
            # self.loginSuccessful.emit()  # 发出登录成功的信号
            # self.close()  # 关闭当前登录窗口
        else:
            try:
                db = pymysql.connect(host='localhost', user='root', passwd='mmmmmm', database='test')  # 确保这里的数据库信息是正确的
                cursor = db.cursor()
                cursor.execute("SELECT * FROM teacher WHERE username=%s AND password=%s", (username, password))
                result = cursor.fetchone()
                if result:
                    QMessageBox.information(self, '登录成功', '教师登录成功！')
                    self.loginSuccessful.emit()  # 发出登录成功的信号
                    self.openTeacherCommunicationCenter(username)  # 打开通信中心窗口
                    self.close()  # 关闭登录窗口
                else:
                    QMessageBox.warning(self, '登录失败', '用户名或密码不正确！')
            except pymysql.MySQLError as e:
                QMessageBox.warning(self, '数据库错误', str(e))
            finally:
                if 'db' in locals():
                    db.close()

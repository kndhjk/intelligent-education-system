import sys
import os
from PyQt5.QtWidgets import *
# 确保从正确的路径导入 StudentLogin
from PyQt5.QtGui import QIcon, QFont, QSurfaceFormat
from PyQt5.QtCore import *

from teacher_module.TeacherLogin import TeacherLogin
from student_module.student_login import StudentLogin
from student_module.student_info import StudentInfo
from student_module.communication_center import CommunicationCenter
# from PyQt5.QtWebEngineWidgets import QWebEngineView
#
# format=QSurfaceFormat()
# format.setDepthBufferSize(24)
# format.setStencilBufferSize(8)
# format.setVersion(3,3)
# format.setProfile(QSurfaceFormat.CoreProfile)
# QSurfaceFormat.setDefaultFormat(format)
class MainApplication(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # 初始化主窗口的属性
        self.setWindowTitle('智能教育评测系统')
        # 加载并设置窗口的图标
        self.setWindowIcon(QIcon('./fuck.png'))
        self.setGeometry(300, 300, 600, 400)
        self.setStyleSheet("background-color: #f7cdbc; color: #f7cdbc;")
        # 初始化 StudentLogin 并设置为中心窗口
        self.studentLogin = StudentLogin()
        self.setCentralWidget(self.studentLogin)


        # 这里可以添加更多的初始化代码（如菜单栏、状态栏等）
        # 菜单栏
        menubar = self.menuBar()
        menubar.setStyleSheet("background-color: #ffffff;")


        fileMenu = menubar.addMenu('文件')
        viewMenu = menubar.addMenu('视图')
        helpMenu = menubar.addMenu('帮助')
        # 创建视图菜单中的动作
        viewStatAct = QAction('查看状态栏', self, checkable=True)
        viewStatAct.setStatusTip('查看状态栏')
        viewStatAct.setChecked(True)
        viewStatAct.triggered.connect(self.toggleMenu)

        # 将动作添加到视图菜单
        viewMenu.addAction(viewStatAct)

        # 创建状态栏
        self.statusBar().showMessage('准备就绪')
        # 切换按钮
        self.switchAction = QAction(QIcon('./switch.png'), '切换', self)  # 在这里创建 switchAction
        self.switchAction.setStatusTip('可以切换教师登录')
        self.switchAction.triggered.connect(self.switchView)

        # 将切换按钮添加到菜单栏
        menubar.addAction(self.switchAction)










        # 创建详情动作
        detailsAction = QAction(QIcon(None), '详情', self)
        detailsAction.triggered.connect(self.openDetails)
        helpMenu.addAction(detailsAction)

        # 工具栏 - 默认隐藏
        self.toolbar = QToolBar("主工具栏")
        self.toolbar.addAction(detailsAction)
        self.toolbar.setVisible(False)  # 默认隐藏工具栏
        self.addToolBar(self.toolbar)











        exitAction = QAction(QIcon(None), '退出', self)
        exitAction.setShortcut('Ctrl+Q')
        exitAction.triggered.connect(qApp.quit)
        fileMenu.addAction(exitAction)

        # 工具栏
        toolbar = QToolBar("主工具栏")
        toolbar.setIconSize(QSize(16, 16))
        self.addToolBar(toolbar)
        # toolbar.addAction(exitAction)

        # 状态栏
        self.statusbar = self.statusBar()
        self.statusbar.showMessage('就绪')

        # 中心窗口
        self.studentLogin = StudentLogin()
        self.setCentralWidget(self.studentLogin)

        # 字体
        font = QFont()
        font.setFamily("Arial")
        font.setPointSize(10)
        self.setFont(font)

        # 风格美化
        self.applyStyleSheet()

        # 这里可以添加更多的初始化代码

        # 连接信号
        self.teacherLogin = TeacherLogin()
        self.teacherLogin.loginSuccessful.connect(self.onTeacherLoginSuccessful)
        self.studentLogin.loginSuccessful.connect(self.showCommunicationCenter)

    def toggleMenu(self, state):
        if state:
            self.statusBar().show()
        else:
            self.statusBar().hide()
    def onTeacherLoginSuccessful(self):
        self.close()
        # 登录成功后的逻辑...
    def contextMenuEvent(self, event):
        # 创建右键菜单
        contextMenu = QMenu(self)
        showToolbarAction = contextMenu.addAction("显示工具栏")
        action = contextMenu.exec_(self.mapToGlobal(event.pos()))

        if action == showToolbarAction:
            self.toolbar.setVisible(True)  # 显示工具栏

    def showStudentLogin(self):
        # 显示学生登录界面
        self.centralWidget = StudentLogin()
        self.setCentralWidget(self.centralWidget)

    def showTeacherLogin(self):
        self.centralWidget = TeacherLogin()
        self.setCentralWidget(self.centralWidget)

    def openDetails(self):
        try:
            self.detailsDialog = QDialog(self)
            self.detailsDialog.setWindowTitle("详情")
            self.detailsDialog.resize(1000, 800)

            webEngineView = QWebEngineView(self.detailsDialog)
            layout = QVBoxLayout(self.detailsDialog)
            layout.addWidget(webEngineView)

            # 加载 HTML 文件
            # 获取当前脚本所在目录的完整路径
            current_dir = os.path.dirname(os.path.realpath(__file__))
            file_path = os.path.join(current_dir, "C:/Users/kndhjk/PycharmProjects/graduatedDesign/index.html")
            webEngineView.load(QUrl.fromLocalFile(file_path))


            self.detailsDialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法打开详情: {e}")

    def showCommunicationCenter(self):
        print('你好')
        self.switchAction.setEnabled(False)  # 禁用动作
        self.switchAction.setIcon(QIcon('./SWITCH1.png'))
        student_id = self.studentLogin.getStudentId()  # 从 StudentLogin 实例获取 student_id
        # print(student_id)
        self.communicationCenter = CommunicationCenter(student_id)
        self.setCentralWidget(self.communicationCenter)

    def switchView(self):
        try:
            # 判断当前是否允许切换
            if self.switchAction.isEnabled():
                # 如果当前显示的是StudentLogin视图
                if isinstance(self.centralWidget(), StudentLogin):
                    # 每次切换都创建一个新的TeacherLogin实例
                    self.teacherLogin = TeacherLogin()
                    self.teacherLogin.loginSuccessful.connect(self.onTeacherLoginSuccessful)
                    # 切换到TeacherLogin视图
                    self.setCentralWidget(self.teacherLogin)
                    self.switchAction.setStatusTip('可切换学生登录')
                else:
                    # 每次切换都创建一个新的StudentLogin实例
                    self.studentLogin = StudentLogin()
                    self.studentLogin.loginSuccessful.connect(self.showCommunicationCenter)
                    # 切换到StudentLogin视图
                    self.setCentralWidget(self.studentLogin)
                    self.switchAction.setStatusTip('可切换教师登录')
            else:
                QMessageBox.information(self, "提示", "切换已被锁定")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"切换视图时发生错误: {e}")

    def applyStyleSheet(self):
        self.setStyleSheet("""
            QMenuBar {
    background-color: #e9ddb6;
    color: #333;
}

    QMenuBar::item {
        background-color: #e9ddb6;
        color: #333;
    }
    
    QMenuBar::item:selected, QMenuBar::item:pressed {
        background: #f0f0f0;
    }
    
    QMenu {
        background-color: #ffffff;
        color: #333;
    }
    
    QMenu::item:selected {
        background-color: #f0f0f0;
        color: #333;
    }
                            
    QMenu::item:disabled {
        color: #aaa;
    }

        """)

    def onLoginSuccessful(self, student_id):
        # 学生登录成功后的处理
        print("你不好")
        self.infoWindow = StudentInfo(student_id)  # 创建 StudentInfo 窗口
        self.infoWindow.show()
        self.communicationCenter = CommunicationCenter(student_id)
        self.setCentralWidget(self.communicationCenter)
        self.switchAction.setEnabled(False)  # 禁用切换按钮
        self.switchAction.setIcon(QIcon('./SWITCH1.png'))  # 更改图标以表示切换已锁定
def main():

    app = QApplication(sys.argv)
    mainApp = MainApplication()
    mainApp.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
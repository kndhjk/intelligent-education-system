import datetime
import subprocess
import sys
import time

import requests

from graduatedDesign.teacher_module.right_click_script import setupContextMenu
import openai
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import Qt, QDate, QSize, QDateTime, QPoint, QTimer, QTime
import os
import base64
import pymysql
from PIL import Image
import pyaudio
import wave
import threading
from graduatedDesign.teacher_module.new_chat_dialog import NewChatDialog
from graduatedDesign.teacher_module.left_click_script import AnimatedDialog
from aip import AipSpeech

# 百度云应用的ID, API Key, Secret Key
APP_ID = 'YOUR_BAIDU_APP_ID'
API_KEY = 'YOUR_BAIDU_API_KEY'
SECRET_KEY = 'YOUR_BAIDU_SECRET_KEY'

client = AipSpeech(APP_ID, API_KEY, SECRET_KEY)
def get_file_content(filePath):
    with open(filePath, 'rb') as fp:
        return fp.read()

class ChatDialog(QDialog):
    def __init__(self, student_stuid, chat_name, username, parent=None):
        super().__init__(parent)
        self.student_stuid = student_stuid
        self.chat_name = chat_name
        self.username = username  # 接收并存储username
        self.setWindowTitle(f"聊天: {chat_name}")
        self.initUI()

    # 其他方法...

    def initUI(self):
        layout = QVBoxLayout(self)

        self.chatHistory = QTextEdit()
        self.chatHistory.setReadOnly(True)
        layout.addWidget(self.chatHistory)

        self.messageInput = QLineEdit()
        layout.addWidget(self.messageInput)

        sendButton = QPushButton("发送")
        sendButton.clicked.connect(self.sendMessage)
        layout.addWidget(sendButton)
        sendImageButton = QPushButton("发送图片")
        sendImageButton.clicked.connect(self.sendImage)
        layout.addWidget(sendImageButton)

    def connect_to_database(self):
        return pymysql.connect(host='localhost',
                               user='root',
                               password='mmmmmm',
                               database='test',
                               charset='utf8mb4',
                               cursorclass=pymysql.cursors.DictCursor)

    def sendImage(self):
        filename, _ = QFileDialog.getOpenFileName(self, "选择图片", "", "图片文件 (*.jpg *.jpeg *.png)")
        if filename:
            try:
                with open(filename, 'rb') as file:
                    image_data = file.read()
                # 将图片数据转换为Base64编码
                image_base64 = base64.b64encode(image_data).decode('utf-8')
                # 构造HTML内容，将Base64编码的图片数据嵌入到<img>标签中
                image_html = f'<img src="data:image/png;base64,{image_base64}" width="200">'
                self.chatHistory.append(image_html)

                # 存储消息到数据库
                self.storeMessage(self.student_stuid, self.chat_name, None, image_data)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"发送图片时发生错误: {e}")

    def sendMessage(self):
        message_text = self.messageInput.text().strip()
        if message_text:
            # 这里添加将文本消息发送到数据库的代码
            self.storeMessage(self.student_stuid, self.chat_name, message_text, None)
            self.chatHistory.append(f"我: {message_text}")
            self.messageInput.clear()

    def storeMessage(self, student_stuid, chat_name, message_text, image_data):
        # 连接到数据库
        connection = None
        sender_type=self.username
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO student_chat_messages (stuid, chat_name, message, message_image, sender_type)
                VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (student_stuid, chat_name, message_text, image_data, sender_type))
            connection.commit()
        except Exception as e:
            # 打印异常信息，便于调试
            print(f"保存消息时发生错误: {e}")
            # 或者使用QMessageBox显示错误信息
            QMessageBox.critical(self, "错误", f"保存消息时发生错误: {e}")
        finally:
            if connection is not None:
                connection.close()


class TeacherCommunicationCenter(QMainWindow):
    def __init__(self, username=None, parent=None):
        super().__init__(parent)
        self.username = username
        print(username)
        self.openai_api_key = "YOUR_OPENAI_API_KEY_HERE"
        self.api_url = 'https://api.132006.xyz/v1/chat/completions'
        self.initUI()
        self.currentTable = ''  # 用来跟踪当前显示的是哪个聊天组或数据表
        self.canUploadPhoto = False
        self.aiHomeworkDialog = None  # 初始化 aiHomeworkDialog 属性
        self.is_recording = threading.Event()  # 使用事件来控制线程的开始和停止
    def initUI(self):
        # 主窗口设置
        self.setWindowTitle('教师交流中心')
        self.setWindowIcon(QIcon('./teacher_module/teachercommunication.png'))  # 假设有这个图标文件
        self.setGeometry(100, 100, 1200, 800)

        # 工具栏设置
        toolbar = QToolBar("主工具栏")
        self.addToolBar(toolbar)
        # 添加工具栏动作...
        # 工具栏
        toolbar = QToolBar("主工具栏")
        self.addToolBar(toolbar)

        # 新建聊天动作
        new_chat_action = QAction(QIcon('./teacher_module/chat.png'),
                                  '新建聊天', self)  # 假设有这个图标文件
        new_chat_action.setStatusTip('创建一个新的聊天')
        new_chat_action.triggered.connect(self.new_chat)  # 需要定义 new_chat 方法
        toolbar.addAction(new_chat_action)

        # 新建群聊动作
        new_group_action = QAction(QIcon('./teacher_module/group.png'),
                                   '新建群聊', self)  # 假设有这个图标文件
        new_group_action.setStatusTip('创建一个新的群聊')
        new_group_action.triggered.connect(self.new_group_chat)  # 需要定义 new_group_chat 方法
        toolbar.addAction(new_group_action)

        # 添加联系人动作
        add_contact_action = QAction(QIcon('./teacher_module/liase.png'),
                                     '添加联系人', self)  # 假设有这个图标文件
        add_contact_action.setStatusTip('添加新的联系人')
        add_contact_action.triggered.connect(self.add_contact)  # 需要定义 add_contact 方法
        toolbar.addAction(add_contact_action)
        # 设置动作
        settings_action = QAction(QIcon('./teacher_module/settings.png'),
                                  '设置', self)  # 假设有这个图标文件
        settings_action.setStatusTip('应用设置')
        settings_action.triggered.connect(self.settings)  # 需要定义 settings 方法
        toolbar.addAction(settings_action)
        # 联系人搜索框和列表
        self.searchBox = QLineEdit()
        self.searchBox.setPlaceholderText("搜索联系人...")
        self.searchBox.textChanged.connect(self.searchContacts)

        self.contactsList = QListWidget()
        self.contactsList.setFont(QFont('Arial', 12))
        self.populateContacts()
        self.contactsList.itemClicked.connect(self.contactSelected)

        contactsWidget = QWidget()
        contactsLayout = QVBoxLayout(contactsWidget)
        contactsLayout.addWidget(self.searchBox)
        contactsLayout.addWidget(self.contactsList)

        # 聊天显示区域和消息输入
        self.chatDisplay = QTextEdit()
        self.chatDisplay.setFont(QFont('Arial', 12))
        self.chatDisplay.setReadOnly(True)


        self.messageInput = QLineEdit()
        # 语音按钮
        self.voiceButton = QPushButton()
        self.voiceButton.setIcon(QIcon('./microphone.png'))  # 设置语音按钮图标
        self.voiceButton.setIconSize(QSize(32, 32))  # 设置图标大小
        # 设置按钮形状和大小


        # 设置按钮的最小和最大尺寸以确保它是圆的
        self.voiceButton.setMinimumSize(QSize(32, 32))
        self.voiceButton.setMaximumSize(QSize(32, 32))
        self.voiceButton.setToolTip("按下开始录音，松开后结束")
        self.voiceButton.pressed.connect(self.startVoiceRecording)
        # self.voiceButton.released.connect(self.stopVoiceRecording)
        self.sendButton = QPushButton()
        self.sendButton.setIcon(QIcon('./send.png'))
        self.sendButton.setToolTip("按下发送消息")
        self.sendButton.setIconSize(QSize(32, 32))  # 设置图标大小
        self.sendButton.clicked.connect(self.sendChatMessage)

        messageLayout = QHBoxLayout()
        messageLayout.addWidget(self.messageInput)
        messageLayout.addWidget(self.voiceButton)
        messageLayout.addWidget(self.sendButton)

        chatLayout = QVBoxLayout()
        chatLayout.addWidget(self.chatDisplay)
        chatLayout.addLayout(messageLayout)

        chatWidget = QWidget()
        chatWidget.setLayout(chatLayout)

        # 磁贴布局
        tilesLayout = QHBoxLayout()

        # 创建磁贴
        self.oneToOneTile = QPushButton()
        self.oneToOneTile.setToolTip("点击查看一对一聊天组")
        self.oneToOneTile.setIcon(QIcon('./teacher_module/onetoone.png'))  # 设置图标路径
        self.oneToOneTile.setIconSize(QSize(64, 64))  # 设置图标大小
        self.oneToOneTile.clicked.connect(self.loadOneToOneGroup)  # 连接到相应的槽函数
        tilesLayout.addWidget(self.oneToOneTile)

        self.oneToManyTile = QPushButton()
        self.oneToManyTile.setToolTip("点击查看一对多聊天组")
        self.oneToManyTile.setIcon(
            QIcon('./teacher_module/groupchat.png'))  # 设置图标路径
        self.oneToManyTile.setIconSize(QSize(64, 64))  # 设置图标大小
        self.oneToManyTile.clicked.connect(self.loadOneToManyGroup)  # 假设已定义 loadOneToManyGroup 方法
        tilesLayout.addWidget(self.oneToManyTile)

        self.aiTile = QPushButton()
        self.aiTile.setToolTip("点击查看AI聊天组")
        self.aiTile.setIcon(
            QIcon('./teacher_module/gpt.png'))  # 设置图标路径
        self.aiTile.setIconSize(QSize(64, 64))  # 设置图标大小
        self.aiTile.clicked.connect(self.loadAIGroup)  # 假设已定义 loadAIGroup 方法
        tilesLayout.addWidget(self.aiTile)

        self.publicTile = QPushButton()
        self.publicTile.setToolTip("点击查看公共聊天组")
        self.publicTile.setIcon(
            QIcon('./teacher_module/public.png'))  # 设置图标路径
        self.publicTile.setIconSize(QSize(64, 64))  # 设置图标大小
        self.publicTile.clicked.connect(self.loadPublicGroup)  # 假设已定义 loadPublicGroup 方法
        tilesLayout.addWidget(self.publicTile)




        # 历史聊天组列表
        self.historyChatList = QListWidget()
        self.loadHistoryChats()
        self.historyChatList.clicked.connect(self.onHistoryChatClicked)

        historyLayout = QVBoxLayout()
        historyLayout.addLayout(tilesLayout)
        historyLayout.addWidget(self.historyChatList)

        historyWidget = QWidget()
        historyWidget.setLayout(historyLayout)

        # 使用QSplitter管理布局
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(contactsWidget)
        splitter.addWidget(chatWidget)
        splitter.addWidget(historyWidget)
        splitter.setStretchFactor(1, 2)  # 给聊天区域更多空间

        self.setCentralWidget(splitter)
        self.show()

    def startVoiceRecording(self):
        # 检查是否已经有录音在进行，如果是，则直接返回不再继续
        if hasattr(self, 'is_recording') and self.is_recording.is_set():
            print("已经在录音中，忽略此次点击")
            return
            # 清理前一个录音的资源
        self.cleanupPreviousRecording()
        # 确保之前的录音已经完全停止和对话框已经关闭
        if hasattr(self, 'recording_thread') and self.recording_thread.is_alive():
            self.stopVoiceRecording()
            self.recording_thread.join()  # 等待旧录音线程结束

        # 再次确保对话框已经关闭
        if hasattr(self, 'dialog') and self.dialog.isVisible():
            self.dialog.reject()  # 使用 reject 或 accept 来确保对话框关闭

        self.is_recording.set()

        # 初始化录音对话框和录音线程
        self.initializeRecordingDialogAndThread()

    def cleanupPreviousRecording(self):
        # 停止并清理前一个录音的资源
        if hasattr(self, 'record_timer') and self.record_timer is not None:
            # self.record_timer.stop()
            # self.record_timer = None
            # del self.record_timer
            pass

        if hasattr(self, 'recording_thread') and self.recording_thread.is_alive():
            self.is_recording.clear()
            self.recording_thread.join()

        if hasattr(self, 'dialog') and self.dialog.isVisible():
            self.dialog.reject()
    def initializeRecordingDialogAndThread(self):
        # 延迟创建和显示对话框及动画
        self.dialog = QDialog(self)
        self.dialog.setWindowTitle("录制中")
        icon = QIcon("./graduatedDesign/voice1.png")
        self.dialog.setWindowIcon(icon)
        # 禁用对话框的关闭按钮
        self.dialog.setWindowFlags(self.dialog.windowFlags() & ~Qt.WindowCloseButtonHint)

        layout = QVBoxLayout()
        self.label = QLabel()
        self.movie = QMovie("./soundwave.gif")
        self.label.setMovie(self.movie)
        layout.addWidget(self.label)
        self.stopRecordingButton = QPushButton("停止录音")
        self.stopRecordingButton.setIcon(QIcon("./stop.png"))
        self.stopRecordingButton.clicked.connect(self.stopVoiceRecording)
        layout.addWidget(self.stopRecordingButton)
        self.recording_time_label = QLabel("00:00")
        layout.addWidget(self.recording_time_label)
        self.dialog.setLayout(layout)

        # 延迟启动动画和显示对话框
        self.movie.start()
        self.dialog.show()

        # 设置录音时间限制并开始录音线程
        self.max_record_time = 60000  # 60秒
        self.record_timer = QTimer(self)
        self.record_timer.timeout.connect(self.stopVoiceRecording)
        self.record_timer.start(self.max_record_time)
        self.recording_thread = threading.Thread(target=self.record_audio)
        self.recording_thread.start()
        # 设置一个定时器每秒更新录音时间标签
        self.start_time = QDateTime.currentDateTime()  # 此处确保使用 QDateTime
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.updateRecordingTime)
        self.update_timer.start(1000)

    def record_audio(self):
        chunk = 1024
        format = pyaudio.paInt16
        channels = 1
        rate = 16000
        p = pyaudio.PyAudio()
        stream = p.open(format=format, channels=channels, rate=rate, input=True, frames_per_buffer=chunk)
        frames = []

        # 修改循环条件，加入is_recording判断
        while self.is_recording.is_set():
            data = stream.read(chunk)
            frames.append(data)

        stream.stop_stream()
        stream.close()
        info = p.get_default_input_device_info()
        print(info)
        p.terminate()

        # 保存录音文件
        wf = wave.open("output.wav", 'wb')
        wf.setnchannels(channels)
        wf.setsampwidth(p.get_sample_size(format))
        wf.setframerate(rate)
        wf.writeframes(b''.join(frames))
        wf.close()

    def updateRecordingTime(self):
        now = QDateTime.currentDateTime()
        elapsed = self.start_time.msecsTo(now)
        elapsed_seconds = elapsed // 1000
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60

        self.recording_time_label.setText(f"{minutes:02}:{seconds:02}")

    def stopVoiceRecording(self):
        # 设置停止录音的标志
        self.is_recording.clear()

        # 停止并删除定时器，避免重复触发
        self.record_timer.stop()
        self.update_timer.stop()
        self.record_timer.deleteLater()  # 删除定时器对象

        # 关闭对话框
        if self.dialog.isVisible():
            self.dialog.accept()  # 关闭对话框

        # 等待录音线程结束
        if self.recording_thread.is_alive():
            self.recording_thread.join()
            # 读取音频文件并进行识别
            file_path = "output.wav"
            audio_data = get_file_content(file_path)
            result = client.asr(audio_data, 'wav', 16000, {
                'dev_pid': 1537,  # 普通话(支持简单的英文识别)
            })

            # 输出识别结果到文本框
            if result and 'result' in result:
                text = result['result'][0]
                self.messageInput.setText(text)  # 将识别结果显示在文本输入框
            else:
                self.messageInput.setText("识别失败，没有检测到语音或发生其他错误。")  # 显示错误信息

        QMessageBox.information(self, "录音结束", "已到达最大录制长度或录音已手动停止。")

    def stopVoiceRecording2(self):
        # 设置停止录音的标志
        self.is_recording.clear()

        # 停止定时器，避免重复触发
        if hasattr(self, 'record_timer'):
            self.record_timer.stop()

        # 关闭对话框
        if hasattr(self, 'dialog') and self.dialog.isVisible():
            self.dialog.accept()  # 使用 accept() 或 reject() 来正确关闭对话框

        # 等待录音线程结束
        if hasattr(self, 'recording_thread') and self.recording_thread.is_alive():
            self.recording_thread.join()

        # 删除定时器对象
        if hasattr(self, 'record_timer'):
            self.record_timer.deleteLater()

        QMessageBox.information(self, "录音结束", "已到达最大录制长度或录音已手动停止。")

    def loadOneToOneGroup(self):
        if hasattr(self, 'aiHomeworkButton'):
            self.aiHomeworkButton.deleteLater()
            del self.aiHomeworkButton

        self.historyChatList.clear()
        # 假设有一个方法来专门加载一对一聊天组的历史记录
        self.loadSpecificGroupChats("one-to-one")

    def loadSpecificGroupChats(self, group_type):
        # 连接数据库
        self.historyChatList.clear()

        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 根据group_type选择特定的聊天组
                sql = "SELECT DISTINCT chat_name FROM newchat WHERE group_type = %s"
                cursor.execute(sql, (group_type,))
                for row in cursor.fetchall():
                    # 将每个聊天组的名称添加到历史聊天组列表中
                    self.historyChatList.addItem(row['chat_name'])
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载聊天组时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def loadOneToManyGroup(self):
        if hasattr(self, 'aiHomeworkButton'):
            self.aiHomeworkButton.deleteLater()
            del self.aiHomeworkButton
        # 加载一对多组的历史数据
        pass

    def createAIHomeworkButton(self):
        button_size = 50
        self.aiHomeworkButton = QPushButton(self.chatDisplay)
        self.aiHomeworkButton.setFixedSize(button_size, button_size)
        self.aiHomeworkButton.setIcon(
            QIcon('./teacher_module/aiwork.png'))
        self.aiHomeworkButton.setIconSize(QSize(button_size - 2, button_size - 2))  # 留出一点边距
        self.updateAIHomeworkButtonPosition()
        self.aiHomeworkButton.setStyleSheet("""
            QPushButton {
                border-radius: %dpx;
                border: 2px solid #8f8f91;
                background-color: rgba(28, 28, 28, 0);
                color: black;
            }
            QPushButton:hover {
                background-color: rgba(200, 200, 200, 50);
            }
            QPushButton:pressed {
                background-color: rgba(144, 238, 144, 100);
            }
        """ % (button_size // 2))
        self.aiHomeworkButton.setToolTip("左键生成ai作业/右键批改作业！")

        self.aiHomeworkButton.mousePressEvent = self.handleAIHomeworkButton


        self.aiHomeworkButton.show()

    def handleAIHomeworkButton(self, event):
        # 检查鼠标按钮类型
        if event.button() == Qt.LeftButton:
            self.handleAIHomeworkButtonLeftClick()
        elif event.button() == Qt.RightButton:
            self.handleAIHomeworkButtonRightClick()

    def handleAIHomeworkButtonLeftClick(self):
        # 检查对话框是否已经存在且可见
        if self.aiHomeworkDialog is not None and self.aiHomeworkDialog.isVisible():
            # 对话框已经存在且正在显示，不需要再次创建
            return

        # 获取按钮的全局位置
        button_pos = self.aiHomeworkButton.mapToGlobal(QPoint(0, 0))
        # 创建对话框实例并保存
        self.aiHomeworkDialog = AnimatedDialog(button_pos.x(), button_pos.y(), self.username, self)
        self.aiHomeworkDialog.show()
        self.aiHomeworkDialog.start_animation()

        # 连接对话框的关闭信号，以便在对话框关闭时执行一些操作
        self.aiHomeworkDialog.finished.connect(self.onDialogClosed)

    def onDialogClosed(self):
        # 对话框关闭时重置 aiHomeworkDialog 属性
        self.aiHomeworkDialog = None

    def handleAIHomeworkButtonRightClick(self):
        # 检查对话框是否已经存在且可见
        if self.aiHomeworkDialog is not None and self.aiHomeworkDialog.isVisible():
            # 对话框已经存在且正在显示，不需要再次创建
            return

        # 获取按钮的全局位置
        button_pos = self.aiHomeworkButton.mapToGlobal(QPoint(0, 0))
        # 创建对话框实例并保存
        self.aiHomeworkDialog = setupContextMenu(button_pos.x(), button_pos.y(), self.username, self)
        self.aiHomeworkDialog.show()
        self.aiHomeworkDialog.start_animation()

        # 连接对话框的关闭信号，以便在对话框关闭时执行一些操作
        self.aiHomeworkDialog.finished.connect(self.onDialogClosed)

    def updateAIHomeworkButtonPosition(self):
        button_size = 50
        self.aiHomeworkButton.move(self.chatDisplay.width() - button_size - 20,
                                   self.chatDisplay.height() - button_size - 5)

    def resizeEvent(self, event):
        super(TeacherCommunicationCenter, self).resizeEvent(event)
        # 当窗口大小改变时，更新按钮位置
        if hasattr(self, 'aiHomeworkButton') and self.aiHomeworkButton:
            self.updateAIHomeworkButtonPosition()
    def loadAIGroup(self):
        # 切换到 AI 聊天界面
        self.currentTable = 'ai_group'
        self.chatDisplay.clear()  # 清除聊天显示区域
        self.chatDisplay.setPlaceholderText("与 AI 聊天...")

        # 如果按钮已经存在，则先移除
        if hasattr(self, 'aiHomeworkButton') and self.aiHomeworkButton:
            self.aiHomeworkButton.deleteLater()

        # 创建 AI 作业按钮并设置其位置
        self.createAIHomeworkButton()

        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                sql = "SELECT user_message, ai_response FROM ai_interactions ORDER BY timestamp ASC"
                cursor.execute(sql)
                for row in cursor.fetchall():
                    max_width = int(self.chatDisplay.width() * 0.35)
                    message_html = f"""
                        <table width='100%'>
                        <tr>
                            <td></td>
                            <td style='text-align: right; color: blue;'><span style='color:black;'>我：</span><p>{row['user_message']}</p></td>
                        </tr>
                        <tr>
                            <td style='text-align: left; color: green;'><span style='color:black;'>教学机器助理：</span><p>{row['ai_response']}</P></td>
                            <td></td>
                        </tr>
                    </table>

                        """
                    self.chatDisplay.insertHtml(message_html)
                self.chatDisplay.verticalScrollBar().setValue(self.chatDisplay.verticalScrollBar().maximum())
        except Exception as e:
            print(f"Error loading chat history: {e}")
        finally:
            connection.close()


    def loadPublicGroup(self):
        # 加载公共聊天组的聊天记录
        self.currentTable = 'chat_messages'  # 更新当前表标识
        if hasattr(self, 'aiHomeworkButton'):
            self.aiHomeworkButton.deleteLater()
            del self.aiHomeworkButton
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 调整SQL查询，同时获取tid字段
                sql = "SELECT message, timestamp, nickname, tid FROM chat_messages"
                cursor.execute(sql)
                self.chatDisplay.clear()  # 清空当前聊天记录
                for row in cursor.fetchall():
                    sender = f"{row['nickname']}"
                    # 检查是否为教师发送的消息
                    if row['tid']:
                        sender = f"<p style='font-weight: bold;'><span style='color: red; font-weight: bold;'>【教师】</span>{sender}：</p>"
                    message = f"{row['timestamp']} - {sender}{row['message']}"
                    # 使用insertHtml而不是append来允许HTML格式化
                    self.chatDisplay.insertHtml(message + "<br>")
                self.chatDisplay.verticalScrollBar().setValue(self.chatDisplay.verticalScrollBar().maximum())  # 滚动到底部
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载公共聊天记录时发生错误: {e}")
        finally:
            connection.close()

    def sendChatMessage(self):
        # 发送聊天消息
        try:
            message = self.messageInput.text().strip()
            if message:
                current_time = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss")
                # 根据当前的currentTable属性决定将消息存储到哪个表
                if self.currentTable == 'chat_messages':
                    # 将消息保存到chat_messages表
                    self.saveMessageToPublicGroup(message, current_time)
                elif self.currentTable == 'ai_group':
                    self.interactWithAI(message)
                else:
                    # 如果当前表不是chat_messages，则显示错误或提示信息
                    QMessageBox.critical(self, "错误", "当前不支持发送到这个聊天组")
                self.messageInput.clear()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"发送消息时发生错误: {e}")

    def interactWithAI(self, message):
        # 开始计时
        self.startTime = time.time()
        # 与 GPT-3.5 聊天模型交互
        try:
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.openai_api_key}'
            }
            request_data = {
                'messages': [
                    {'role': 'system', 'content': '你是教学助理，教师的小帮手！'},
                    {'role': 'user', 'content': message}
                ],
                'model': 'gpt-3.5-turbo',
                'stream': False
            }
            response = requests.post(self.api_url, headers=headers, json=request_data)
            data = response.json()
            ai_response = data['choices'][0]['message']['content']
            self.displayAIResponse(ai_response)
            self.insert_interaction(message, ai_response)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"与 AI 交互时发生错误: {e}")

    def displayAIResponse(self, response):
        # 在聊天显示区域显示 AI 的响应
        self.chatDisplay.append(f"AI: {response}")

    def insert_interaction(self, user_message, ai_response):
        connection = self.connect_to_database()
        username=self.username
        print("当前的：",username)
        try:
            with connection.cursor() as cursor:
                # 确保 SQL 插入语句中的占位符正确（使用%s，并且逗号分隔）
                sql = "INSERT INTO ai_interactions (user_message, ai_response, username) VALUES (%s, %s, %s)"
                # 执行 SQL 语句，传入 user_message, ai_response, 和 username
                cursor.execute(sql, (user_message, ai_response, username))
                # 提交到数据库执行
                connection.commit()
                self.loadAIGroup()
                endTime = time.time()
                print(f"操作完成，耗时：{endTime - self.startTime}秒")
        except Exception as e:
            print(f"Error inserting interaction: {e}")
        finally:
            # 关闭数据库连接
            connection.close()

    def saveMessageToPublicGroup(self, message, timestamp):
        # 将消息保存到公共聊天组对应的数据表中
        try:
            connection = self.connect_to_database()
            nickname=self.username
            tid=1
            with connection.cursor() as cursor:
                sql = "INSERT INTO chat_messages (message, timestamp, nickname,tid) VALUES (%s, %s, %s,%s)"
                cursor.execute(sql, (message, timestamp, nickname,tid))
                connection.commit()
                self.loadPublicGroup()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"在保存消息时发生错误: {e}")
        finally:
            if connection:
                connection.close()




    def refreshAll(self):
        self.loadHistoryChats()  # 重新加载历史聊天组
        self.populateContacts()  # 重新加载联系人列表
        # 这里假设你有一个方法来清除聊天显示区域
        self.clearChatDisplay()  # 清除聊天显示区域的内容

    def loadHistoryChats(self):
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 查询所有不重复的chat_name
                sql = "SELECT DISTINCT chat_name FROM student_chat_messages"
                cursor.execute(sql)
                for row in cursor.fetchall():
                    self.historyChatList.addItem(row['chat_name'])
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载历史聊天组时发生错误: {e}")
        finally:
            if connection is not None:
                connection.close()

    def loadChatHistory(self, chat_name):
        self.chatDisplay.clear()  # 清空聊天显示区域

        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                # 修改查询，获取消息、发送者类型、学生信息和教师用户名
                sql = """
                SELECT sc.message, sc.message_image, si.nickname AS student_nickname, sc.stuid, sc.sender_type
                FROM student_chat_messages sc
                LEFT JOIN stuinfo si ON sc.stuid = si.stuid
                WHERE sc.chat_name = %s
                ORDER BY sc.timestamp
                """
                cursor.execute(sql, (chat_name,))
                for row in cursor.fetchall():
                    # 判断消息发送者是教师还是学生
                    if row['sender_type']:  # 如果sender_type有值，则认为是教师发送的消息
                        sender = f"<span style='color: red; font-weight: bold;'>教师</span> {row['sender_type']}: "
                    else:  # 否则为学生发送的消息
                        sender = f"{row['student_nickname']} {row['stuid']}: "

                    if row['message']:
                        # 显示文本消息
                        self.chatDisplay.append(sender + row['message'])

                    if row['message_image']:
                        # 将图片数据转换为Base64编码
                        image_base64 = base64.b64encode(row['message_image']).decode('utf-8')
                        # 构造HTML内容，将Base64编码的图片数据嵌入到<img>标签中
                        image_html = f'<img src="data:image/png;base64,{image_base64}" width="200" />'
                        # 显示带有发送者信息的图片消息
                        self.chatDisplay.append(sender + image_html)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载聊天历史时发生错误: {e}")
        finally:
            if connection is not None:
                connection.close()

    def onHistoryChatClicked(self):
        # 获取选中的聊天组名称
        selectedItems = self.historyChatList.selectedItems()
        if selectedItems:
            chat_name = selectedItems[0].text()
            # 调用步骤1中定义的方法来加载和显示选定聊天组的历史记录
            self.loadChatHistory(chat_name)

    def openChatDialog(self, studentStuid, chatName):
        # 传递 self.username 给 ChatDialog
        dialog = ChatDialog(student_stuid=studentStuid, chat_name=chatName, username=self.username, parent=self)
        dialog.exec_()

    def new_chat(self):
        dialog = NewChatDialog(self)
        if dialog.exec() == QDialog.Accepted:
            chatName = dialog.getChatName()
            studentStuid = dialog.getSelectedStudent()
            group_type = 'one-to-one'
            sender_type = self.username  # 使用实例变量self.username获取当前教师的用户名

            if chatName and studentStuid:
                # 将新聊天信息插入到数据库中
                try:
                    connection = self.connect_to_database()
                    with connection.cursor() as cursor:
                        sql = """
                        INSERT INTO newchat (chat_name, student_stuid, group_type, sender_type)
                        VALUES (%s, %s, %s, %s);
                        """
                        cursor.execute(sql, (chatName, studentStuid, group_type, sender_type))
                    connection.commit()
                    QMessageBox.information(self, "成功", "新聊天已成功创建。")
                    self.openChatDialog(studentStuid, chatName)  # 假设已定义openChatDialog方法
                except Exception as e:
                    QMessageBox.critical(self, "错误", f"在创建新聊天时发生错误: {e}")
                finally:
                    if connection:
                        connection.close()
            else:
                QMessageBox.warning(self, "警告", "聊天名称和学生必须选择。")

    def new_group_chat(self):
        print("新建群聊")
        # 类似于新建聊天，这里可以弹出一个对话框让用户输入群聊的名称和选择参与者

    def add_contact(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加新联系人")
        layout = QVBoxLayout()

        # 输入字段
        stuidLabel = QLabel("学生ID:")
        self.stuidInput = QLineEdit()
        nicknameLabel = QLabel("姓名:")
        self.nicknameInput = QLineEdit()
        identicalCardLabel = QLabel("身份证号:")
        self.identicalCardInput = QLineEdit()
        genderLabel = QLabel("性别:")
        self.genderInput = QLineEdit()
        birthdayLabel = QLabel("生日:")
        self.birthdayInput = QDateEdit()
        self.birthdayInput.setCalendarPopup(True)
        self.birthdayInput.setDate(QDate.currentDate())
        passwordLabel = QLabel("设置学生登录密码:")
        self.passwordInput = QLineEdit()

        # 添加输入字段到布局
        layout.addWidget(stuidLabel)
        layout.addWidget(self.stuidInput)
        layout.addWidget(nicknameLabel)
        layout.addWidget(self.nicknameInput)
        layout.addWidget(identicalCardLabel)
        layout.addWidget(self.identicalCardInput)
        layout.addWidget(genderLabel)
        layout.addWidget(self.genderInput)
        layout.addWidget(birthdayLabel)
        layout.addWidget(self.birthdayInput)
        layout.addWidget(passwordLabel)
        layout.addWidget(self.passwordInput)

        # 按钮
        addButton = QPushButton("添加")
        addButton.clicked.connect(self.perform_add_contact)
        layout.addWidget(addButton)

        dialog.setLayout(layout)
        dialog.exec_()

    def perform_add_contact(self):
        stuid = self.stuidInput.text()
        nickname = self.nicknameInput.text()
        identicalcard = self.identicalCardInput.text()
        gender = self.genderInput.text()
        birthday = self.birthdayInput.date().toString("yyyy-MM-dd")
        password=self.passwordInput.text()

        # 验证输入
        if not stuid or not nickname or not identicalcard or not gender or not password:
            QMessageBox.warning(self, "警告", "所有字段都是必填的。")
            return

        # 插入数据库
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 检查学生ID是否已存在
                sql_check = "SELECT stuid FROM students WHERE stuid = %s"
                cursor.execute(sql_check, (stuid,))
                if not cursor.fetchone():
                    sql_insert = """
                                            INSERT INTO students (stuid,password)
                                            VALUES (%s, %s)
                                            """
                    cursor.execute(sql_insert, (stuid, password))
                    connection.commit()
                    print("向students表插入密码成功")
                    # 检查学生ID是否已存在
                    sql_check = "SELECT stuid FROM stuinfo WHERE stuid = %s"
                    cursor.execute(sql_check, (stuid,))
                    if cursor.fetchone():
                        QMessageBox.warning(self, "警告", "该学生ID已存在。")
                        return
                    else:
                        # 插入新联系人
                        sql_insert = """
                        INSERT INTO stuinfo (stuid, nickname, identicalcard, gender, birthday)
                        VALUES (%s, %s, %s, %s, %s)
                        """
                        cursor.execute(sql_insert, (stuid, nickname, identicalcard, gender, birthday))
                        connection.commit()
                        QMessageBox.information(self, "成功", "成功添加新联系人。")

                        # 可能需要刷新联系人列表
                        self.populateContacts()
                else:
                    QMessageBox.warning(self, "警告", "该学生ID在students表中已存在。")
                    return
        except Exception as e:
            QMessageBox.critical(self, "错误", f"添加联系人时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def settings(self):
        print("设置")
        # 这里可以打开一个新的窗口或对话框，用于修改应用的设置

    def connect_to_database(self):
        return pymysql.connect(host='localhost',
                               user='root',
                               password='mmmmmm',
                               database='test',
                               charset='utf8mb4',
                               cursorclass=pymysql.cursors.DictCursor)

    def populateContacts(self, searchWord=''):
        self.contactsList.clear()  # 清空现有的列表项
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 如果提供了搜索词，就添加一个WHERE子句
                sql = "SELECT stuid, nickname FROM stuinfo"
                if searchWord:
                    sql += " WHERE nickname LIKE %s"
                    searchWord = "%" + searchWord + "%"
                    cursor.execute(sql, (searchWord,))
                else:
                    cursor.execute(sql)

                contacts = cursor.fetchall()

                for contact in contacts:
                    displayText = f"{contact['nickname']} {contact['stuid']}  "
                    listItem = QListWidgetItem(displayText)
                    self.contactsList.addItem(listItem)
        except Exception as e:
            print(f"Error connecting to the database: {e}")
        finally:
            if connection:
                connection.close()

    def searchContacts(self):
        searchText = self.searchBox.text()
        self.populateContacts(searchText)

    def displayStudentInfoMain(self, stuid):
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 查询 stuinfo_main 表
                sql = "SELECT subject, score, exam_date, exam_location FROM stuinfo_main WHERE stuid = %s"
                cursor.execute(sql, (stuid,))
                results = cursor.fetchall()

            # 在聊天框中显示结果，设置表格宽度为100%
            table_html = "<style>table {width: 100%; border-collapse: collapse;} th, td {border: 1px solid black; padding: 5px; text-align: center;align:center}</style>"
            table_html += "<table><tr><th>科目</th><th>分数</th><th>考试日期</th><th>考试地点</th></tr>"
            for row in results:
                table_html += f"<tr><td>{row['subject']}</td><td>{row['score']}</td><td>{str(row['exam_date'])}</td><td>{row['exam_location']}</td></tr>"
            table_html += "</table>"
            self.chatDisplay.setHtml(table_html)  # 使用 setHtml 来显示表格
        except Exception as e:
            QMessageBox.critical(self, "错误", f"查询学生信息时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def contactSelected(self, listItem):
        if isinstance(listItem, QListWidgetItem):
            contactInfo = listItem.text().split(" ")
            stuid = contactInfo[1].strip()
        else:
            stuid = listItem
        # 调用 displayStudentInfoMain 方法显示学生的主要信息
        self.displayStudentInfoMain(stuid)
        # 关闭之前的详细信息对话框（如果存在）
        if hasattr(self, 'detailsDialog') and self.detailsDialog.isVisible():
            self.detailsDialog.close()

        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                sql = """
                SELECT s.password, si.identicalcard, si.gender, 
                       ei.name, ei.id_card, ei.exam_number, ei.birthday, ei.photo
                FROM students s
                JOIN stuinfo si ON s.stuid = si.stuid
                JOIN examinfo ei ON s.stuid = ei.stuid
                WHERE s.stuid = %s
                """
                cursor.execute(sql, (stuid,))
                result = cursor.fetchone()

            if result:
                self.detailsDialog = QDialog(self)  # 使用实例变量存储对话框引用
                self.detailsDialog.setWindowTitle("联系人详细信息")
                dialogLayout = QVBoxLayout()

                # 处理并显示头像
                if result['photo']:
                    photo_data = result['photo']
                    pixmap = QPixmap()
                    pixmap.loadFromData(photo_data)
                    photoLabel = QLabel(self.detailsDialog)
                    photoLabel.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio))
                    photoLabel.setAlignment(Qt.AlignCenter)  # 居中显示
                    dialogLayout.addWidget(photoLabel)

                # 为每个信息添加修改按钮
                fields = ['name', 'password', 'identicalcard', 'gender', 'exam_number', 'birthday']
                for field in fields:
                    rowLayout = QHBoxLayout()
                    label = QLabel(f"{field.capitalize()}: {result[field]}", self.detailsDialog)
                    button = QPushButton("修改", self.detailsDialog)
                    button.clicked.connect(lambda _, f=field: self.modify_contact_info(stuid, f, result[f]))
                    rowLayout.addWidget(label)
                    rowLayout.addWidget(button)
                    dialogLayout.addLayout(rowLayout)

                # 添加删除按钮
                deleteButton = QPushButton("删除该学生数据", self.detailsDialog)
                deleteButton.clicked.connect(lambda: self.delete_student_data(stuid, self.detailsDialog))
                dialogLayout.addWidget(deleteButton)

                self.detailsDialog.setLayout(dialogLayout)
                self.detailsDialog.exec_()
            else:
                QMessageBox.warning(self, "警告", "未找到该联系人的详细信息。")
                # 若未查询到信息，提供添加信息的选项
                reply = QMessageBox.question(self, '未找到信息',
                                             "未找到该联系人的详细信息。是否要为其添加信息？",
                                             QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

                if reply == QMessageBox.Yes:
                    self.add_new_contact_info(stuid)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"查询数据库时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def modify_contact_info(self, stuid, field, oldValue):
        # 特殊处理 gender 字段，因为它存在于两个表中
        if field == 'gender':
            newValue, ok = QInputDialog.getItem(self, "修改性别", "请选择新的性别:", ["男", "女"], 0, False)
            if ok and newValue:
                self.update_contact_info(stuid, 'gender', newValue, 'stuinfo')
                self.update_contact_info(stuid, 'gender', newValue, 'examinfo')
            return

        # 对于 birthday 字段，使用日期选择器
        try:
            if field == 'birthday':
                dialog = QDialog(self)
                dialog.setWindowTitle("修改生日")
                layout = QVBoxLayout(dialog)

                dateEdit = QDateEdit(dialog)
                dateEdit.setCalendarPopup(True)

                # 检查 oldValue 的类型，如果是 datetime.date，则转换为字符串
                if isinstance(oldValue, datetime.date):
                    oldValue = oldValue.strftime("%Y-%m-%d")

                # 设置 QDateEdit 控件的日期
                dateEdit.setDate(QDate.fromString(oldValue, "yyyy-MM-dd"))
                layout.addWidget(dateEdit)

                buttonBox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel, dialog)
                layout.addWidget(buttonBox)

                buttonBox.accepted.connect(dialog.accept)
                buttonBox.rejected.connect(dialog.reject)

                # 显示对话框并等待用户操作
                if dialog.exec_() == QDialog.Accepted:
                    newValue = dateEdit.date().toString("yyyy-MM-dd")
                    self.update_contact_info(stuid, field, newValue, 'examinfo')
                return
        except Exception as e:
            QMessageBox.critical(self, "错误", f"{e}")


        # 定义字段与表的映射关系
        field_table_map = {
            'password': 'students',
            'identicalcard': 'stuinfo',
            'name': 'examinfo',
            'id_card': 'examinfo',
            'exam_number': 'examinfo'
        }

        # 根据字段确定表名
        table = field_table_map.get(field, '')

        # 对于其他字段，使用文本输入
        newValue, ok = QInputDialog.getText(self, f"修改{field}", f"请输入新的{field}:", QLineEdit.Normal, oldValue)

        if ok and newValue:
            self.update_contact_info(stuid, field, newValue, table)

    def update_contact_info(self, stuid, field, newValue, table):
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:
                sql = f"UPDATE {table} SET {field} = %s WHERE stuid = %s"
                cursor.execute(sql, (newValue, stuid))
                connection.commit()
                QMessageBox.information(self, "成功", f"{field} 更新成功。")
                # 更新成功后，关闭详细信息对话框并重新加载联系人信息
                if hasattr(self, 'detailsDialog') and self.detailsDialog.isVisible():
                    self.detailsDialog.close()
                self.reload_contact_info(stuid)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"更新{field}时发生错误: {e}")
        finally:
            connection.close()

    # 创建一个新的方法来重新加载联系人信息
    def reload_contact_info(self, stuid):
        # 关闭当前的详细信息对话框
        if hasattr(self, 'detailsDialog') and self.detailsDialog.isVisible():
            self.detailsDialog.close()

        # 在联系人列表中找到并选中相应的联系人
        for i in range(self.contactsList.count()):
            item = self.contactsList.item(i)
            if stuid in item.text():
                self.contactsList.setCurrentItem(item)
                break

        # 重新加载选中的联系人信息
        self.contactSelected(stuid)

    def delete_student_data(self, stuid, dialog):
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 删除学生在各个表中的数据
                reply = QMessageBox.question(self, '删除学生信息',
                                             "是否彻底删除学生信息？\nYes包括该学生考试信息与聊天记录\nNo仅注销该学生账户保留考试信息与聊天记录",
                                             QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel, QMessageBox.Yes)

                if reply == QMessageBox.Yes:
                    tables = ['students', 'stuinfo', 'examinfo', 'chat_messages', 'stuinfo_main']
                    for table in tables:
                        sql = f"DELETE FROM {table} WHERE stuid = %s"
                        cursor.execute(sql, (stuid,))
                    connection.commit()
                    QMessageBox.information(dialog, "成功", "学生全部数据(已经彻底注销账户)已删除。")
                    dialog.accept()  # 关闭对话框
                    self.populateContacts()

                elif reply == QMessageBox.No:
                    tables = ['students', 'stuinfo']
                    for table in tables:
                        sql = f"DELETE FROM {table} WHERE stuid = %s"
                        cursor.execute(sql, (stuid,))
                    connection.commit()
                    QMessageBox.information(dialog, "成功", "学生账户数据(除考试信息与聊天记录外)已删除。")
                    dialog.accept()  # 关闭对话框
                    self.populateContacts()

                else:
                    dialog.accept()  # 如果用户点击取消，什么也不做，只关闭对话框

        except Exception as e:
            QMessageBox.critical(dialog, "错误", f"删除数据时发生错误: {e}")
        finally:
            if connection:
                connection.close()

    def add_new_contact_info(self, stuid):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加新联系人信息")

        layout = QFormLayout(dialog)

        # 创建输入框
        nameEdit = QLineEdit()
        genderEdit = QLineEdit()
        birthdayEdit = QDateEdit()
        birthdayEdit.setCalendarPopup(True)
        idCardEdit = QLineEdit()
        examNumberEdit = QLineEdit()
        photoLabel = QLabel("未上传图片")
        uploadButton = QPushButton("上传图片")

        # 从数据库获取信息
        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                cursor.execute("SELECT nickname, gender, birthday FROM stuinfo WHERE stuid = %s", (stuid,))
                result = cursor.fetchone()
                if result:
                    name = result['nickname']
                    gender = result['gender']
                    birthday = result['birthday']
                    print(name, gender)
                    nameEdit.setText(name)
                    genderEdit.setText(gender)
                    birthdayEdit.setDate(QDate.fromString(birthday, "yyyy-MM-dd"))

                else:
                    QMessageBox.warning(dialog, "错误", "未找到该学生信息。")
                    return
        except Exception as e:
            QMessageBox.critical(dialog, "数据库错误", str(e))
            return

        # 添加字段到布局
        layout.addRow("身份证号:", idCardEdit)
        layout.addRow("考号:", examNumberEdit)
        layout.addRow(uploadButton)

        addButton = QPushButton("添加")
        layout.addRow(addButton)



        # 定义上传图片按钮事件
        def uploadPhoto():
            if not nameEdit.text() or not genderEdit.text() or not idCardEdit.text() or not examNumberEdit.text() or not self.canUploadPhoto:
                QMessageBox.warning(dialog, "错误", "请先填写和提交除图片外所有必要的信息。")
                return
            filename, _ = QFileDialog.getOpenFileName(dialog, "选择头像", "", "图片文件 (*.jpg *.jpeg *.png)")
            if filename:
                with open(filename, 'rb') as file:
                    binary_data = file.read()
                self.updatePhotoInDatabase(stuid, binary_data)
                photoLabel.setText("图片已上传")

        uploadButton.clicked.connect(uploadPhoto)



        # 保存按钮事件
        def save_info():
            self.save_new_contact_info(stuid, nameEdit.text(), genderEdit.text(),
                                       birthdayEdit.date().toString("yyyy-MM-dd"),
                                       idCardEdit.text(), examNumberEdit.text())

        addButton.clicked.connect(save_info)

        dialog.exec_()

    def save_new_contact_info(self, stuid, name, gender, birthday, id_card, exam_number):

        try:
            connection = self.connect_to_database()
            with connection.cursor() as cursor:
                # 插入基础信息
                sql = """
                INSERT INTO examinfo (stuid, name, gender, birthday, id_card, exam_number)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (stuid, name, gender, birthday, id_card, exam_number))
                # 检查信息是否成功插入
                # cursor.execute("SELECT COUNT(*) FROM examinfo WHERE stuid = %s", (stuid,))
                if cursor.rowcount == 1:
                    QMessageBox.information(self, "成功", "联系人信息已成功添加，现在可以上传图片。")
                    self.canUploadPhoto = True
                else:
                    QMessageBox.warning(self, "失败", "信息保存失败，请重试。")
            connection.commit()


        except Exception as e:
            QMessageBox.critical(self, "错误", f"在添加联系人信息时发生错误: {e}")
        finally:
            connection.close()

    def stuid_exists_in_examinfo(self, stuid):
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:

                # 使用EXISTS查询来检查是否存在任何符合条件的记录
                query = "SELECT EXISTS(SELECT 1 FROM examinfo WHERE stuid = %s) AS `exists`"
                cursor.execute(query, (stuid,))

                result = cursor.fetchone()
                # EXISTS查询将返回1(True)如果记录存在，否则返回0(False)
                return result[0] == 1
        except Exception as e:
            print(f"数据库查询错误: {type(e).__name__}, {str(e)}")
            return False
        finally:
            connection.close()


    def updatePhotoInDatabase(self, stuid, photo_data):
        print(stuid,photo_data)
        connection = self.connect_to_database()
        try:
            with connection.cursor() as cursor:

                sql = """
                      UPDATE examinfo
                  SET photo = %s
                  WHERE stuid = %s
                      """
                cursor.execute(sql, (photo_data, stuid))
            connection.commit()
        except pymysql.MySQLError as e:
            print(f"数据库错误: {e}")
        finally:
            connection.close()
def main():
    app = QApplication(sys.argv)
    ex = TeacherCommunicationCenter()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()

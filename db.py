import cv2
import face_recognition
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QMessageBox
from PyQt5.QtGui import QImage, QPixmap, QIcon
from PyQt5.QtCore import QTimer, pyqtSignal, Qt




class FaceRecognitionApp(QWidget):
    loginSuccessful = pyqtSignal()  # 定义登录成功的信号
    def __init__(self):
        super().__init__()
        self.setWindowTitle("人脸识别")
        self.setWindowIcon(QIcon('face-id-seeklogo.svg'))  # 设置窗口图标
        self.known_face_encodings = []
        self.load_known_faces()
        self.video_capture = cv2.VideoCapture(0)
        if not self.video_capture.isOpened():
            print("打开错误")

        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignCenter)  # 图像居中显示

        # self.status_label = QLabel("准备就绪")
        # self.status_label.setAlignment(Qt.AlignCenter)
        # self.status_label.setStyleSheet("QLabel { font-size: 18px; color: blue; }")

        layout = QVBoxLayout()
        layout.addWidget(self.image_label)
        # layout.addWidget(self.status_label)

        self.setLayout(layout)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_image)
        self.timer.start(30)  # 刷新频率

        self.resize(800, 600)  # 设置窗口大小

    def load_known_faces(self):
        # 这里以加载多个已知人脸为例
        images = ["121.jpg"]  # 多个允许的用户
        for img_path in images:
            image = face_recognition.load_image_file(img_path)
            encoding = face_recognition.face_encodings(image)[0]
            self.known_face_encodings.append(encoding)

    def update_image(self):
        ret, frame = self.video_capture.read()
        if ret:
            # 保持为 OpenCV 默认的 BGR 格式
            self.recognize_face(frame)  # 直接传递原始帧

    def convert_cv_qt(self, frame):
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        convert_to_Qt_format = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        p = convert_to_Qt_format.scaled(self.image_label.width(), self.image_label.height())
        return QPixmap.fromImage(p)

    def recognize_face(self, frame):
        # 转换颜色空间用于显示
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        for (top, right, bottom, left) in face_locations:
            # 绘制方框，使用原始帧
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)

        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding,tolerance=0.4) # 默认是0.6，降低这个值使匹配更严格
            if True in matches:
                self.timer.stop()
                self.video_capture.release()
                QMessageBox.information(self, "欢迎您！", "人脸识别成功!")
                self.loginSuccessful.emit()  # 发射登录成功信号
                QTimer.singleShot(3000, self.close)  # 延迟10秒后关闭窗口
                return

        pixmap = self.convert_cv_qt(frame)  # 将处理后的帧转换为QPixmap
        self.image_label.setPixmap(pixmap)  # 显示带方框的图像


if __name__ == "__main__":
    app = QApplication([])
    window = FaceRecognitionApp()
    window.show()
    app.exec_()

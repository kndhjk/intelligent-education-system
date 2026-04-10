from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
import pymysql
import pymysql.cursors
from PyQt5.QtGui import QPixmap, QPainter, QCursor
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = ['Ubuntu', 'DejaVu Sans']
class StudentInfo(QWidget):
    def __init__(self,student_id):
        super().__init__()
        self.student_id = student_id
        self.initUI()
        print("student_info界面的student_id",student_id)
        self.scoreTable.setContextMenuPolicy(Qt.CustomContextMenu)
        self.scoreTable.customContextMenuRequested.connect(self.showContextMenu)


    def initUI(self):
        # 总布局
        layout = QVBoxLayout(self)


        # 个人信息区域
        personal_info_layout = QGridLayout()
        # 添加用于显示姓名和头像的小部件
        self.nameLabel = QLabel("姓名：")
        self.photoLabel = QLabel()
        layout.insertWidget(0, self.nameLabel)  # 插入姓名标签
        layout.insertWidget(1, self.photoLabel)  # 插入头像标签

        # 创建一个水平布局用于照片和文本说明
        photo_text_layout = QHBoxLayout()
        photo_text_layout.setSpacing(5)  # 减小头像和文本之间的间距

        self.photoLabel = QLabel()
        self.photoLabel.setFixedSize(80, 80)  # 设置头像的固定大小
        self.photoTextLabel = QLabel("这里是照片介绍文本")
        self.photoTextLabel.setWordWrap(True)  # 开启自动换行
        self.photoTextLabel.setAlignment(Qt.AlignTop)  # 文本顶部对齐

        photo_text_layout.addWidget(self.photoLabel)
        photo_text_layout.addWidget(self.photoTextLabel)

        # 将照片和文本布局添加到总布局
        layout.addLayout(photo_text_layout)

        self.uploadButton = QPushButton("上传头像", self)
        self.uploadButton.clicked.connect(self.uploadPhoto)
        layout.addWidget(self.uploadButton)

        # 添加个人信息标签和输入框
        personal_info_layout.addWidget(QLabel("考生身份证:"), 0, 0)
        self.idCardInput = QLineEdit()
        self.idCardInput.setReadOnly(True)  # 设置为只读
        personal_info_layout.addWidget(self.idCardInput, 0, 1)

        personal_info_layout.addWidget(QLabel("考试号:"), 1, 0)
        self.examNumberInput = QLineEdit()
        self.examNumberInput.setReadOnly(True)
        personal_info_layout.addWidget(self.examNumberInput, 1, 1)

        personal_info_layout.addWidget(QLabel("性别:"), 2, 0)
        self.genderInput = QLineEdit()
        self.genderInput.setReadOnly(True)
        personal_info_layout.addWidget(self.genderInput, 2, 1)

        personal_info_layout.addWidget(QLabel("生日:"), 3, 0)
        self.birthdayInput = QLineEdit()
        self.birthdayInput.setReadOnly(True)
        personal_info_layout.addWidget(self.birthdayInput, 3, 1)

        # 添加个人信息区域到总布局
        layout.addLayout(personal_info_layout)

        # 成绩信息区域
        self.scoreTable = QTableWidget()
        self.scoreTable.setColumnCount(4)  # 科目、分数、考试日期、考场信息
        self.scoreTable.setHorizontalHeaderLabels(["科目", "分数", "考试日期", "考场信息"])

        # 添加成绩信息区域到总布局
        layout.addWidget(self.scoreTable)

        self.setLayout(layout)

        # 设置固定大小
        self.setFixedSize(400, 500)

        # 加载学生信息
        self.loadStudentInfo()

    def uploadPhoto(self):
        # 打开文件选择对话框
        filename, _ = QFileDialog.getOpenFileName(self, "选择头像", "", "图片文件 (*.jpg *.jpeg *.png)")
        if filename:
            # 读取图片并转换为二进制
            with open(filename, 'rb') as file:
                binary_data = file.read()

            # 更新数据库
            self.updatePhotoInDatabase(binary_data)
            self.loadStudentPhoto()

    def loadStudentPhoto(self):
        db = pymysql.connect(
            host='localhost',
            user='root',
            password='mmmmmm',
            database='test',
            cursorclass=pymysql.cursors.DictCursor
        )
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT photo FROM examinfo WHERE stuid = %s", (self.student_id,))
                result = cursor.fetchone()
                if result and result['photo']:
                    photo_data = result['photo']
                    pixmap = QPixmap()
                    pixmap.loadFromData(photo_data)
                    self.setRoundedPhoto(pixmap.scaled(80, 80, Qt.KeepAspectRatio))
                else:
                    print("头像未找到或为空")
                    QMessageBox.information(self, "身份认证", "若考生基本信息尚未入库，则无法上载头像，其余无头像同学请自行上传")
        except pymysql.MySQLError as e:
            print(f"数据库错误: {e}")
        finally:
            db.close()

    def setRoundedPhoto(self, pixmap):
        # 创建一个和图片大小相同的透明图层
        mask = QPixmap(pixmap.size())
        mask.fill(Qt.transparent)

        # 在透明图层上绘制圆形
        painter = QPainter(mask)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(Qt.black)
        painter.drawEllipse(0, 0, mask.width(), mask.height())
        painter.end()

        # 应用遮罩
        pixmap.setMask(mask.createMaskFromColor(Qt.transparent))
        self.photoLabel.setPixmap(pixmap)

    def updatePhotoInDatabase(self, photo_data):
        db = pymysql.connect(host='localhost', user='root',password='mmmmmm', database='test')
        try:
            with db.cursor() as cursor:
                sql = "UPDATE examinfo SET photo = %s WHERE stuid = %s"
                cursor.execute(sql, (photo_data, self.student_id))
            db.commit()
        except pymysql.MySQLError as e:
            print(f"数据库错误: {e}")
        finally:
            db.close()

    def loadStudentScores(self):
        db = pymysql.connect(
            host='localhost',
            user='root',
            password='mmmmmm',
            database='test',
            cursorclass=pymysql.cursors.DictCursor
        )
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT subject, score, exam_date, exam_location FROM stuinfo_main WHERE stuid = %s ORDER BY exam_date", (self.student_id,))
                results = cursor.fetchall()
                if results:
                    self.scoreTable.setRowCount(len(results))
                    for i, row in enumerate(results):
                        self.scoreTable.setItem(i, 0, QTableWidgetItem(row['subject']))
                        self.scoreTable.setItem(i, 1, QTableWidgetItem(str(row['score'])))
                        self.scoreTable.setItem(i, 2, QTableWidgetItem(row['exam_date'].strftime("%Y-%m-%d")))
                        self.scoreTable.setItem(i, 3, QTableWidgetItem(row['exam_location']))
                else:
                    # 数据库中没有找到信息，显示提示信息
                    self.scoreTable.setRowCount(1)
                    self.scoreTable.setItem(0, 0, QTableWidgetItem("具体信息暂未入库，请耐心等待"))
        except pymysql.MySQLError as e:
            print(f"数据库错误: {e}")
        finally:
            db.close()

    def loadStudentInfo(self):
        db = pymysql.connect(
            host='localhost',
            user='root',
            password='mmmmmm',
            database='test',
            cursorclass=pymysql.cursors.DictCursor  # 指定 cursorclass
        )
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT * FROM examinfo WHERE stuid = %s", (self.student_id,))
                result = cursor.fetchone()
                if result:
                    self.idCardInput.setText(result['id_card'])
                    self.examNumberInput.setText(result['exam_number'])
                    self.genderInput.setText(result['gender'])

                    # 格式化日期并设置
                    if result['birthday']:
                        birthday_str = result['birthday'].strftime("%Y-%m-%d")
                        self.birthdayInput.setText(birthday_str)
                    else:
                        self.birthdayInput.setText("")

                    self.nameLabel.setText("姓名：" + result['name'])
                    # ... 处理头像和其他信息 ...
                    # 更新介绍信息
                    if result['introduction']:
                        self.photoTextLabel.setText(result['introduction'])
                    else:
                        self.photoTextLabel.setText("暂无介绍信息")

                    self.loadStudentPhoto()
                    # 加载学生的成绩信息
                    self.loadStudentScores()
                else:
                    # 查询结果为空，显示提示框
                    QMessageBox.information(self, "信息", "暂未获取信息，请等待教师录入")

        except pymysql.MySQLError as e:
            print(f"数据库错误: {e}")
        finally:
            db.close()

    def showContextMenu(self, position):
        menu = QMenu()
        viewRankAction = menu.addAction("查看排名")
        action = menu.exec_(self.scoreTable.viewport().mapToGlobal(position))
        if action == viewRankAction:
            self.viewRanking()

    def viewRanking(self):
        selectedItems = self.scoreTable.selectedItems()
        if not selectedItems:
            QMessageBox.information(self, "提示", "请先选择一行")
            return
        selectedRow = selectedItems[0].row()
        subject = self.scoreTable.item(selectedRow, 0).text()

        # 弹出对话框让用户选择查看方式和比较对象
        dialog = QDialog(self)
        layout = QVBoxLayout(dialog)
        pieChartButton = QPushButton("饼图(饼图只能显示全班数据)")
        lineChartButton = QPushButton("折线图(可选自己或全班)")
        selfButton = QPushButton("自己")
        classButton = QPushButton("全班")

        layout.addWidget(QLabel("选择查看方式:"))
        layout.addWidget(pieChartButton)
        layout.addWidget(lineChartButton)
        layout.addWidget(QLabel("选择比较对象:"))
        layout.addWidget(selfButton)
        layout.addWidget(classButton)

        #让按钮点击后先关闭对话框，然后展示图表
        pieChartButton.clicked.connect(lambda: (dialog.accept(), self.showPieChart(subject)))
        lineChartButton.clicked.connect(lambda: (dialog.accept(), self.showLineChart(subject, "self")))
        classButton.clicked.connect(lambda: (dialog.accept(), self.showLineChart(subject, "class")))

        dialog.exec_()

    def showPieChart(self, subject):
        try:
            db = pymysql.connect(host='localhost', user='root',password='mmmmmm', db='test', charset='utf8mb4')
            cursor = db.cursor()

            # 获取该学生该科目的平均分
            cursor.execute("SELECT AVG(score) FROM stuinfo_main WHERE stuid=%s AND subject=%s",
                           (self.student_id, subject))
            student_avg = cursor.fetchone()[0]

            # 获取班级该科目的平均分
            cursor.execute("SELECT AVG(score) FROM stuinfo_main WHERE subject=%s", (subject,))
            class_avg = cursor.fetchone()[0]

            # 获取该学生最近一次考试的分数、日期和考场
            cursor.execute("""SELECT score, exam_date, exam_location 
                              FROM stuinfo_main 
                              WHERE stuid=%s AND subject=%s 
                              ORDER BY exam_date DESC LIMIT 1""", (self.student_id, subject))
            latest_score, latest_exam_date, latest_exam_location = cursor.fetchone()

            # 绘制图表
            plt.figure(figsize=(12, 6))

            # 饼图1：个人平均分与满分100的对比
            labels = ['个人平均分: {:.2f}分'.format(student_avg), '剩余分数']
            sizes = [student_avg, 100 - student_avg]
            plt.subplot(2, 2, 1)
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
            plt.title(f'{subject} 个人平均分对比满分')

            # 饼图2：最近一次考试分数与满分100的对比
            labels = [f'最近一次考试分数:{latest_score}分\n({latest_exam_date}，考场{latest_exam_location})', '剩余分数']
            sizes = [latest_score, 100 - latest_score]
            plt.subplot(2, 2, 2)
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
            plt.title(f'{subject} 最近一次考试分数对比满分')

            # 饼图3：班级平均分与满分100的对比
            labels = ['班级平均分', '剩余分数']
            sizes = [class_avg, 100 - class_avg]
            plt.subplot(2, 2, 3)
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
            plt.title(f'{subject} 班级平均分对比满分')

            # 饼图4：个人平均分与班级平均分的对比
            if student_avg >= class_avg:
                labels = ['超过班级平均分 个人平均分: {:.2f}分'.format(student_avg), '班级平均分: {:.2f}分'.format(class_avg)]
                sizes = [student_avg, class_avg]
            else:
                labels = ['落后班级平均分 个人平均分: {:.2f}分'.format(student_avg), '班级平均分: {:.2f}分'.format(class_avg)]
                sizes = [100 - student_avg, class_avg]
            plt.subplot(2, 2, 4)
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
            plt.title(f'{subject} 个人与班级平均分对比')

            plt.tight_layout()
            plt.show()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"绘制饼图时发生错误: {e}")
        finally:
            db.close()

    def showLineChart(self, subject, compare):
        # 连接数据库
        db = pymysql.connect(host='localhost', user='root',password='mmmmmm', db='test', charset='utf8mb4',
                             cursorclass=pymysql.cursors.DictCursor)
        cursor = db.cursor()

        try:
            if compare == "self":
                # 查询个人的成绩变化
                cursor.execute(
                    "SELECT exam_date, score FROM stuinfo_main WHERE stuid=%s AND subject=%s ORDER BY exam_date",
                    (self.student_id, subject))
                data = cursor.fetchall()

                dates = [d['exam_date'].strftime("%Y-%m-%d") for d in data]
                scores = [d['score'] for d in data]

                # 绘制个人成绩变化折线图
                plt.figure(figsize=(10, 6))
                plt.plot(dates, scores, marker='o', linestyle='-', color='blue', label='个人成绩')
                plt.title(f'{subject} 成绩变化')
                plt.xlabel('日期')
                plt.ylabel('分数')
                plt.xticks(rotation=45)
                plt.legend()
                plt.tight_layout()
                plt.show()

            elif compare == "class":
                # 查询个人的成绩变化
                cursor.execute(
                    "SELECT exam_date, score FROM stuinfo_main WHERE stuid=%s AND subject=%s ORDER BY exam_date",
                    (self.student_id, subject))
                personal_data = cursor.fetchall()

                personal_dates = [d['exam_date'].strftime("%Y-%m-%d") for d in personal_data]
                personal_scores = [d['score'] for d in personal_data]

                # 查询班级平均成绩变化
                cursor.execute(
                    "SELECT exam_date, AVG(score) as avg_score FROM stuinfo_main WHERE subject=%s GROUP BY exam_date ORDER BY exam_date",
                    (subject,))
                class_data = cursor.fetchall()

                class_dates = [d['exam_date'].strftime("%Y-%m-%d") for d in class_data]
                class_avg_scores = [d['avg_score'] for d in class_data]

                # 绘制个人成绩与班级平均成绩对比的折线图
                plt.figure(figsize=(10, 6))
                plt.plot(personal_dates, personal_scores, marker='o', linestyle='-', color='blue', label='个人成绩')
                plt.plot(class_dates, class_avg_scores, marker='s', linestyle='--', color='red', label='班级平均分')
                plt.title(f'{subject} 成绩变化与班级平均分对比')
                plt.xlabel('日期')
                plt.ylabel('分数')
                plt.xticks(rotation=45)
                plt.legend()
                plt.tight_layout()
                plt.show()

        except Exception as e:
            QMessageBox.critical(self, "错误", f"绘制折线图时发生错误: {e}")
        finally:
            db.close()








import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QListWidget, QVBoxLayout, QWidget, QLineEdit, QPushButton, QLabel
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from io import BytesIO

API_KEY = '7931ec38ad974464980d32dacdb915ed'
SEARCH_URL = "https://api.spoonacular.com/recipes/complexSearch"
RECIPE_INFO_URL = "https://api.spoonacular.com/recipes/{id}/information"

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('中文美食食谱搜索')
        self.setGeometry(100, 100, 800, 600)

        # Layout and widget setup
        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)
        layout = QVBoxLayout(centralWidget)

        self.searchBar = QLineEdit(self)
        self.searchBar.setPlaceholderText("输入美食名称进行搜索")
        self.searchButton = QPushButton("搜索", self)
        self.searchButton.clicked.connect(self.searchRecipes)

        self.recipeList = QListWidget(self)
        self.recipeList.itemActivated.connect(self.loadRecipeInfo)

        layout.addWidget(self.searchBar)
        layout.addWidget(self.searchButton)
        layout.addWidget(self.recipeList)

        # Load initial data
        self.loadInitialRecipes()

    def loadInitialRecipes(self, query="中文美食"):
        params = {
            'apiKey': API_KEY,
            'query': query,
            'number': 10,
            'addRecipeInformation': False,
            'language': 'zh'
        }
        response = requests.get(SEARCH_URL, params=params)
        data = response.json()

        for recipe in data.get('results', []):
            self.recipeList.addItem(recipe['title'])

    def searchRecipes(self):
        query = self.searchBar.text()
        if not query:
            self.loadInitialRecipes()
        else:
            self.loadInitialRecipes(query=query)

    def loadRecipeInfo(self, item):
        title = item.text()
        recipe_id = [recipe['id'] for recipe in self.current_recipes if recipe['title'] == title][0]
        response = requests.get(RECIPE_INFO_URL.format(id=recipe_id), params={'apiKey': API_KEY})
        recipe_data = response.json()

        # Create a new window to display recipe information
        self.infoWindow = QWidget()
        self.infoWindow.setWindowTitle(title)
        layout = QVBoxLayout(self.infoWindow)

        label = QLabel("食谱详情:", self.infoWindow)
        text = QLabel(recipe_data['instructions'], self.infoWindow)
        text.setWordWrap(True)

        layout.addWidget(label)
        layout.addWidget(text)

        self.infoWindow.setGeometry(300, 300, 400, 300)
        self.infoWindow.show()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = MainWindow()
    ex.show()
    sys.exit(app.exec_())

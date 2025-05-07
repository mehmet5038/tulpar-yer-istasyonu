import sys
from PyQt5.QtWidgets import QApplication, QWidget
from ui.form import Ui_centralwidget


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_centralwidget()
        self.ui.setupUi(self)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

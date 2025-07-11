import sys
import os
from PyQt5.QtCore import QCoreApplication, Qt
from PyQt5.QtWidgets import QApplication

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main_window import MainWindow

# Harita için gerekli Qt ayarı
QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

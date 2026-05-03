#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from ui.main_window import MainWindow
from config.settings import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.setWindowTitle(APP_NAME)
    window.setMinimumSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()

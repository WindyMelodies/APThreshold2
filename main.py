# -*- coding: UTF-8 -*
"""
Main module to initialize and run APThreshold 2
"""
import os
import sys
import logging
import matplotlib
matplotlib.use('qtagg')
import matplotlib.style as mplstyle
mplstyle.use('fast')
matplotlib.rcParams['path.simplify'] = True
matplotlib.rcParams['path.simplify_threshold'] = 1.0
matplotlib.rcParams['agg.path.chunksize'] = 10000
from matplotlib import pyplot as plt
from PySide6.QtWidgets import QApplication, QStyleFactory
from ui.main_window import MainWindow


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)

    # Configure matplotlib plot parameters
    plt.rcParams['font.size'] = 10
    plt.rcParams['font.sans-serif'] = ['Times New Roman']
    plt.rcParams['savefig.dpi'] = 300

    # Launch APThreshold 2 application
    app = QApplication(sys.argv)
    app.setStyle(QStyleFactory.create("windowsvista"))
    w = MainWindow()
    w.show()
    app.exec()

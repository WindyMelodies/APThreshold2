# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'auto_extract_AP_window.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDoubleSpinBox, QGridLayout, QLabel,
    QPushButton, QSizePolicy, QSpinBox, QWidget)
import apprcc_rc

class Ui_auto_axtract_single_aps_window(object):
    def setupUi(self, auto_axtract_single_aps_window):
        if not auto_axtract_single_aps_window.objectName():
            auto_axtract_single_aps_window.setObjectName(u"auto_axtract_single_aps_window")
        auto_axtract_single_aps_window.resize(400, 212)
        icon = QIcon()
        icon.addFile(u":/APThrehold_icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        auto_axtract_single_aps_window.setWindowIcon(icon)
        self.gridLayout = QGridLayout(auto_axtract_single_aps_window)
        self.gridLayout.setObjectName(u"gridLayout")
        self.cancel_pushButton = QPushButton(auto_axtract_single_aps_window)
        self.cancel_pushButton.setObjectName(u"cancel_pushButton")

        self.gridLayout.addWidget(self.cancel_pushButton, 4, 1, 1, 1)

        self.label_4 = QLabel(auto_axtract_single_aps_window)
        self.label_4.setObjectName(u"label_4")

        self.gridLayout.addWidget(self.label_4, 1, 0, 1, 1)

        self.doubleSpinBox_repolarization_length = QDoubleSpinBox(auto_axtract_single_aps_window)
        self.doubleSpinBox_repolarization_length.setObjectName(u"doubleSpinBox_repolarization_length")
        self.doubleSpinBox_repolarization_length.setMaximum(10000.000000000000000)
        self.doubleSpinBox_repolarization_length.setValue(5.000000000000000)

        self.gridLayout.addWidget(self.doubleSpinBox_repolarization_length, 2, 1, 1, 1)

        self.doubleSpinBox_height = QDoubleSpinBox(auto_axtract_single_aps_window)
        self.doubleSpinBox_height.setObjectName(u"doubleSpinBox_height")
        self.doubleSpinBox_height.setMinimum(-1000.000000000000000)
        self.doubleSpinBox_height.setMaximum(1000.000000000000000)
        self.doubleSpinBox_height.setValue(-10.000000000000000)

        self.gridLayout.addWidget(self.doubleSpinBox_height, 0, 1, 1, 1)

        self.ok_pushButton = QPushButton(auto_axtract_single_aps_window)
        self.ok_pushButton.setObjectName(u"ok_pushButton")

        self.gridLayout.addWidget(self.ok_pushButton, 4, 0, 1, 1)

        self.label_5 = QLabel(auto_axtract_single_aps_window)
        self.label_5.setObjectName(u"label_5")

        self.gridLayout.addWidget(self.label_5, 2, 0, 1, 1)

        self.label = QLabel(auto_axtract_single_aps_window)
        self.label.setObjectName(u"label")

        self.gridLayout.addWidget(self.label, 0, 0, 1, 1)

        self.doubleSpinBox_depolarization_length = QDoubleSpinBox(auto_axtract_single_aps_window)
        self.doubleSpinBox_depolarization_length.setObjectName(u"doubleSpinBox_depolarization_length")
        self.doubleSpinBox_depolarization_length.setMaximum(10000.000000000000000)
        self.doubleSpinBox_depolarization_length.setValue(5.000000000000000)

        self.gridLayout.addWidget(self.doubleSpinBox_depolarization_length, 1, 1, 1, 1)

        self.label_2 = QLabel(auto_axtract_single_aps_window)
        self.label_2.setObjectName(u"label_2")

        self.gridLayout.addWidget(self.label_2, 3, 0, 1, 1)

        self.spinBox_skip_first_n_spikes = QSpinBox(auto_axtract_single_aps_window)
        self.spinBox_skip_first_n_spikes.setObjectName(u"spinBox_skip_first_n_spikes")
        self.spinBox_skip_first_n_spikes.setMaximum(1000000)

        self.gridLayout.addWidget(self.spinBox_skip_first_n_spikes, 3, 1, 1, 1)


        self.retranslateUi(auto_axtract_single_aps_window)

        QMetaObject.connectSlotsByName(auto_axtract_single_aps_window)
    # setupUi

    def retranslateUi(self, auto_axtract_single_aps_window):
        auto_axtract_single_aps_window.setWindowTitle(QCoreApplication.translate("auto_axtract_single_aps_window", u"AP extraction configuration", None))
        self.cancel_pushButton.setText(QCoreApplication.translate("auto_axtract_single_aps_window", u"Cancel", None))
        self.label_4.setText(QCoreApplication.translate("auto_axtract_single_aps_window", u"Depolarization length (ms)", None))
        self.ok_pushButton.setText(QCoreApplication.translate("auto_axtract_single_aps_window", u"OK", None))
        self.label_5.setText(QCoreApplication.translate("auto_axtract_single_aps_window", u"Repolarization length (ms)", None))
        self.label.setText(QCoreApplication.translate("auto_axtract_single_aps_window", u"Peak (mV)", None))
        self.label_2.setText(QCoreApplication.translate("auto_axtract_single_aps_window", u"Exclude first N spikes", None))
    # retranslateUi


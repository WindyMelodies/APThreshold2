# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'batch_import_widget.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QGridLayout, QGroupBox,
    QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QProgressBar, QPushButton, QSizePolicy,
    QSpacerItem, QSpinBox, QWidget)
import apprcc_rc

class Ui_batch_import_widget(object):
    def setupUi(self, batch_import_widget):
        if not batch_import_widget.objectName():
            batch_import_widget.setObjectName(u"batch_import_widget")
        batch_import_widget.resize(751, 451)
        icon = QIcon()
        icon.addFile(u":/APThrehold_icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        batch_import_widget.setWindowIcon(icon)
        self.gridLayout_3 = QGridLayout(batch_import_widget)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.lbl_status = QLabel(batch_import_widget)
        self.lbl_status.setObjectName(u"lbl_status")

        self.gridLayout_3.addWidget(self.lbl_status, 3, 0, 1, 3)

        self.groupBox = QGroupBox(batch_import_widget)
        self.groupBox.setObjectName(u"groupBox")
        self.groupBox.setMaximumSize(QSize(200, 16777215))
        self.groupBox.setStyleSheet(u"QGroupBox {\n"
"    border: 2px solid #829aa0; /* \u8bbe\u7f6e2px\u7684\u8fb9\u6846\u989c\u8272 */\n"
"    border-radius: 5px;        /* \u8bbe\u7f6e\u5706\u89d2 */\n"
"    margin-top: 10px;          /* \u6807\u9898\u4e0e\u5185\u5bb9\u7684\u8ddd\u79bb */\n"
"}\n"
"\n"
"QGroupBox::title {\n"
"    subcontrol-origin: margin;  /* \u6807\u9898\u7684\u6765\u6e90 */\n"
"    subcontrol-position: top left; /* \u6807\u9898\u4f4d\u7f6e */\n"
"    padding: 0 3px;  /* \u4e3a\u6807\u9898\u6dfb\u52a0\u5de6\u53f3\u5185\u8fb9\u8ddd */\n"
" \n"
"    color: black;             /* \u6807\u9898\u7684\u6587\u5b57\u989c\u8272 */\n"
"    font-weight: bold;          /* \u6807\u9898\u7684\u52a0\u7c97 */\n"
"}")
        self.gridLayout = QGridLayout(self.groupBox)
        self.gridLayout.setObjectName(u"gridLayout")
        self.lbl_signal_unit = QLabel(self.groupBox)
        self.lbl_signal_unit.setObjectName(u"lbl_signal_unit")

        self.gridLayout.addWidget(self.lbl_signal_unit, 2, 0, 1, 1)

        self.lbl_sampling_rate = QLabel(self.groupBox)
        self.lbl_sampling_rate.setObjectName(u"lbl_sampling_rate")

        self.gridLayout.addWidget(self.lbl_sampling_rate, 0, 0, 1, 1)

        self.cb_unit = QComboBox(self.groupBox)
        self.cb_unit.addItem("")
        self.cb_unit.addItem("")
        self.cb_unit.setObjectName(u"cb_unit")

        self.gridLayout.addWidget(self.cb_unit, 3, 0, 1, 1)

        self.verticalSpacer = QSpacerItem(20, 169, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer, 4, 0, 1, 1)

        self.spinBox_freq = QSpinBox(self.groupBox)
        self.spinBox_freq.setObjectName(u"spinBox_freq")
        self.spinBox_freq.setMinimum(1)
        self.spinBox_freq.setMaximum(9999)
        self.spinBox_freq.setValue(40)

        self.gridLayout.addWidget(self.spinBox_freq, 1, 0, 1, 1)


        self.gridLayout_3.addWidget(self.groupBox, 1, 0, 1, 1)

        self.groupBox_2 = QGroupBox(batch_import_widget)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.groupBox_2.setStyleSheet(u"QGroupBox {\n"
"    border: 2px solid #829aa0; /* \u8bbe\u7f6e2px\u7684\u8fb9\u6846\u989c\u8272 */\n"
"    border-radius: 5px;        /* \u8bbe\u7f6e\u5706\u89d2 */\n"
"    margin-top: 10px;          /* \u6807\u9898\u4e0e\u5185\u5bb9\u7684\u8ddd\u79bb */\n"
"}\n"
"\n"
"QGroupBox::title {\n"
"    subcontrol-origin: margin;  /* \u6807\u9898\u7684\u6765\u6e90 */\n"
"    subcontrol-position: top left; /* \u6807\u9898\u4f4d\u7f6e */\n"
"    padding: 0 3px;  /* \u4e3a\u6807\u9898\u6dfb\u52a0\u5de6\u53f3\u5185\u8fb9\u8ddd */\n"
" \n"
"    color: black;             /* \u6807\u9898\u7684\u6587\u5b57\u989c\u8272 */\n"
"    font-weight: bold;          /* \u6807\u9898\u7684\u52a0\u7c97 */\n"
"}")
        self.gridLayout_2 = QGridLayout(self.groupBox_2)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.list_widget = QListWidget(self.groupBox_2)
        self.list_widget.setObjectName(u"list_widget")

        self.gridLayout_2.addWidget(self.list_widget, 1, 0, 1, 2)

        self.btn_all = QPushButton(self.groupBox_2)
        self.btn_all.setObjectName(u"btn_all")

        self.gridLayout_2.addWidget(self.btn_all, 2, 0, 1, 1)

        self.btn_none = QPushButton(self.groupBox_2)
        self.btn_none.setObjectName(u"btn_none")

        self.gridLayout_2.addWidget(self.btn_none, 2, 1, 1, 1)


        self.gridLayout_3.addWidget(self.groupBox_2, 1, 1, 1, 2)

        self.btn_browse = QPushButton(batch_import_widget)
        self.btn_browse.setObjectName(u"btn_browse")

        self.gridLayout_3.addWidget(self.btn_browse, 0, 2, 1, 1)

        self.txt_path = QLineEdit(batch_import_widget)
        self.txt_path.setObjectName(u"txt_path")
        self.txt_path.setReadOnly(True)

        self.gridLayout_3.addWidget(self.txt_path, 0, 0, 1, 2)

        self.bottomHorizontalLayout = QHBoxLayout()
        self.bottomHorizontalLayout.setObjectName(u"bottomHorizontalLayout")
        self.bottomSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.bottomHorizontalLayout.addItem(self.bottomSpacer)

        self.btn_start = QPushButton(batch_import_widget)
        self.btn_start.setObjectName(u"btn_start")
        self.btn_start.setEnabled(False)

        self.bottomHorizontalLayout.addWidget(self.btn_start)

        self.btn_close = QPushButton(batch_import_widget)
        self.btn_close.setObjectName(u"btn_close")

        self.bottomHorizontalLayout.addWidget(self.btn_close)


        self.gridLayout_3.addLayout(self.bottomHorizontalLayout, 4, 0, 1, 3)

        self.progress_bar = QProgressBar(batch_import_widget)
        self.progress_bar.setObjectName(u"progress_bar")
        self.progress_bar.setValue(0)

        self.gridLayout_3.addWidget(self.progress_bar, 2, 0, 1, 3)


        self.retranslateUi(batch_import_widget)

        QMetaObject.connectSlotsByName(batch_import_widget)
    # setupUi

    def retranslateUi(self, batch_import_widget):
        batch_import_widget.setWindowTitle(QCoreApplication.translate("batch_import_widget", u"Batch import", None))
        self.lbl_status.setText(QCoreApplication.translate("batch_import_widget", u"Awaiting directory mapping...", None))
        self.groupBox.setTitle(QCoreApplication.translate("batch_import_widget", u"Acquisition parameters", None))
        self.lbl_signal_unit.setText(QCoreApplication.translate("batch_import_widget", u"Voltage unit:", None))
        self.lbl_sampling_rate.setText(QCoreApplication.translate("batch_import_widget", u"Sampling rate (kHz):", None))
        self.cb_unit.setItemText(0, QCoreApplication.translate("batch_import_widget", u"mV", None))
        self.cb_unit.setItemText(1, QCoreApplication.translate("batch_import_widget", u"V", None))

        self.groupBox_2.setTitle(QCoreApplication.translate("batch_import_widget", u"Detected compatible files", None))
        self.btn_all.setText(QCoreApplication.translate("batch_import_widget", u"Select all", None))
        self.btn_none.setText(QCoreApplication.translate("batch_import_widget", u"Deselect all", None))
        self.btn_browse.setText(QCoreApplication.translate("batch_import_widget", u"Browse...", None))
        self.txt_path.setPlaceholderText(QCoreApplication.translate("batch_import_widget", u"Select the target directory containing recordings...", None))
        self.btn_start.setText(QCoreApplication.translate("batch_import_widget", u" Import", None))
        self.btn_close.setText(QCoreApplication.translate("batch_import_widget", u"Cancel", None))
    # retranslateUi


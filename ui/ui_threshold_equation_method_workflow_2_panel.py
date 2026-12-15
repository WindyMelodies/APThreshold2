# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'threshold_equation_method_workflow_2_panel.ui'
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
    QLineEdit, QPushButton, QRadioButton, QSizePolicy,
    QWidget)
import apprcc_rc

class Ui_workflow_2_panel(object):
    def setupUi(self, workflow_2_panel):
        if not workflow_2_panel.objectName():
            workflow_2_panel.setObjectName(u"workflow_2_panel")
        workflow_2_panel.resize(283, 336)
        workflow_2_panel.setStyleSheet(u"QGroupBox {\n"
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
"}\n"
"\n"
"")
        self.gridLayout = QGridLayout(workflow_2_panel)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setHorizontalSpacing(6)
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.pushButton_browse_gi = QPushButton(workflow_2_panel)
        self.pushButton_browse_gi.setObjectName(u"pushButton_browse_gi")

        self.gridLayout.addWidget(self.pushButton_browse_gi, 4, 1, 1, 1)

        self.doubleSpinBox_VT = QDoubleSpinBox(workflow_2_panel)
        self.doubleSpinBox_VT.setObjectName(u"doubleSpinBox_VT")
        self.doubleSpinBox_VT.setMinimum(-100.000000000000000)
        self.doubleSpinBox_VT.setValue(-60.000000000000000)

        self.gridLayout.addWidget(self.doubleSpinBox_VT, 0, 1, 1, 1)

        self.label_2 = QLabel(workflow_2_panel)
        self.label_2.setObjectName(u"label_2")

        self.gridLayout.addWidget(self.label_2, 1, 0, 1, 1)

        self.label_3 = QLabel(workflow_2_panel)
        self.label_3.setObjectName(u"label_3")

        self.gridLayout.addWidget(self.label_3, 3, 0, 1, 1)

        self.label = QLabel(workflow_2_panel)
        self.label.setObjectName(u"label")

        self.gridLayout.addWidget(self.label, 0, 0, 1, 1)

        self.label_4 = QLabel(workflow_2_panel)
        self.label_4.setObjectName(u"label_4")

        self.gridLayout.addWidget(self.label_4, 5, 0, 1, 1)

        self.radioButton_h = QRadioButton(workflow_2_panel)
        self.radioButton_h.setObjectName(u"radioButton_h")
        self.radioButton_h.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.radioButton_h.setChecked(False)
        self.radioButton_h.setAutoExclusive(False)

        self.gridLayout.addWidget(self.radioButton_h, 5, 1, 1, 1)

        self.label_5 = QLabel(workflow_2_panel)
        self.label_5.setObjectName(u"label_5")

        self.gridLayout.addWidget(self.label_5, 2, 0, 1, 1)

        self.radioButton_gi = QRadioButton(workflow_2_panel)
        self.radioButton_gi.setObjectName(u"radioButton_gi")
        self.radioButton_gi.setChecked(False)
        self.radioButton_gi.setAutoExclusive(False)

        self.gridLayout.addWidget(self.radioButton_gi, 3, 1, 1, 1)

        self.doubleSpinBox_ka = QDoubleSpinBox(workflow_2_panel)
        self.doubleSpinBox_ka.setObjectName(u"doubleSpinBox_ka")
        self.doubleSpinBox_ka.setMinimum(-100.000000000000000)
        self.doubleSpinBox_ka.setValue(4.620000000000000)

        self.gridLayout.addWidget(self.doubleSpinBox_ka, 1, 1, 1, 1)

        self.pushButton_run = QPushButton(workflow_2_panel)
        self.pushButton_run.setObjectName(u"pushButton_run")

        self.gridLayout.addWidget(self.pushButton_run, 7, 0, 1, 2)

        self.pushButton_browse_h = QPushButton(workflow_2_panel)
        self.pushButton_browse_h.setObjectName(u"pushButton_browse_h")

        self.gridLayout.addWidget(self.pushButton_browse_h, 6, 1, 1, 1)

        self.doubleSpinBox_gl = QDoubleSpinBox(workflow_2_panel)
        self.doubleSpinBox_gl.setObjectName(u"doubleSpinBox_gl")
        self.doubleSpinBox_gl.setMaximum(1000000.000000000000000)

        self.gridLayout.addWidget(self.doubleSpinBox_gl, 2, 1, 1, 1)

        self.lineEdit_gi_path = QLineEdit(workflow_2_panel)
        self.lineEdit_gi_path.setObjectName(u"lineEdit_gi_path")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.lineEdit_gi_path.sizePolicy().hasHeightForWidth())
        self.lineEdit_gi_path.setSizePolicy(sizePolicy)
        self.lineEdit_gi_path.setReadOnly(True)

        self.gridLayout.addWidget(self.lineEdit_gi_path, 4, 0, 1, 1)

        self.lineEdit_h_path = QLineEdit(workflow_2_panel)
        self.lineEdit_h_path.setObjectName(u"lineEdit_h_path")
        sizePolicy.setHeightForWidth(self.lineEdit_h_path.sizePolicy().hasHeightForWidth())
        self.lineEdit_h_path.setSizePolicy(sizePolicy)
        self.lineEdit_h_path.setReadOnly(True)

        self.gridLayout.addWidget(self.lineEdit_h_path, 6, 0, 1, 1)


        self.retranslateUi(workflow_2_panel)

        QMetaObject.connectSlotsByName(workflow_2_panel)
    # setupUi

    def retranslateUi(self, workflow_2_panel):
        workflow_2_panel.setWindowTitle(QCoreApplication.translate("workflow_2_panel", u"Workflow 1", None))
        self.pushButton_browse_gi.setText(QCoreApplication.translate("workflow_2_panel", u"Browse...", None))
        self.label_2.setText(QCoreApplication.translate("workflow_2_panel", u"<i style=\"font-family: 'Times New Roman', Times, serif;\">k<sub>a</sub></i> (mV)", None))
        self.label_3.setText(QCoreApplication.translate("workflow_2_panel", u"<html><head/><body><p> \u03a3<i style=\"font-family: 'Times New Roman', Times, serif;\">g<sub>i</sub></i> (mS/cm<span style=\" vertical-align:super;\">2</span>)</p></body></html>", None))
        self.label.setText(QCoreApplication.translate("workflow_2_panel", u"<i style=\"font-family: 'Times New Roman', Times, serif;\">V<sub>T</sub></i> (mV)", None))
        self.label_4.setText(QCoreApplication.translate("workflow_2_panel", u"<html><head/><body><p> <i style=\"font-family: 'Times New Roman', Times, serif;\">h</i></p></body></html>", None))
        self.radioButton_h.setText("")
        self.label_5.setText(QCoreApplication.translate("workflow_2_panel", u"<html><head/><body><p> <i style=\"font-family: 'Times New Roman', Times, serif;\">g<sub>L</sub></i> (mS/cm<span style=\" vertical-align:super;\">2</span>)</p></body></html>", None))
        self.radioButton_gi.setText("")
        self.pushButton_run.setText(QCoreApplication.translate("workflow_2_panel", u"Run", None))
        self.pushButton_browse_h.setText(QCoreApplication.translate("workflow_2_panel", u"Browse...", None))
        self.lineEdit_gi_path.setText("")
        self.lineEdit_gi_path.setPlaceholderText(QCoreApplication.translate("workflow_2_panel", u"Select \u03a3gi data file ...", None))
        self.lineEdit_h_path.setText("")
        self.lineEdit_h_path.setPlaceholderText(QCoreApplication.translate("workflow_2_panel", u"Select h data file ...", None))
    # retranslateUi


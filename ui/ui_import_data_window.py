# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'import_data_window.ui'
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
from PySide6.QtWidgets import (QApplication, QGridLayout, QGroupBox, QListWidget,
    QListWidgetItem, QPushButton, QSizePolicy, QVBoxLayout,
    QWidget)

class Ui_import_datas_widget(object):
    def setupUi(self, import_datas_widget):
        if not import_datas_widget.objectName():
            import_datas_widget.setObjectName(u"import_datas_widget")
        import_datas_widget.resize(297, 469)
        import_datas_widget.setAcceptDrops(True)
        self.verticalLayout_physiological_datas_widget = QVBoxLayout(import_datas_widget)
        self.verticalLayout_physiological_datas_widget.setSpacing(2)
        self.verticalLayout_physiological_datas_widget.setObjectName(u"verticalLayout_physiological_datas_widget")
        self.verticalLayout_physiological_datas_widget.setContentsMargins(3, 3, 3, 3)
        self.groupBox_import_abf_file = QGroupBox(import_datas_widget)
        self.groupBox_import_abf_file.setObjectName(u"groupBox_import_abf_file")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.groupBox_import_abf_file.sizePolicy().hasHeightForWidth())
        self.groupBox_import_abf_file.setSizePolicy(sizePolicy)
        self.groupBox_import_abf_file.setMaximumSize(QSize(16777215, 16777215))
        self.groupBox_import_abf_file.setStyleSheet(u"QGroupBox {\n"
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
        self.gridLayout_2 = QGridLayout(self.groupBox_import_abf_file)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.pushButton_batch_import = QPushButton(self.groupBox_import_abf_file)
        self.pushButton_batch_import.setObjectName(u"pushButton_batch_import")

        self.gridLayout_2.addWidget(self.pushButton_batch_import, 0, 0, 1, 1)


        self.verticalLayout_physiological_datas_widget.addWidget(self.groupBox_import_abf_file)

        self.groupBox = QGroupBox(import_datas_widget)
        self.groupBox.setObjectName(u"groupBox")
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
        self.gridLayout.setContentsMargins(0, 9, 0, 0)
        self.listWidget_imported_recordings = QListWidget(self.groupBox)
        self.listWidget_imported_recordings.setObjectName(u"listWidget_imported_recordings")

        self.gridLayout.addWidget(self.listWidget_imported_recordings, 0, 0, 1, 1)


        self.verticalLayout_physiological_datas_widget.addWidget(self.groupBox)


        self.retranslateUi(import_datas_widget)

        QMetaObject.connectSlotsByName(import_datas_widget)
    # setupUi

    def retranslateUi(self, import_datas_widget):
        import_datas_widget.setWindowTitle(QCoreApplication.translate("import_datas_widget", u"Form", None))
        self.groupBox_import_abf_file.setTitle(QCoreApplication.translate("import_datas_widget", u"Spike train import", None))
        self.pushButton_batch_import.setText(QCoreApplication.translate("import_datas_widget", u"Batch import", None))
        self.groupBox.setTitle(QCoreApplication.translate("import_datas_widget", u"Imported recordings", None))
    # retranslateUi


# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'batch_progress_dialog.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QGridLayout, QHBoxLayout,
    QLabel, QProgressBar, QPushButton, QSizePolicy,
    QSpacerItem, QWidget)
import apprcc_rc

class Ui_BatchProgressDialog(object):
    def setupUi(self, BatchProgressDialog):
        if not BatchProgressDialog.objectName():
            BatchProgressDialog.setObjectName(u"BatchProgressDialog")
        BatchProgressDialog.resize(376, 146)
        icon = QIcon()
        icon.addFile(u":/APThrehold_icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        BatchProgressDialog.setWindowIcon(icon)
        self.gridLayout = QGridLayout(BatchProgressDialog)
        self.gridLayout.setObjectName(u"gridLayout")
        self.label_batch_info = QLabel(BatchProgressDialog)
        self.label_batch_info.setObjectName(u"label_batch_info")
        self.label_batch_info.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout.addWidget(self.label_batch_info, 0, 0, 1, 1)

        self.progress_bar = QProgressBar(BatchProgressDialog)
        self.progress_bar.setObjectName(u"progress_bar")
        self.progress_bar.setValue(0)

        self.gridLayout.addWidget(self.progress_bar, 1, 0, 1, 1)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_2.addItem(self.horizontalSpacer)

        self.pushButton = QPushButton(BatchProgressDialog)
        self.pushButton.setObjectName(u"pushButton")

        self.horizontalLayout_2.addWidget(self.pushButton)

        self.btn_cancel = QPushButton(BatchProgressDialog)
        self.btn_cancel.setObjectName(u"btn_cancel")

        self.horizontalLayout_2.addWidget(self.btn_cancel)


        self.gridLayout.addLayout(self.horizontalLayout_2, 2, 0, 1, 1)


        self.retranslateUi(BatchProgressDialog)

        QMetaObject.connectSlotsByName(BatchProgressDialog)
    # setupUi

    def retranslateUi(self, BatchProgressDialog):
        BatchProgressDialog.setWindowTitle(QCoreApplication.translate("BatchProgressDialog", u"Batch processing", None))
        self.label_batch_info.setText(QCoreApplication.translate("BatchProgressDialog", u"Initializing batch quantification...", None))
        self.pushButton.setText(QCoreApplication.translate("BatchProgressDialog", u"OK", None))
        self.btn_cancel.setText(QCoreApplication.translate("BatchProgressDialog", u"Cancel", None))
    # retranslateUi


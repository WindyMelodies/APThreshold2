"""Progress bar dialog for batch processing."""
from PySide6.QtCore import Qt
from ui.ui_batch_progress_dialog import Ui_BatchProgressDialog
from PySide6.QtWidgets import QDialog, QApplication

class BatchProgressDialog(QDialog, Ui_BatchProgressDialog):
    """Dialog for showing batch processing progress and canceling the task."""
    def __init__(self, total_tasks, parent=None):
        super().__init__()
        self.setupUi(self)
        self.setWindowModality(Qt.WindowModal)
        self.is_cancelled = False
        self.total_tasks = total_tasks
        self.set_slot_func()

    def set_slot_func(self):
        self.btn_cancel.clicked.connect(self.slot_cancel_clicked)

    def slot_cancel_clicked(self):
        self.is_cancelled = True
        self.label_batch_info.setText("Aborting processing... please wait.")
        self.btn_cancel.setEnabled(False)

    def update_progress(self, value, text_info):
        """Update the progress bar value and status text."""
        self.progress_bar.setValue(value)
        self.label_batch_info.setText(text_info)
        # Refresh the UI and respond to button clicks during batch runs
        QApplication.processEvents()
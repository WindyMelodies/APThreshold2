"""Dialog and worker thread for batch importing spike trains."""
import time
import unicodeit
import copy
from ui.ui_batch_import_widget import Ui_batch_import_widget
import os
import sqlite3
import numpy as np
import scipy.io as sio
from utils import config
from PySide6.QtWidgets import (QDialog, QListWidgetItem, QFileDialog, QMessageBox)
from PySide6.QtCore import Qt, QThread, Signal
from utils.tools import save_tree_to_sqlite,init_cache_database
from utils.tools import create_next_batch_folder


class BatchImportWidget(QDialog, Ui_batch_import_widget):
    """Dialog for selecting and batch importing membrane voltage recordings."""
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.slot_func()
        self.init_ui()

    def init_ui(self):
        self.spinBox_freq.setValue(config.sample_rate)
        if config.v_unit == 'mV':
            self.cb_unit.setCurrentIndex(0)
        else:
            self.cb_unit.setCurrentIndex(1)

    def slot_func(self):
        self.btn_browse.clicked.connect(self.on_browse_folder)
        self.btn_close.clicked.connect(self.on_close)
        self.btn_all.clicked.connect(self.on_select_all)
        self.btn_none.clicked.connect(self.on_select_none)
        self.btn_start.clicked.connect(self.on_import)

    def on_browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select target directory")
        if not folder:
            return

        self.txt_path.setText(folder)
        self.list_widget.clear()
        self.selected_files = []

        supported_exts = ('.txt','.pkl', '.pickle', '.mat', '.bin', '.dat')
        for root, dirs, files in os.walk(folder, topdown=True):
            for file in files:
                if file.lower().endswith(supported_exts):
                    full_path = os.path.join(root, file)
                    self.selected_files.append(full_path)

                    item = QListWidgetItem(file)
                    item.setCheckState(Qt.Checked)
                    item.setData(Qt.UserRole, full_path)
                    self.list_widget.addItem(item)
            break

        if self.selected_files:
            self.lbl_status.setText(f"Successfully tracked {len(self.selected_files)} compatible data file(s).")
            self.btn_start.setEnabled(True)
        else:
            self.lbl_status.setText("No supported data format tracked (.txt/.pkl/.mat/.bin/.dat).")
            self.btn_start.setEnabled(False)

    def on_select_all(self):
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setCheckState(Qt.Checked)

    def on_select_none(self):
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setCheckState(Qt.Unchecked)

    def on_close(self):
        self.close()

    def on_import(self):
        files_to_import = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.checkState() == Qt.Checked:
                files_to_import.append(item.data(Qt.UserRole))

        if not files_to_import:
            QMessageBox.warning(self, "Information", "At least one selected file!")
            return

        sampling_rate = self.spinBox_freq.value()
        unit = self.cb_unit.currentText()
        self.btn_start.setEnabled(False)
        self.spinBox_freq.setEnabled(False)
        self.cb_unit.setEnabled(False)

        create_next_batch_folder()

        init_cache_database(config.db_path)

        self.worker = ImportWorker(files_to_import, sampling_rate, unit)
        self.worker.progress_changed.connect(self.update_progress)
        self.worker.finished_all.connect(self.on_import_finished)
        self.worker.start()

    def update_progress(self, value, text):
        self.progress_bar.setValue(value)
        self.lbl_status.setText(text)

    def on_import_finished(self):
        config.v_unit = self.cb_unit.currentText()
        config.sample_rate = self.spinBox_freq.value()
        QMessageBox.information(self, "Task Complete",
                                "Selected recordings imported successfully.")
        self.accept()


class ImportWorker(QThread):
    """Worker thread for reading voltage files, computing derivatives, and saving data to SQLite."""
    progress_changed = Signal(int, str)
    finished_all = Signal()

    def __init__(self, file_paths, sampling_rate, unit):
        super().__init__()
        self.file_paths = file_paths
        self.sampling_rate = sampling_rate  # in kHz
        self.unit = unit  # 'V' or 'mV'

    def run(self):
        conn = sqlite3.connect(config.db_path)
        t1 = time.time()
        total_files = len(self.file_paths)
        for idx, file_path in enumerate(self.file_paths):
            file_name = os.path.basename(file_path)
            sweep_name = os.path.splitext(file_name)[0]

            self.progress_changed.emit(int(idx / total_files * 100), f"Importing: {file_name}...")

            try:
                ext = os.path.splitext(file_path)[1].lower()
                voltage = None

                # Read voltage trace based on file format
                if ext in ['.pkl', '.pickle']:
                    import pickle
                    with open(file_path, 'rb') as f:
                        voltage = pickle.load(f)
                elif ext == '.mat':
                    mat_data = sio.loadmat(file_path)
                    for k, v in mat_data.items():
                        if isinstance(v, np.ndarray) and v.squeeze().ndim == 1:
                            voltage = v.squeeze()
                            break
                elif ext in ['.bin', '.dat']:
                    voltage = np.fromfile(file_path, dtype=np.float64)
                elif ext == '.txt':
                    try:
                        voltage = np.loadtxt(file_path, dtype=np.float64)
                        if voltage.ndim != 1:
                            voltage = None
                    except Exception:
                        voltage = None

                if voltage is None:
                    continue

                # Convert voltage from V to mV if needed
                voltage = np.array(voltage, dtype=np.float64)
                if self.unit == 'V':
                    voltage = voltage * 1000.0  # Scale up to mV

                # Generate timestamps based on the sampling rate
                dt = 1.0 / self.sampling_rate  # in ms
                timestamp = np.arange(len(voltage)) * dt


                dvdt1, dvdt2, dvdt3 = derivative(timestamp, voltage)

                current_sweep_dict = {
                    'voltage': {
                        'voltage': voltage,
                        unicodeit.replace('dV/dt'): dvdt1,
                        unicodeit.replace('d^2V/dt^2'): dvdt2,
                        unicodeit.replace('d^3V/dt^3'): dvdt3
                    },
                    'timestamp': {'timestamp': timestamp}
                }

                # Save this recording to the spike_train table in SQLite

                save_tree_to_sqlite(conn=conn, table_name='spike_train', sweep_name=sweep_name,
                                    current_sweep_dict=current_sweep_dict)

            except Exception as e:
                print(f"Failed to import {file_name}: {str(e)}")
        conn.close()
        t2 = time.time()

        self.progress_changed.emit(100, "Batch import completed successfully!")

        self.finished_all.emit()


def derivative(t, V):
    t = copy.deepcopy(t)
    V = copy.deepcopy(V)
    dVdt1 = np.diff(V) / np.diff(t)
    t = np.delete(t, 0)
    dVdt2 = np.diff(dVdt1) / np.diff(t)
    t = np.delete(t, 0)
    dVdt3 = np.diff(dVdt2) / np.diff(t)
    return np.append(np.full(1, np.nan), dVdt1), np.append(np.full(2, np.nan), dVdt2), np.append(np.full(3, np.nan),
                                                                                                 dVdt3)




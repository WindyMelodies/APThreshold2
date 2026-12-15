"""Class for extracting APs automatically."""
import numpy as np
from scipy.signal import find_peaks
from ui.ui_auto_extract_AP_window import Ui_auto_axtract_single_aps_window
from PySide6.QtWidgets import QWidget, QApplication, QPushButton, QDialog
from utils import config


class AutoExtractAPWindow(QDialog, Ui_auto_axtract_single_aps_window):
    """Dialog for configuring parameters and automatically extracting single APs."""
    def __init__(self, voltage, timestamp):
        super().__init__()
        self.voltage = voltage
        self.timestamp = timestamp
        self.setupUi(self)
        self.init_ui()
        self.slot_func()

    def init_ui(self):
        self.doubleSpinBox_depolarization_length.setValue(config.depolarization_length)
        self.doubleSpinBox_repolarization_length.setValue(config.repolarization_length)
        self.doubleSpinBox_height.setValue(config.peak)
        self.spinBox_skip_first_n_spikes.setValue(config.skip_first_spikes_num)

    def slot_func(self):
        self.ok_pushButton.clicked.connect(self.ok_pushButton_clicked)
        self.cancel_pushButton.clicked.connect(self.cancel_pushButton_clicked)

    def ok_pushButton_clicked(self):
        # Detect spike peaks and extract single AP bounds
        skip_n = self.spinBox_skip_first_n_spikes.value()
        config.depolarization_length = self.doubleSpinBox_depolarization_length.value()
        config.peak = self.doubleSpinBox_height.value()
        config.repolarization_length = self.doubleSpinBox_repolarization_length.value()
        config.skip_first_spikes_num = skip_n
        height = self.doubleSpinBox_height.value()
        depolar_len_ms = self.doubleSpinBox_depolarization_length.value()
        repolar_len_ms = self.doubleSpinBox_repolarization_length.value()
        config.index_peaks, _ = find_peaks(self.voltage, height=height, prominence=15, distance=10,
                                    width=None)
        config.AP_bounds = identify_single_aps_hard_cut(config.index_peaks, voltage=self.voltage, timestamp=self.timestamp,
                                                     depolar_len_ms=depolar_len_ms, repolar_len_ms=repolar_len_ms)
        if 0 < skip_n < len(config.AP_bounds):
            config.AP_bounds = config.AP_bounds[skip_n:]
            config.index_peaks = config.index_peaks[skip_n:]
        self.accept()

    def cancel_pushButton_clicked(self):
        self.close()


def identify_single_aps_hard_cut(index_peaks, voltage, timestamp,
                                 depolar_len_ms, repolar_len_ms):
    """Find the start and stop indices of each AP around its peak.

    Parameters
    ----------
    depolar_len_ms : float
        Time length before the peak (ms).
    repolar_len_ms : float
        Time length after the peak (ms).
    Returns
    -------
    ap_boundaries：list
        The boundaries of extracted APs.
    """
    print(type(voltage))
    ap_boundaries = []
    dt = timestamp[1] - timestamp[0]
    total_len = len(voltage)

    pts_left_need = int(depolar_len_ms / dt)
    pts_right_need = int(repolar_len_ms / dt)

    for i, peak in enumerate(index_peaks):
        # 1. Find the start index before the peak
        start_idx = max(0, peak - pts_left_need)

        if i > 0:
            prev_peak = index_peaks[i - 1]
            valley_idx = prev_peak + np.argmin(voltage[prev_peak:peak])
            start_idx = max(start_idx, valley_idx)

        # 2. Find the stop index after the peak
        stop_idx = min(total_len - 1, peak + pts_right_need)

        if i < len(index_peaks) - 1:
            next_peak = index_peaks[i + 1]
            valley_idx = peak + np.argmin(voltage[peak:next_peak])
            stop_idx = min(stop_idx, valley_idx)

        # 3. Save valid AP bounds
        if stop_idx > peak > start_idx:
            ap_boundaries.append([start_idx, stop_idx])

    return ap_boundaries
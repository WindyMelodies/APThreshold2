"""Panel for the quasi-static threshold model."""
import copy
import os
import pickle
import numpy as np
from scipy.io import loadmat
from PySide6.QtWidgets import QWidget, QMessageBox, QFileDialog
from ui.set_fig_window_Vth import SetFigWindowVth
from ui.threshold_equation_method_window import predict_spike_threshold, calculate_superposition_APs
from ui.ui_threshold_equation_method_workflow_2_panel import Ui_workflow_2_panel
from utils.condition_check import data_source_check
from utils.curvature_based_method import ISI
from utils.plotting import Plotting
from utils.tools import (
    get_timestamp_from_data,
    get_decimal_digits,
    get_voltage_from_AP_data,
    get_voltage_from_data,
    float_equality_judgement,
    add_features_to_TableWidget_threshold_equation,
)


class ThresholdEquationMethodWorkflowTwoWindow(QWidget, Ui_workflow_2_panel):
    """Panel for calculating spike threshold using the quasi-static threshold model."""

    def __init__(self, main_window):
        super().__init__()
        self.data = None
        self.id_spike_data = None
        self.h_data = None  # Sodium inactivation variable h
        self.gi_data = None  # Sum of ionic conductances gi
        self.figure_set = {}
        self.figure_set_origin = {}
        self.plotting_static_equation = None
        self.main_window = main_window
        self.setupUi(self)
        self.signal_slot()
        self.get_figure_set_origin()

    def signal_slot(self):
        self.pushButton_run.clicked.connect(self.run)
        self.pushButton_browse_h.clicked.connect(self.load_h_data)
        self.pushButton_browse_gi.clicked.connect(self.load_gi_data)

    def load_h_data(self):
        """Select and load the sodium inactivation variable (h) array from file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select target h data file",
            dir='.',
            filter="Data Files (*.pkl *.pickle *.mat *.bin *.dat *.txt)",
        )
        if not file_path:
            return
        self.lineEdit_h_path.setText(file_path)
        try:
            self.h_data = load_array_from_file(file_path)
        except Exception as e:
            QMessageBox.warning(self, "Load Error", f"Failed to load h file:\n{e}")
            self.h_data = None

    def load_gi_data(self):
        """Select and load the total ionic conductance (Σgi) array from file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select target Σgi data file",
            dir='.',
            filter="Data Files (*.pkl *.pickle *.mat *.bin *.dat *.txt)",
        )
        if not file_path:
            return
        self.lineEdit_gi_path.setText(file_path)
        try:
            self.gi_data = load_array_from_file(file_path)
        except Exception as e:
            QMessageBox.warning(self, "Load Error", f"Failed to load Σgi file:\n{e}")
            self.gi_data = None

    def run(self):
        """Calculate instantaneous threshold using the quasi-static model and predict AP thresholds."""
        # 1. Check if simulation or experimental voltage data is available
        data_source, voltage_option, data, dt = data_source_check(self.main_window)
        if self.main_window.toolBox_aquire_ap.currentIndex() == 0:
            if data_source != 'simulation':
                msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No simulated data!')
                msg_box.exec()
                return
        else:
            if not data_source:
                msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No imported voltage data!')
                msg_box.exec()
                return

        timestamp = np.array(get_timestamp_from_data(data=data))
        voltage = np.array(
            get_voltage_from_data(data=data, data_source=data_source, voltage_option=voltage_option)
        )

        # 2. Calculate instantaneous threshold theta
        theta = self.calculate_theta(timestamp)
        if theta is None:
            return

        # 3. Store full-trace data without modifying the original dataset
        self.data = {'All': copy.deepcopy(data)}
        if 'voltage' not in self.data['All']['voltage']:
            self.data['All']['voltage']['voltage'] = voltage
        self.data['All']['theta'] = {'theta': theta}
        self.data['All']['features'] = {}

        # 4. Extract single APs and predict spike threshold for each AP
        if self.main_window.AP:
            decimal_digits = get_decimal_digits(dt)
            for ap_name, ap_bounds in self.main_window.AP.items():
                if 'AP' not in ap_name or 'start' not in ap_bounds:
                    continue
                self.data[ap_name] = {}
                start = round(ap_bounds['start'], decimal_digits)
                stop = round(ap_bounds['stop'], decimal_digits)
                index1 = np.argmin(np.abs(timestamp - start))
                index2 = np.argmin(np.abs(timestamp - stop))
                self.data[ap_name]['theta'] = {'theta': theta[index1:index2 + 1]}
                for j in data:
                    self.data[ap_name][j] = {}
                    for k in data[j]:
                        if k == 'label':
                            self.data[ap_name][j][k] = data[j][k]
                        elif k == '__builtins__':
                            pass
                        else:
                            self.data[ap_name][j][k] = data[j][k][index1:index2 + 1]
                self.data[ap_name]['features'] = {}

            ISI(
                voltage=voltage,
                timestamp=timestamp,
                data=self.data,
                data_source=data_source,
                voltage_option=voltage_option,
            )
            calculate_superposition_APs(
                self.data,
                voltage_option=voltage_option,
                data_source=data_source,
                dt=dt,
            )

            # Predict spike threshold for each extracted AP
            for ap_name in self.data:
                if 'AP' not in ap_name:
                    continue
                ap_theta = self.data[ap_name]['theta']['theta']
                ap_timestamp = self.data[ap_name]['timestamp']['timestamp']
                ap_voltage = get_voltage_from_AP_data(
                    AP_data=self.data,
                    AP_name=ap_name,
                    data_source=data_source,
                    voltage_option=voltage_option,
                )
                spike_threshold, time_spike_threshold = predict_spike_threshold(
                    theta=ap_theta,
                    timestamp=ap_timestamp,
                    voltage=ap_voltage,
                )
                self.data[ap_name]['features']['Vth_pred'] = [spike_threshold]
                self.data[ap_name]['timestamp']['timestamp_Vth_pred'] = [time_spike_threshold]

                if spike_threshold is None or np.isnan(spike_threshold):
                    timestamp_Vth_superposition_pred = np.nan
                else:
                    timestamp_superposition = self.data[ap_name]['timestamp']['timestamp_superposition']
                    voltage_superposition = self.data[ap_name]['voltage']['V_superposition']
                    timestamp_Vth_superposition_pred = timestamp_superposition[
                        float_equality_judgement(num=spike_threshold, array=voltage_superposition)
                    ]
                self.data[ap_name]['timestamp']['timestamp_Vth_superposition_pred'] = [
                    timestamp_Vth_superposition_pred
                ]

            self.update_data()

        # 5. Plot results with default settings
        self.plotting_static_equation = Plotting(
            data=self.data,
            figure_set=self.figure_set,
            axes=self.main_window.names['axes_Vth'],
        )
        self.main_window.names['Canvas_Vth'].draw()

        if 'SetFigWindow_Vth' in self.main_window.names_window:
            self.main_window.names_window['SetFigWindow_Vth'].close()
            if 'SetFigWindow_Vth' in self.main_window.names_window:
                self.main_window.names_window['SetFigWindow_Vth'].deleteLater()
                self.main_window.names_window.pop('SetFigWindow_Vth')
            self.main_window.names_window['SetFigWindow_Vth'] = SetFigWindowVth(
                data_operation_module=self,
                main_window=self.main_window,
            )
            self.main_window.names_window['SetFigWindow_Vth'].show()

        # 6. Update predicted Vth summary statistics
        self.main_window.lineEdit_SD_Vth.setText("")
        self.main_window.lineEdit_mean_Vth.setText("")
        self.main_window.lineEdit_maximum_Vth.setText("")
        self.main_window.lineEdit_minimum_Vth.setText("")
        if self.data and 'Vth_pred' in self.data['All']['features']:
            Vth_list = self.data['All']['features']['Vth_pred']
            Vth_list_filtered = [x for x in Vth_list if x is not None and not np.isnan(x)]
            if Vth_list_filtered:
                Vth_max = round(max(Vth_list_filtered), 3)
                Vth_min = round(min(Vth_list_filtered), 3)
                Vth_mean = round(np.mean(Vth_list_filtered), 3)
                Vth_stand_deviation = round(np.std(Vth_list_filtered), 3)
                self.main_window.lineEdit_SD_Vth.setText("{:.3f}".format(Vth_stand_deviation))
                self.main_window.lineEdit_mean_Vth.setText("{:.3f}".format(Vth_mean))
                self.main_window.lineEdit_maximum_Vth.setText("{:.3f}".format(Vth_max))
                self.main_window.lineEdit_minimum_Vth.setText("{:.3f}".format(Vth_min))
                self.main_window.groupBox_Vth.setTitle("Predicted Vth info")

        # 7. Update the shared feature table in workflow 1 panel
        table_widget = self.main_window.threshold_equation_workflow_1_panel.tableWidget_features_workflow_1
        add_features_to_TableWidget_threshold_equation(table_widget, self.data)

    def calculate_theta(self, timestamp):
        """Calculate instantaneous threshold theta from VT, ka, gL, h, and Σgi."""
        VT = self.doubleSpinBox_VT.value()
        ka = self.doubleSpinBox_ka.value()
        gl = self.doubleSpinBox_gl.value()

        theta_arr = np.full_like(timestamp, VT, dtype=float)

        # Add sodium inactivation term (-ka * log(h)) if enabled
        if self.radioButton_h.isChecked():
            if self.h_data is None:
                QMessageBox.warning(self, "Missing Data", "h is selected, but no h data file is loaded.")
                return None
            h_arr = np.asarray(self.h_data, dtype=float)
            if len(h_arr) != len(theta_arr):
                QMessageBox.warning(
                    self,
                    "Length Mismatch",
                    f"h data length ({len(h_arr)}) does not match timestamp length ({len(theta_arr)}).",
                )
                return None
            if np.any(h_arr <= 0):
                QMessageBox.warning(self, "Invalid Data", "h data must contain only positive values.")
                return None
            theta_arr -= ka * np.log(h_arr)

        # Add conductance term (+ka * log(1 + Σgi / gL)) if enabled
        if self.radioButton_gi.isChecked():
            if self.gi_data is None:
                QMessageBox.warning(self, "Missing Data", "Σgi is selected, but no Σgi data file is loaded.")
                return None
            if gl <= 0:
                QMessageBox.warning(self, "Invalid Parameter", "gL must be greater than 0.")
                return None
            gi_arr = np.asarray(self.gi_data, dtype=float)
            if len(gi_arr) != len(theta_arr):
                QMessageBox.warning(
                    self,
                    "Length Mismatch",
                    f"Σgi data length ({len(gi_arr)}) does not match timestamp length ({len(theta_arr)}).",
                )
                return None
            if np.any(1.0 + gi_arr / gl <= 0):
                QMessageBox.warning(self, "Invalid Data", "1 + Σgi / gL must be positive.")
                return None
            theta_arr += ka * np.log(1.0 + gi_arr / gl)

        return theta_arr

    def update_data(self):
        """Collect predicted features from each AP into data['All']."""
        timestamp_Vth_superposition_pred_list = []
        timestamp_Vth_pred_list = []
        AP_name_list = []
        for i in self.data:
            if 'AP' in i:
                AP_name_list.append(i)
                timestamp_Vth_superposition_pred_list.append(
                    self.data[i]['timestamp']['timestamp_Vth_superposition_pred'][0]
                )
                timestamp_Vth_pred_list.append(
                    self.data[i]['timestamp']['timestamp_Vth_pred'][0]
                )

        if not AP_name_list:
            return

        self.data['All']['timestamp']['timestamp_Vth_superposition_pred'] = timestamp_Vth_superposition_pred_list
        self.data['All']['timestamp']['timestamp_Vth_pred'] = timestamp_Vth_pred_list

        # Collect predicted features such as Vth_pred, dV/dt_pred, and <V>_pred
        pred_feature_name_list = [
            key for key in self.data[AP_name_list[0]]['features'] if '_pred' in key
        ]
        temp_dict = {key: [] for key in pred_feature_name_list}
        for ap_name in AP_name_list:
            for key in pred_feature_name_list:
                temp_dict[key].append(self.data[ap_name]['features'][key][0])
        for key in pred_feature_name_list:
            self.data['All']['features'][key] = temp_dict[key]

    def condition1_simulation_data_exist(self):
        """Check if simulation data exists."""
        return bool(self.main_window.Model)

    def get_figure_set_origin(self):
        """Define default plot settings for the quasi-static threshold model."""
        fig_1_1 = {
            '1': {
                'x': ('All', 'timestamp', 'timestamp'),
                'y': ('All', 'voltage', 'voltage'),
                'label': 'Membrane voltage',
            },
            '2': {
                'x': ('All', 'timestamp', 'timestamp'),
                'y': ('All', 'theta', 'theta'),
                'label': 'Theta',
                'color': 'red',
            },
        }
        fig_1_2 = {}
        fig_2_1 = {}
        fig_2_2 = {}
        self.figure_set_origin = {(1, 1): fig_1_1, (1, 2): fig_1_2, (2, 1): fig_2_1, (2, 2): fig_2_2}
        self.figure_set = copy.deepcopy(self.figure_set_origin)


def load_array_from_file(filepath):
    """Load a 1D NumPy array from a .pkl, .mat, .bin, .dat, or .txt file."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext in ('.pkl', '.pickle'):
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
    elif ext == '.mat':
        mat = loadmat(filepath)
        data = None
        # Find the first 1D numeric array in the .mat file (skip MATLAB metadata keys)
        for key, val in mat.items():
            if key.startswith('__'):
                continue
            if isinstance(val, np.ndarray) and val.squeeze().ndim == 1:
                data = val.squeeze()
                break
        if data is None:
            # Otherwise, flatten the first non-scalar array
            for key, val in mat.items():
                if key.startswith('__'):
                    continue
                if isinstance(val, np.ndarray) and val.size > 1:
                    data = val.flatten()
                    break
        if data is None:
            raise ValueError("No numeric array found in .mat file.")
    elif ext in ('.bin', '.dat'):
        data = np.fromfile(filepath, dtype=np.float64)
    elif ext == '.txt':
        data = np.loadtxt(filepath, dtype=np.float64)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

    # Ensure the loaded data is a 1D array
    data = np.asarray(data, dtype=float).squeeze()
    if data.ndim != 1:
        raise ValueError("Data must be a 1D array.")
    return data
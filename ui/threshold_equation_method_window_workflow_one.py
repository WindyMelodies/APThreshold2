"""Panel for performance evaluation dynamic threshold model and spike prediction."""
import numpy as np
from PySide6.QtWidgets import QWidget, QMessageBox, QGridLayout, QSizePolicy
from ui import CalculateFeatureWindow
from ui.configure_equation_parameters_workflow1 import ConfigureEquationParametersWindow
from ui.html_mathml import load_html_content
from ui.set_fig_window_Vth import SetFigWindowVth
from ui.threshold_equation_method_window import update_estimated_data, calculate_superposition_APs, add_theta_to_data, \
    predict_spike_threshold
from ui.threshold_equation_method_window_workflow_two import ThresholdEquationMethodWorkflowTwoWindow

from ui.ui_threshold_equation_method_workflow_1_panel import Ui_workflow_1_panel
from utils.condition_check import data_exists_check, check_equation_params_consistent, data_source_check, \
    identify_APs_consistent, spike_check
from utils.curvature_based_method import ISI
from utils.objective_function import coincident_spike_count, predict_spike_count
from utils.plotting import Plotting
from utils.threshold_equation import solve_threshold_model_euler, FormOne, FormTwo, FormThree
from utils.tools import get_threshold_equation, get_voltage_from_data, get_timestamp_from_data, get_decimal_digits, \
    get_voltage_from_AP_data, float_equality_judgement, explained_variance, \
    add_features_to_TableWidget_threshold_equation


class ThresholdEquationMethodWorkflowOneWindow(QWidget, Ui_workflow_1_panel):
    """Panel for selecting dynamic threshold models, predicting spikes, and calculating FA rate."""
    def __init__(self, main_window):
        self.main_window = main_window
        self.ParasOfFeaturesWindow = None
        self.data = None
        self.figure_set = None
        self.features_option = {'<Vm>': 0, 'dV/dt': [None, 0]}
        super().__init__()
        self.configure_parameters_window = None
        self.setupUi(self)
        self.signal_slot()
        self.init_ui()
        self.show_equation_form()
        self.get_figure_set_origin()


    def init_ui(self):
        self.layout_page_threshold_equation_static = QGridLayout(self.page_static_threshold_model)
        self.page_static_threshold_model.setLayout(self.layout_page_threshold_equation_static)
        self.threshold_equation_workflow_2_panel = ThresholdEquationMethodWorkflowTwoWindow(main_window=self.main_window)
        self.layout_page_threshold_equation_static.addWidget(self.threshold_equation_workflow_2_panel)
        self.adjust_window_size(index=0)

    def signal_slot(self):
        self.comboBox_threshold_equation_option_workflow_1.currentIndexChanged.connect(self.show_equation_form)
        self.comboBox_threshold_equation_option_workflow_1.currentIndexChanged.connect(self.change_page)
        self.webEngineView_threshold_equation_workflow_1.page().loadFinished.connect(self.adjust_height)
        self.pushButton_config_threshold_params_workflow_1.clicked.connect(self.show_configure_equation_params_window)
        self.pushButton_calculate.clicked.connect(lambda: self.calculate_clicked())
        self.pushButton_set_parameters_workflow_1.clicked.connect(self.show_features_window)
        self.doubleSpinBox_time_window.valueChanged.connect(self.time_window_changed)

    def time_window_changed(self):
        val = self.doubleSpinBox_time_window.value()
        if self.configure_parameters_window:
            self.configure_parameters_window.doubleSpinBox_time_window_gama_factor.setValue(val)

    def change_page(self):
        index = self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1
        if index == 4:
            self.stackedWidget.setCurrentIndex(1)
            self.adjust_window_size(index=1)
        else:
            self.stackedWidget.setCurrentIndex(0)
            self.adjust_window_size(index=0)

    def adjust_window_size(self, index):

        for i in range(self.stackedWidget.count()):
            widget = self.stackedWidget.widget(i)
            if i == index:
                widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
                widget.show()
            else:
                widget.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.groupBox_threshold_euqation_workflow_1.adjustSize()

    def show_features_window(self):
        """Create a CalculateFeatureWindow object for calculating spike features"""
        if self.data == {}:
            msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No spike data!')
            msg_box.exec()
        else:
            self.ParasOfFeaturesWindow = CalculateFeatureWindow(mainWindow=self.main_window, data=self.data,
                                                                features_option=self.features_option,
                                                                tableWidget=self.tableWidget_features_workflow_1,
                                                                sender_name=
                                                                'threshold_equation')
            self.ParasOfFeaturesWindow.show()

    def show_equation_form(self):
        index = self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1
        if index == 1:
            html_mathml = load_html_content('../ui/dynamic_threshold_equation_form_one.html')
            self.webEngineView_threshold_equation_workflow_1.setHtml(html_mathml)
        elif index == 2:
            html_mathml = load_html_content('../ui/dynamic_threshold_equation_form_two.html')
            self.webEngineView_threshold_equation_workflow_1.setHtml(html_mathml)
        elif index == 3:
            html_mathml = load_html_content('../ui/dynamic_threshold_equation_form_three.html')
            self.webEngineView_threshold_equation_workflow_1.setHtml(html_mathml)
        elif index == 4:
            html_mathml = load_html_content('../ui/threshold_equation_static.html')
            self.webEngineView_threshold_equation_workflow_1.setHtml(html_mathml)

    def show_configure_equation_params_window(self):
        self.comboBox_threshold_equation_option_workflow_1.setEnabled(False)
        threshold_equation_index = self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1
        if not self.configure_parameters_window:
            self.configure_parameters_window = ConfigureEquationParametersWindow(
                equation_index=threshold_equation_index,
                equation_option_combobox=self.comboBox_threshold_equation_option_workflow_1,
                main_window=self.main_window)
        if self.configure_parameters_window:
            self.configure_parameters_window.equation_index=threshold_equation_index
        self.configure_parameters_window.init_ui()
        self.configure_parameters_window.show()

    def adjust_height(self):
        js_code = """
            (function() {
                var body = document.body;
                var html = document.documentElement;
                var height = body.getBoundingClientRect().height;
                return Math.ceil(height); 
            })();
        """
        self.webEngineView_threshold_equation_workflow_1.page().runJavaScript(js_code, 0, self.set_height)

    def set_height(self, height):
        if height and isinstance(height, (int, float)):
            self.webEngineView_threshold_equation_workflow_1.setMinimumHeight(int(height))


    def calculate_data(self, visual=True):
        """Solve the dynamic threshold model and predict spike thresholds."""
        # Step 1:Check if voltage data  are ready.
        if not data_exists_check:
            msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No membrane voltage!')
            msg_box.exec()
            return 0
        # Step 2:Check if model parameters are configured.
        if not self.configure_parameters_window:

            msg_box = QMessageBox(QMessageBox.Information, 'Message', 'Configure threshold equation parameters!')
            msg_box.exec()
            return 0

        if not self.configure_parameters_window.params_res:

            msg_box = QMessageBox(QMessageBox.Information, 'Message', 'Configure threshold equation parameters!')
            msg_box.exec()
            return 0

        threshold_equation = get_threshold_equation(
            self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1)

        self.data = {}

        # Step 3: Solve threshold trajectory theta
        data_source, voltage_option, simulation_data, dt = data_source_check(self.main_window)
        voltage = np.array(get_voltage_from_data(simulation_data, data_source, voltage_option=voltage_option))
        timestamp = np.array(get_timestamp_from_data(data=simulation_data))
        params_res = self.configure_parameters_window.params_res
        theta = solve_threshold_model_euler(voltage=voltage, dt=dt, ThresholEquation=threshold_equation, **params_res)

        # Step 4: Calculate steady-state threshold curve theta_inf
        v_min = int(np.min(voltage))
        v_max = int(np.max(voltage))
        v_theta_inf = np.linspace(v_min, v_max, 1 + 100 * (v_max - v_min))
        theta_inf = np.zeros_like(v_theta_inf)
        if threshold_equation.__name__ == 'FormThree':
            for i in range(len(v_theta_inf)):
                theta_inf[i] = threshold_equation.theta_inf(v=v_theta_inf[i], **params_res)
        else:
            theta_inf = threshold_equation.theta_inf(v=v_theta_inf, **params_res)

        # Step 5: Check if measured threshold data exists and matches current APs
        condition_1 = False
        AP = self.main_window.AP
        if len(self.main_window.AP) > 0 and self.main_window.CurvatureSpikeThreshold:
            data_estimated = self.main_window.CurvatureSpikeThreshold.data
            condition_1 = identify_APs_consistent(AP=AP, data=data_estimated, dt=dt)
        single_AP = False
        if condition_1:
            self.data = update_estimated_data(data_estimated)
            single_AP = True
        elif len(self.main_window.AP) > 0:
            single_AP = True
            decimal_digits = get_decimal_digits(dt)
            timestamp = np.array(timestamp)

            for i in AP:
                self.data[i] = {}
                self.data[i]['features'] = {}
                if 'start' in AP[i]:
                    start = round(AP[i]['start'], decimal_digits)
                    stop = round(AP[i]['stop'], decimal_digits)
                    index1 = np.argmin(np.abs(timestamp - start))
                    index2 = np.argmin(np.abs(timestamp - stop))
                    for j in simulation_data:
                        self.data[i][j] = {}
                        for k in simulation_data[j]:
                            if k == 'label':
                                self.data[i][j][k] = simulation_data[j][k]
                            else:
                                self.data[i][j][k] = simulation_data[j][k][index1:index2 + 1]
            self.data['All'] = {'features': {'ISI': []},
                                'voltage': {'voltage': voltage,
                                            'label': 'Membrane Voltage(mV)'},
                                'timestamp': {'timestamp': timestamp,
                                              'label': 'time(ms)'}}
            ISI(voltage=voltage, timestamp=timestamp, data=self.data, data_source=data_source,
                voltage_option=voltage_option)
            calculate_superposition_APs(self.data, voltage_option=voltage_option, data_source=data_source, dt=dt)

        add_theta_to_data(theta=theta, theta_inf=theta_inf, data=self.data, v_theta_inf=v_theta_inf)

        # Step 6: Predict spike threshold and timing for each extracted AP
        if single_AP:
            for i in self.data:
                if 'AP' in i:
                    theta = self.data[i]['theta']['theta']
                    timestamp = self.data[i]['timestamp']['timestamp']
                    voltage = get_voltage_from_AP_data(AP_data=self.data, AP_name=i, data_source=data_source,
                                                       voltage_option=voltage_option)
                    spike_threshold, time_spike_threshold = predict_spike_threshold(theta=theta,
                                                                                    timestamp=timestamp,
                                                                                    voltage=voltage)
                    self.data[i]['features']['Vth_pred'] = [spike_threshold]
                    self.data[i]['timestamp']['timestamp_Vth_pred'] = [time_spike_threshold]
            # Step 7: Find predicted threshold times on peak-aligned APs
            SpikeThresholds_pred = {}
            for i in AP:
                spike_threshold = self.data[i]['features']['Vth_pred']
                SpikeThresholds_pred[i] = spike_threshold[0]
                # Skip if voltage does not cross theta in this AP
                if  not SpikeThresholds_pred[i]:
                    timestamp_Vth_superposition_pred = np.nan
                else:
                    timestamp_superposition = self.data[i]['timestamp']['timestamp_superposition']
                    voltage_superposition = self.data[i]['voltage']['V_superposition']
                    timestamp_Vth_superposition_pred = timestamp_superposition[
                        float_equality_judgement(num=SpikeThresholds_pred[i], array=voltage_superposition)]
                self.data[i]['timestamp']['timestamp_Vth_superposition_pred'] = [timestamp_Vth_superposition_pred]
            self.update_data()

        # Update calculated spike features if the feature window is open
        if self.ParasOfFeaturesWindow and hasattr(self.ParasOfFeaturesWindow,'data') and self.ParasOfFeaturesWindow.data is not None:
            self.ParasOfFeaturesWindow.data = self.data
            self.ParasOfFeaturesWindow.calculate_clicked()

        if visual:
            self.display_res()

    def display_res(self):
        """Update the feature table, threshold statistics, and plots."""
        add_features_to_TableWidget_threshold_equation(self.tableWidget_features_workflow_1, self.data)

        self.plotting_dynamic_equation = Plotting(data=self.data,
                                                  figure_set=self.figure_set,
                                                  axes=self.main_window.names['axes_Vth'])
        self.main_window.names['Canvas_Vth'].draw()
        if 'SetFigWindow_Vth' in self.main_window.names_window:
            self.main_window.names_window['SetFigWindow_Vth'].close()

            if 'SetFigWindow_Vth' in self.main_window.names_window:
                self.main_window.names_window['SetFigWindow_Vth'].deleteLater()
                self.main_window.names_window.pop('SetFigWindow_Vth')
            self.main_window.names_window['SetFigWindow_Vth'] = SetFigWindowVth(
                data_operation_module=self,
                main_window=self.main_window)
            self.main_window.names_window['SetFigWindow_Vth'].show()
        #display Vth (spike threshold) info
        self.main_window.lineEdit_SD_Vth.setText("")
        self.main_window.lineEdit_mean_Vth.setText("")
        self.main_window.lineEdit_maximum_Vth.setText("")
        self.main_window.lineEdit_minimum_Vth.setText("")

        if self.data:
            if 'Vth_pred' in self.data['All']['features'].keys():
                Vth_list = self.data['All']['features']['Vth_pred']
                Vth_list_filtered = [x for x in Vth_list if x is not None]
                Vth_max = round(max(Vth_list_filtered), 3)
                Vth_min = round(min(Vth_list_filtered), 3)
                Vth_mean = round(np.mean(Vth_list_filtered), 3)
                Vth_stand_deviation = round(np.std(Vth_list_filtered), 3)
                self.main_window.lineEdit_SD_Vth.setText("{:.3f}".format(Vth_stand_deviation))
                self.main_window.lineEdit_mean_Vth.setText("{:.3f}".format(Vth_mean))
                self.main_window.lineEdit_maximum_Vth.setText("{:.3f}".format(Vth_max))
                self.main_window.lineEdit_minimum_Vth.setText("{:.3f}".format(Vth_min))
                self.main_window.groupBox_Vth.setTitle("Predicted Vth info")

        if 'Vth_est' in self.data['All']['features'].keys():
            data_source, voltage_option, data, dt = data_source_check(self.main_window)
            voltage = np.array(get_voltage_from_data(data=data, data_source=data_source,
                                                     voltage_option=voltage_option))
            timestamp = np.array(get_timestamp_from_data(data=data))
            kwargs = {}
            kwargs['timestamp'] = timestamp
            kwargs['voltage'] =voltage
            kwargs['time_threshold_estimation'] = self.data['All']['timestamp']['timestamp_Vth_est']
            kwargs['time_window_sigma'] = float(self.configure_parameters_window.doubleSpinBox_time_window_gama_factor.value())
            if (self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1) == 1:
                self.configure_parameters_window.update_equation_origin_param_info()
                self.configure_parameters_window.param_info_equation = self.configure_parameters_window.param_info_equation_origin
                threshold_equation = FormOne
            elif (self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1) == 2:
                self.configure_parameters_window.update_equation_rectifier_param_info()
                self.configure_parameters_window.param_info_equation = self.configure_parameters_window.param_info_equation_rectifier
                threshold_equation = FormTwo
            elif (self.comboBox_threshold_equation_option_workflow_1.currentIndex() + 1) == 3:
                self.configure_parameters_window.update_equation_dynamics_param_info()
                self.configure_parameters_window.param_info_equation = self.configure_parameters_window.param_info_equation_dynamics
                threshold_equation = FormThree

            param_info_equation = {i:self.configure_parameters_window.param_info_equation[i]['final_value'] for i in self.configure_parameters_window.param_info_equation.keys()}
            kwargs['threshold_equation'] = threshold_equation
            kwargs = kwargs | param_info_equation
            self.result_visualization(estimated_spike_threshold=self.data['All']['features']['Vth_est'],**kwargs)


    def update_data(self):
        """Collect predicted features from each AP into data['All']."""
        # timestamp_Vth_superposition_pred
        timestamp_Vth_superposition_pred_list = []
        timestamp_Vth_pred_list = []
        AP_name_list = []
        for i in self.data:
            if 'AP' in i:
                AP_name_list.append(i)
                timestamp_Vth_superposition_pred_list.append(
                    self.data[i]['timestamp']['timestamp_Vth_superposition_pred'][0])
                timestamp_Vth_pred_list.append(self.data[i]['timestamp']['timestamp_Vth_pred'][0])
        self.data['All']['timestamp']['timestamp_Vth_superposition_pred'] = timestamp_Vth_superposition_pred_list
        self.data['All']['timestamp']['timestamp_Vth_pred'] = timestamp_Vth_pred_list

        # dV/dt_pred、<V>_pred
        pred_feature_name_list = []
        for i in self.data[AP_name_list[0]]['features']:
            if '_pred' in i:
                pred_feature_name_list.append(i)
        temp_dict = {}
        for i in pred_feature_name_list:
            temp_dict[i] = []
        for i in self.data:
            if 'AP' in i:
                for j in pred_feature_name_list:
                    temp_dict[j].append(self.data[i]['features'][j][0])
        for i in pred_feature_name_list:
            self.data['All']['features'][i] = temp_dict[i]

    def calculate_clicked(self, visual=True):
        """Calculate and display the false alarm (FA) rate."""

        if not visual:
            return 0
        # 1. Check if predicted data exists
        if not self.data:
            msg_box = QMessageBox(QMessageBox.Information, 'Message', 'Predict spike threshold first!')
            msg_box.exec()
            return 0
        # 2. Calculate FA rate
        fa = self.FA
        if fa is np.nan:
            self.lineEdit_fa.setText(' ')
        else:
            self.lineEdit_fa.setText(f"{fa*100:.2f}")
        return fa

    @property
    def FA(self):
        time_window = self.doubleSpinBox_time_window.value()
        data_keys = list(self.data.keys())
        condition = False
        for i in data_keys:
            if 'AP' in i:
                condition=True
                break
        if condition:
            # Calculating FA rate requires detected spikes as well as both measured and predicted spike timing
            data_source, voltage_option, data, dt = data_source_check(self.main_window)
            voltage = get_voltage_from_data(data, data_source, voltage_option=voltage_option)
            spike, spike_count, spike_flag = spike_check(voltage)
            AP_list = []
            for i in data_keys:
                if "AP" in i:
                    AP_list.append(i)
            extracted_ap_num =  len(AP_list)
            if (not spike) or (extracted_ap_num == 0):
                return np.nan

            if 'Vth_pred' not in self.data['All']['features']:
                msg_box = QMessageBox(QMessageBox.Information, 'Message',
                                      'Predict threshold first!')
                msg_box.exec()
                return np.nan
            if 'Vth_est' not in self.data['All']['features']:
                msg_box = QMessageBox(QMessageBox.Information, 'Message',
                                      'Estimate threshold first!')
                msg_box.exec()
                return np.nan

            timestamp_Vth_est = np.array(self.data['All']['timestamp']['timestamp_Vth_est'])
            timestamp_Vth_pred = np.array(self.data['All']['timestamp']['timestamp_Vth_pred'])
            mask, coin_spike_num = coincident_spike_count(time_window=time_window,
                                                       time_threshold_predict_AP=timestamp_Vth_pred,
                                                       time_threshold_estimation=timestamp_Vth_est)

            return (len(timestamp_Vth_pred)-coin_spike_num)/extracted_ap_num

    def get_figure_set_origin(self):
        fig_1_1 = {
            '1': {'x': ('All', 'timestamp', 'timestamp_superposition'), 'y': ('All', 'voltage', 'V_superposition'),
                  'label': 'membrane voltage'},
            '2': {'x': ('All', 'timestamp', 'timestamp_Vth_superposition_pred'), 'y': ('All', 'features', 'Vth_pred'),
                  'label': 'predicted Vth', 'color': "red"},
            '3': {'x': ('All', 'timestamp', 'timestamp_Vth_superposition_est'), 'y': ('All', 'features', 'Vth_est'),
                  'label': 'estimated Vth', 'color': "green"}
        }
        fig_1_2 = {
            '1': {'x': ('All', 'timestamp', 'timestamp'), 'y': ('All', 'voltage', "voltage"),
                  'label': 'membrane voltage', 'color': 'black'},
            '2': {'x': ('All', 'timestamp', 'timestamp'), 'y': ('All', 'theta', 'theta'),
                  'label': 'theta', 'color': 'blue'},
            '3': {'x': ('All', 'timestamp', 'timestamp_Vth_est'), 'y': ('All', 'features', 'Vth_est'),
                  'label': 'estimated Vth', 'color': 'green'},
            '4': {'x': ('All', 'timestamp', 'timestamp_Vth_pred'), 'y': ('All', 'features', 'Vth_pred'),
                  'label': 'predicted Vth', 'color': 'red'}
        }
        fig_2_1 = {}
        fig_2_2 = {}
        self.figure_set_origin = {(1, 1): fig_1_1, (1, 2): fig_1_2, (2, 1): fig_2_1, (2, 2): fig_2_2}
        if self.main_window.figure_set_threshold_equation == None:
            self.main_window.figure_set_threshold_equation = self.figure_set_origin.copy()
            self.figure_set = self.main_window.figure_set_threshold_equation
        else:
            self.figure_set = self.main_window.figure_set_threshold_equation

    def result_visualization(self, estimated_spike_threshold, **kwargs):
        axes = self.main_window.names['axes_Vth']
        ax_1 = axes[(1, 1)]
        ax_2 = axes[(1, 2)]
        ax_3 = axes[(2, 1)]
        ax_4 = axes[(2, 2)]

        ax_1.cla()
        ax_2.cla()
        ax_3.cla()
        ax_4.cla()

        timestamp = kwargs['timestamp']
        voltage = kwargs['voltage']
        time_threshold_estimation = kwargs['time_threshold_estimation']
        time_window_sigma = kwargs['time_window_sigma']
        ThresholdEquation = kwargs['threshold_equation']
        dt = timestamp[1] - timestamp[0]

        theta = solve_threshold_model_euler(dt=dt, ThresholEquation=ThresholdEquation, **kwargs)
        theta = self.data['All']['theta']['theta']
        time_threshold_predict_all, threshold_predict_all = predict_spike_count(voltage=voltage, timestamp=timestamp,
                                                                        theta=theta)
        time_threshold_predict_AP = np.array(self.data['All']['timestamp']['timestamp_Vth_pred'])
        threshold_predict_AP = np.array(self.data['All']['features']['Vth_pred'])

        coincident_predict_index, coincident_spike_num = coincident_spike_count(
            time_threshold_predict_AP=time_threshold_predict_AP, time_threshold_estimation=time_threshold_estimation,
            time_window=time_window_sigma)

        N_coinc = coincident_spike_num

        ax_1.plot(timestamp, voltage, color="black", zorder=1)
        ax_1.plot(timestamp, theta, color="red", zorder=2)
        ax_1.scatter(time_threshold_predict_all, threshold_predict_all, color="blue", zorder=3,
                     label=f'Predicted spike:{len(threshold_predict_all)}')
        ax_1.scatter(time_threshold_predict_AP[coincident_predict_index], threshold_predict_AP[coincident_predict_index],
                     color="green", zorder=4, label=f'Coincident spike: {N_coinc}')
        ax_1.scatter(time_threshold_estimation, estimated_spike_threshold, color="purple", zorder=5,
                     label=f'Measured spike: {len(estimated_spike_threshold)}')

        y_max, y_min = max(voltage), min(voltage)
        for i in time_threshold_estimation:
            ax_1.fill_between([i, i + time_window_sigma], y_min, y_max, color="grey", alpha=0.3, zorder=0)
            ax_1.fill_between([i - time_window_sigma, i], y_min, y_max, color="grey", alpha=0.3, zorder=0)

        ax_1.set_xlabel('Time (ms)')
        ax_1.set_ylabel('Voltage (mV)')
        ax_1.legend()

        start, stop = int(np.min(voltage)), int(np.max(voltage))
        x_lim = (start, stop)
        x = np.linspace(start, stop, 1 + 100 * (stop - start))
        threshold_equation = kwargs['threshold_equation']
        theta_inf = threshold_equation.theta_inf(x,**kwargs)

        ax_2.plot(x, theta_inf, zorder=2, label='Steady-state')
        ax_2.plot(x, x, color='black', linestyle='--')
        ax_2.set_xlim(x_lim)
        ax_2.set_xlabel('Voltage (mV)')
        ax_2.set_ylabel('Steady state theta (mV)')
        ax_2.legend()

        ax_3.plot(voltage, theta)
        ax_3.plot(theta, theta, color='grey', linestyle=':')
        ax_3.set_xlabel('Voltage (mV)')
        ax_3.set_ylabel('Theta (mV)')

        ax_4.scatter(estimated_spike_threshold, threshold_predict_AP, color='r')
        ax_4.plot(estimated_spike_threshold, estimated_spike_threshold, 'k--')
        ax_4.set_xlabel('Estimated Vth (mV)')
        ax_4.set_ylabel('Predicted Vth (mV)')

        self.main_window.names['Canvas_Vth'].draw()
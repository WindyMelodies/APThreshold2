"""Window for configuring, fitting, and applying dynamic threshold models."""
import time
import sqlite3
import pandas as pd
import os
from ui.auto_extract_AP_window import AutoExtractAPWindow
from utils import config
from ui.batch_progress_dialog import BatchProgressDialog
from PySide6.QtCore import QCoreApplication, Qt, QObject, Signal
import pickle
import sys
import traceback
import matplotlib.pyplot as plt
import numpy as np
from PySide6.QtWidgets import QMessageBox, QDialog
from ui.html_mathml import load_html_content
from ui.ui_Configure_parameters_winodw_workflow1 import Ui_ConfigureEquationParametersWindow
from utils.condition_check import data_exists_check, data_source_check, spike_check
from utils.curvature_based_method import calculate_all_ISI, peak_time
from utils.exceptions import OptimizationInterruptedException
from utils.objective_function import calculate_gama_factor_reverse, predict_spike_count, \
    coincident_spike_count
from utils.threshold_equation import FormOne, solve_threshold_model_euler, FormTwo, FormThree
import cma
from utils.tools import get_voltage_from_data, get_timestamp_from_data, sweep_exists, save_tree_to_sqlite, \
    save_array_to_sqlite, save_vth_data_predefined_model_to_excel

def cur_rec_name(main_window):
    cur_item = main_window.widget_physiological_data.listWidget_imported_recordings.currentItem()
    return cur_item.text()

class ConfigureEquationParametersWindow(QDialog, Ui_ConfigureEquationParametersWindow):
    """Window for setting threshold model parameters, running optimization, and batch spike prediction."""
    def __init__(self, equation_index, equation_option_combobox, main_window):
        super().__init__()
        self.progress_dialog = None
        self.time = None
        self.best_solution = None
        self.main_window = main_window
        self.threshold_equation_name = None
        self.param_info_equation_dynamics = None
        self.param_info_equation_origin = None
        self.param_info_equation_rectifier = None
        self.param_info_equation = None
        self.params_name = None
        self.params_res = {}
        self.equation_pack = {'1': FormOne, '2': FormTwo, '3': FormThree}
        self.fixed_parameter_values = None
        self.equation_index = equation_index
        self.gama_factor_val = None
        self.equation_option_combobox = equation_option_combobox

        self.signal_emitter = SignalEmitter()
        self.is_interrupted = False
        self.setupUi(self)
        self.setWindowModality(Qt.WindowModal)
        self.init_ui()
        self.signal_slot()
        self.pushButton_terminate.setEnabled(False)

        self.path = None
        self.fig, self.axes = plt.subplots(2, 2)


    def signal_slot(self):
        self.doubleSpinBox_time_window_gama_factor.valueChanged.connect(self.time_window_changed)
        self.webEngineView.page().loadFinished.connect(self.adjust_height)
        self.pushButton_canel.clicked.connect(self.close)
        self.pushButton_run.clicked.connect(self.optimize_equation_params)
        self.signal_emitter.finish_signal.connect(self.on_optimization_finished)
        self.signal_emitter.batch_plots_signal.connect(self.handle_batch_plots_in_main_thread)

        self.pushButton_terminate.clicked.connect(self.stop_optimization)
        self.pushButton_OK.clicked.connect(self.ok_clicked)
        self.comboBox_algorithm.currentIndexChanged.connect(self.algorithm_panel_change)

        self.checkBox_batch_predict.stateChanged.connect(self.on_checkbox_batch_predict_changed)
        self.checkBox_batch_optimize.stateChanged.connect(self.on_checkbox_batch_optimize_changed)

    def time_window_changed(self):
        val= self.doubleSpinBox_time_window_gama_factor.value()
        self.main_window.threshold_equation_workflow_1_panel.doubleSpinBox_time_window.setValue(val)

    def on_checkbox_batch_predict_changed(self, state):
        if state:
            self.checkBox_batch_optimize.setChecked(False)

    def on_checkbox_batch_optimize_changed(self, state):
        if state:
            self.checkBox_batch_predict.setChecked(False)

    def optimize_equation_params(self):
        self.is_interrupted = False
        self.pushButton_run.setEnabled(False)
        self.pushButton_terminate.setEnabled(True)

        self.plainTextEdit_optimization.clear()
        self.plainTextEdit_optimization.appendPlainText("Fitting equation parameters...")

        # sys.stdout = self.stdout_redirector

        if self.checkBox_batch_optimize.isChecked():
            total_tasks = self.main_window.widget_physiological_data.listWidget_imported_recordings.count()
            if total_tasks > 0:
                self.progress_dialog = BatchProgressDialog(total_tasks=total_tasks, parent=self.main_window)
                self.progress_dialog.btn_cancel.clicked.connect(self.stop_optimization)
                self.progress_dialog.setWindowModality(Qt.ApplicationModal)
                self.signal_emitter.progress_signal.connect(self.progress_dialog.update_progress)
                self.progress_dialog.show()
                self.execute_batch_optimize()
        else:
            self.fit_equation_parameters()

    def execute_batch_optimize(self):
        """Fit the selected dynamic threshold model for all imported recordings."""
        main_win = self.main_window
        config.batch_optimization = True

        total_tasks = main_win.widget_physiological_data.listWidget_imported_recordings.count()
        if total_tasks == 0:
            self.signal_emitter.finish_signal.emit("Error: No imported recordings found for batch optimization!")
            config.batch_optimization = False
            return
        batch_recordings = [main_win.widget_physiological_data.listWidget_imported_recordings.item(i).text()
                            for i in range(total_tasks)]

        conn = sqlite3.connect(config.db_path)
        cursor = conn.cursor()
        if not sweep_exists(table_name='AP_bounds', sweep_name=batch_recordings[0], conn=conn):
            self.signal_emitter.finish_signal.emit("Error: No estimated threshold for all recordings!")
            config.batch_optimization = False
            conn.close()
            return

        cursor.execute('DELETE FROM predicted_threshold')
        conn.commit()

        success = True
        fitted_results_equation_paras = []
        fitted_results_gamma_factor = []
        vth_pred_info = []

        # Create a folder to save optimization logs
        raw_data_dir = os.path.join('Results', config.batch_dir_name, 'logger_data')
        os.makedirs(raw_data_dir, exist_ok=True)

        for idx, rec_name in enumerate(batch_recordings):
            progress_pct = int((idx + 1) / total_tasks * 100)
            progress_msg = f"Processing ({idx + 1}/{total_tasks}): {rec_name}"
            self.signal_emitter.progress_signal.emit(progress_pct, progress_msg)
            QCoreApplication.processEvents()

            if self.is_interrupted:
                success = False
                cursor.execute('DELETE FROM predicted_threshold')
                config.batch_optimization = False
                conn.commit()
                break

            try:
                cur_item = main_win.widget_physiological_data.listWidget_imported_recordings.item(idx)
                main_win.widget_physiological_data.listWidget_imported_recordings.setCurrentItem(cur_item)
                main_win.widget_physiological_data.listWidget_imported_recordings.itemClicked.emit(cur_item)

            except Exception as e:
                continue

            try:
                res_status, _ = self.fit_equation_parameters()

                if self.is_interrupted:
                    success = False
                    break

                if res_status == 0:
                    continue

                best_sol = self.best_solution
                gamma = self.gama_factor_val
                self.ok_clicked(batch_optimize=True)

                data = self.main_window.threshold_equation_workflow_1_panel.data
                vth_pred = data['All']['features']['Vth_pred']
                vth_pred_info.append([np.min(vth_pred), np.max(vth_pred), np.mean(vth_pred), np.std(vth_pred), vth_pred])

                param_dict = {self.params_name[i]: best_sol[i] for i in range(len(self.params_name))}
                import json
                param_json = json.dumps(param_dict)

                save_tree_to_sqlite(conn=conn, table_name='predicted_threshold', sweep_name=rec_name,
                                    current_sweep_dict=data)

                cursor.execute('''
                        INSERT OR REPLACE INTO fitting_results (path, threshold_equation_parameters, gamma_factor)
                        VALUES (?, ?, ?)
                    ''', (rec_name, param_json, gamma))
                conn.commit()

                fitted_results_equation_paras.append(param_dict)
                fitted_results_gamma_factor.append(gamma)

            except OptimizationInterruptedException:
                success = False
                break
            except Exception as e:
                traceback.print_exc()
                continue

        conn.close()
        if success and fitted_results_gamma_factor:
            try:
                self.save_fitting_results_to_excel(batch_recordings, fitted_results_equation_paras,
                                                   fitted_results_gamma_factor, vth_pred_info)
                self.handle_batch_plots_in_main_thread(
                    batch_recordings,
                    fitted_results_equation_paras,
                    fitted_results_gamma_factor,
                    vth_pred_info
                )
                self.on_optimization_finished("Batch Completed Success")
                self.close()

            except Exception as e:
                self.on_optimization_finished(f"Error: {str(e)}")
        else:
            self.on_optimization_finished("Batch Interrupted")

    def save_fitting_results_to_excel(self, rec_names, fitted_results_equation_paras, fitted_results_gamma_factor,
                                      vth_pred_info):
        """Save fitted parameters, best gamma factors, and predicted Vth voltage to Excel."""
        rows = []
        for idx, gamma in enumerate(fitted_results_gamma_factor):
            row_dict = {'Recording': rec_names[idx]} | fitted_results_equation_paras[idx] | {
                'gamma_factor': gamma,
                'min Vth': vth_pred_info[idx][0],
                'max Vth': vth_pred_info[idx][1],
                'mean Vth': vth_pred_info[idx][2],
                'std': vth_pred_info[idx][3],
                'Threshold voltages': vth_pred_info[idx][3]
            }
            rows.append(row_dict)
        df = pd.DataFrame(rows)
        excel_path = os.path.join('Results', config.batch_dir_name,
                                  f"predicted_threshold.xlsx")
        config.fitting_results_excel_path = excel_path
        df.to_excel(excel_path, index=False)

    def save_gamma_factor_to_fig(self, fitted_results_gamma_factor):
        """Plot and save the distribution of best gamma factors."""
        # 1. Remove invalid values
        gama_array = np.array(fitted_results_gamma_factor).flatten()
        gama_array = gama_array[np.isfinite(gama_array)]
        n = len(gama_array)
        print(f"Gamma factor count: {n}")
        print(f'gama_array:{gama_array}')
        if n == 0:
            print("Warning: No valid data. Skipping figure generation.")
            return

        # 2. Calculate histogram from 0 to 1 with bin width 0.01
        fig, ax = plt.subplots(figsize=(3.5, 2.625))
        bins = 100
        range_min, range_max = 0.0, 1.0
        counts, bin_edges = np.histogram(gama_array, bins=bins, range=(range_min, range_max))
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        bin_width = bin_edges[1] - bin_edges[0]  # = 0.01

        ax.bar(bin_centers, counts, width=bin_width,
               color='#2C3E50', edgecolor='black',
               linewidth=0.5, alpha=0.8, align='center')

        ax.set_xlim(0., 1.05)
        ax.set_xlabel(r'$\Gamma$', fontsize=13)
        ax.set_ylabel('Number of fitting tasks', fontsize=13)
        ax.yaxis.grid(True, linestyle='--', linewidth=0.5, color='gray', alpha=0.5)
        ax.set_axisbelow(True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        # 3. Save figure
        save_dir = os.path.join('Results', config.batch_dir_name)

        save_path = os.path.join(save_dir, "gamma_factor_distribution.png")
        plt.tight_layout()
        plt.savefig(save_path, dpi=300)
        plt.close(fig)

    def save_theta_inf_to_fig(self, fitted_results_equation_paras):
        """Plot and save the mean and std of fitted steady-state threshold."""
        len_params = len(fitted_results_equation_paras[0])
        if len_params == 5:
            theta_inf_func = FormOne.theta_inf
        elif len_params == 4:
            theta_inf_func = FormTwo.theta_inf
        else:
            theta_inf_func = FormThree.theta_inf

        Vm_range = np.linspace(-80, 0, 500)
        num_sweeps = len(fitted_results_equation_paras)
        all_curves = np.zeros((num_sweeps, len(Vm_range)))

        for j, params in enumerate(fitted_results_equation_paras):
            if len_params == 5:
                all_curves[j, :] = theta_inf_func(v=Vm_range, **params)
            elif len_params == 4:
                all_curves[j, :] = theta_inf_func(v=Vm_range, **params)
            else:
                for i in range(len(Vm_range)):
                    all_curves[j, i] = theta_inf_func(v=Vm_range[i], **params)

        mean_curve = np.mean(all_curves, axis=0)
        std_curve = np.std(all_curves, axis=0)

        fig, ax = plt.subplots(figsize=(3.5, 2.625))
        ax.plot(Vm_range, mean_curve, color='#D62728', linewidth=2, label='Mean')
        ax.fill_between(Vm_range, mean_curve - std_curve, mean_curve + std_curve,
                        color='gray', alpha=0.4, label='Std')
        ax.plot(Vm_range, Vm_range, 'k--', linewidth=1, alpha=0.7, label='Identity')

        ax.grid(True, linestyle=':', alpha=0.6)
        ax.set_xlabel(r'$V$ (mV)', fontsize=10)
        ax.set_ylabel(r'$\theta_\infty$ (mV)', fontsize=10)
        ax.legend(loc='upper left', fontsize=8)

        plt.tight_layout()
        plt.savefig(os.path.join('Results', config.batch_dir_name, "theta_inf.png"), dpi=300)
        plt.close(fig)

    def fit_equation_parameters(self):
        """Fit dynamic threshold model parameters using CMA-ES."""
        threshold_equation = None

        if data_exists_check(main_window=self.main_window):
            data_source, voltage_option, data, dt = data_source_check(self.main_window)
            voltage = np.array(get_voltage_from_data(data=data, data_source=data_source,
                                                     voltage_option=voltage_option))
            timestamp = np.array(get_timestamp_from_data(data=data))
            spike, spike_count, spike_flag = spike_check(voltage)

            if spike:
                if spike_count >= 2:
                    list_voltage_max, list_voltage_max_moment, list_index_voltage_max = peak_time(
                        spike_flag=spike_flag, voltage=voltage, timestamp=timestamp)

                    ISIs, _ = calculate_all_ISI(
                        list_voltage_max_moment=list_voltage_max_moment,
                        list_voltage_max=list_voltage_max)
                else:
                    msg_box = QMessageBox(QMessageBox.Information, 'Message', 'Spike number is less than two!')
                    msg_box.exec()
                    return 0
            else:
                msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No action potential!')
                msg_box.exec()
                return 0

            if self.main_window.CurvatureSpikeThreshold:
                time_threshold_estimation = self.main_window.CurvatureSpikeThreshold.data['All']['timestamp'][
                    'timestamp_Vth']
                estimated_spike_threshold = self.main_window.CurvatureSpikeThreshold.data['All']['features'][
                    'Vth']
            else:
                msg_box = QMessageBox(QMessageBox.Information, 'Message',
                                      'No estimated threshold voltage for optimization!')
                msg_box.exec()
                return 0
        else:
            msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No spike data!')
            msg_box.exec()
            return 0

        if (self.stackedWidget_equation_parameters.currentIndex() + 1) == 1:
            self.update_equation_origin_param_info()
            self.param_info_equation = self.param_info_equation_origin
            threshold_equation = FormOne
        elif (self.stackedWidget_equation_parameters.currentIndex() + 1) == 2:
            self.update_equation_rectifier_param_info()
            self.param_info_equation = self.param_info_equation_rectifier
            threshold_equation = FormTwo
        elif (self.stackedWidget_equation_parameters.currentIndex() + 1) == 3:
            self.update_equation_dynamics_param_info()
            self.param_info_equation = self.param_info_equation_dynamics
            threshold_equation = FormThree

        equation_name = threshold_equation.__name__
        kwargs_threshold_equation = {'ThresholdEquation': threshold_equation}
        self.params_name = threshold_equation.params_name

        real_bounds = [[], []]
        for i in self.param_info_equation:
            real_bounds[0].append(self.param_info_equation[i]['bounds'][0])
            real_bounds[1].append(self.param_info_equation[i]['bounds'][1])
        real_bounds = np.array(real_bounds)

        time_window_sigma = float(self.doubleSpinBox_time_window_gama_factor.value())
        objective_function = calculate_gama_factor_reverse
        AP_bounds = []
        dt = timestamp[1] - timestamp[0]
        for i in self.main_window.AP:
            AP_bounds.append((int(self.main_window.AP[i]['start'] / dt), int(self.main_window.AP[i]['stop'] / dt)))

        kwargs_objective_function = {"timestamp": timestamp, "voltage": voltage,
                                     "time_threshold_estimation": time_threshold_estimation,
                                     'estimated_spike_threshold': estimated_spike_threshold, 'AP_bounds': AP_bounds,
                                     "ISIs": ISIs, "time_window_sigma": time_window_sigma,
                                     "lower_bounds": real_bounds[0], "upper_bounds": real_bounds[1]}
        virtual_bounds = [np.zeros(len(threshold_equation.params_name)), np.ones(len(threshold_equation.params_name))]

        kwargs = kwargs_threshold_equation | kwargs_objective_function
        optimization_algorithm_option = self.comboBox_algorithm.currentIndex() + 1
        _logger = None
        iteration_records = []

        def format_time_mmss(seconds):
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes:02d}:{secs:02d}"

        def my_callback(es_obj):
            elapsed = time.time() - self.time
            record = {
                'iteration': es_obj.countiter,  # Current iteration number
                'fevals': es_obj.countevals,  # Total function evaluations
                'best_f': -es_obj.best.f,  # Best gamma factor
                'best_x': real_bounds[0] + np.array(es_obj.best.x) * (real_bounds[1] - real_bounds[0]),  # Best parameters in real scale
                'sigma': es_obj.sigma,  # Current step size
                'elapsed':elapsed
            }
            iteration_records.append(record)

            time_str = format_time_mmss(elapsed)
            log_text = (f"Iter: {record['iteration']:4d} | "
                        f"gamma factor: {record['best_f']:.6e} | "
                        f"step size: {record['sigma']:.4f} | "
                        f"time: {time_str}")
            self.plainTextEdit_optimization.appendPlainText(log_text)
            QCoreApplication.processEvents()

            # Stop optimization if the user clicked Terminate
            if self.is_interrupted:
                es_obj.stopbit = ['Optimization terminated']
                self.plainTextEdit_optimization.appendPlainText('Optimization terminated!')
        try:
            x0_real = self.get_initial_value()
            x0_virtual = (x0_real - real_bounds[0]) / (real_bounds[1] - real_bounds[0])
            if optimization_algorithm_option == 1:
                sigma = self.doubleSpinBox_cmaes_sigma.value()
                pop_size = self.spinBox_cmaes_popsize.value()
                max_iter = self.spinBox_cmaes_maxiter.value()
                tol_fun = self.doubleSpinBox_cmaes_tolfun.value()
                cur_rec_text = cur_rec_name(self.main_window)
                _logger = cma.CMADataLogger(f'cma_run_{cur_rec_text}_')
                es = cma.CMAEvolutionStrategy(
                    x0=x0_virtual,
                    sigma0=sigma,
                    inopts={
                        'bounds': virtual_bounds,
                        'maxiter': max_iter,
                        'popsize': pop_size,
                        'tolfun': tol_fun,
                        'tolflatfitness': 5,
                        'tolx': 1e-8,
                        'verbose': 1,
                    }
                )
                self.time = time.time()
                es.optimize(objective_function, args=[kwargs], callback=my_callback)
                es.result_pretty()
                result = es.result
                best_solution = real_bounds[0] + np.array(result[0]) * (real_bounds[1] - real_bounds[0])
                self.gama_factor_val = -result[1]
                end_text = (
                    f"Optimization success!\n"
                    f"Best objective value: {-result[1]:.6e}\n"
                    f"Best solution: {best_solution}\n")
                self.plainTextEdit_optimization.appendPlainText(end_text)
                QCoreApplication.processEvents()

            self.best_solution = best_solution
            self.signal_emitter.finish_signal.emit(f"best solution = {best_solution}")
            self.update_fixed_value_button(equation_name=equation_name, best_solution=best_solution)

        except OptimizationInterruptedException as e:
            self.signal_emitter.finish_signal.emit(f"{e}")
            return 0, None
        except Exception as e:
            traceback_str = traceback.format_exc()
            print(traceback_str)
            self.signal_emitter.finish_signal.emit(traceback_str)
            return 0, None

        rec_name = cur_rec_name(self.main_window)
        logger_dict = iteration_records
        safe_rec_name = rec_name.replace('/', '_').replace('\\', '_')
        pickle_filename = f"{safe_rec_name}_run.pkl"
        if config.batch_dir_name:
            logger_dir = os.path.join('Results', config.batch_dir_name, 'logger_data')
            if os.path.exists(logger_dir):
                pickle_filepath = os.path.join(logger_dir, pickle_filename)
                with open(pickle_filepath, 'wb') as f:
                    pickle.dump(logger_dict, f)
        return 1, _logger

    def handle_batch_plots_in_main_thread(self, batch_recordings, fitted_results_equation_paras, fitted_results_gamma_factor, vth_pred_info):
        """Save resulting figures."""
        self.save_gamma_factor_to_fig(fitted_results_gamma_factor)
        self.save_theta_inf_to_fig(fitted_results_equation_paras)


    def result_visualization(self, estimated_spike_threshold, path=None, **kwargs):
        ax_1, ax_2, ax_3, ax_4 = self.axes[0, 0], self.axes[0, 1], self.axes[1, 0], self.axes[1, 1]
        ax_1.cla()
        ax_2.cla()
        ax_3.cla()
        ax_4.cla()

        timestamp = kwargs['timestamp']
        voltage = kwargs['voltage']
        time_threshold_estimation = kwargs['time_threshold_estimation']
        time_window_sigma = kwargs['time_window_sigma']
        ThresholdEquation = kwargs['ThresholdEquation']
        ISIs = kwargs['ISIs']
        dt = timestamp[1] - timestamp[0]

        theta = solve_threshold_model_euler(dt=dt, ThresholEquation=ThresholdEquation, **kwargs)
        time_threshold_predict, threshold_predict = predict_spike_count(voltage=voltage, timestamp=timestamp,
                                                                        theta=theta)
        time_threshold_predict = np.array(time_threshold_predict)
        threshold_predict = np.array(threshold_predict)

        coincident_predict_index, coincident_spike_num = coincident_spike_count(
            time_threshold_predict_AP=time_threshold_predict, time_threshold_estimation=time_threshold_estimation,
            time_window=time_window_sigma)

        N_coinc = coincident_spike_num

        ax_1.plot(timestamp, voltage, color="black", zorder=1)
        ax_1.plot(timestamp, theta, color="red", zorder=2)
        ax_1.scatter(time_threshold_predict, threshold_predict, color="blue", zorder=3,
                     label=f'Predicted:{len(threshold_predict)}')
        ax_1.scatter(time_threshold_predict[coincident_predict_index], threshold_predict[coincident_predict_index],
                     color="green", zorder=4, label=f'Coincident: {N_coinc}')
        ax_1.scatter(time_threshold_estimation, estimated_spike_threshold, color="purple", zorder=5,
                     label=f'Estimated: {len(estimated_spike_threshold)}')

        y_max, y_min = max(voltage), min(voltage)
        for i in time_threshold_estimation:
            ax_1.fill_between([i, i + time_window_sigma], y_min, y_max, color="grey", alpha=0.3, zorder=0)
            ax_1.fill_between([i - time_window_sigma, i], y_min, y_max, color="grey", alpha=0.3, zorder=0)

        ax_1.set_xlabel('Time (ms)')
        ax_1.set_ylabel('Voltage (mV)')
        ax_1.legend()

        # start, stop = int(np.min(voltage)), int(np.max(voltage))
        # x_lim = (start, stop)
        # x = np.linspace(start, stop, 1 + 100 * (stop - start))
        # ax_2.plot(x, theta_inf, zorder=2, label='Steady-state')
        # ax_2.plot(x, x, color='black', linestyle='--')
        # ax_2.set_xlim(x_lim)
        # ax_2.set_xlabel('Voltage (mV)')
        # ax_2.set_ylabel('Steady state theta (mV)')
        # ax_2.legend()

        ax_3.plot(voltage, theta)
        ax_3.plot(theta, theta, color='grey', linestyle=':')
        ax_3.set_xlabel('Voltage (mV)')
        ax_3.set_ylabel('Theta (mV)')

        ax_4.scatter(estimated_spike_threshold, threshold_predict, color='r')
        ax_4.plot(estimated_spike_threshold, estimated_spike_threshold, 'k--')
        ax_4.set_xlabel('Estimated Vth (mV)')
        ax_4.set_ylabel('Predicted Vth (mV)')

        self.main_window.names['Canvas_Vth'].draw()

    def update_equation_dynamics_param_info(self):
        self.param_info_equation_dynamics = {
            'tau_theta': {"bounds": [], "final_value": 0.0}, 'beta': {"bounds": [], "final_value": 0.0},
            'ka': {"bounds": [], "final_value": 0.0}, 'ki': {"bounds": [], "final_value": 0.0},
            'Vi': {"bounds": [], "final_value": 0.0}, 'VT': {"bounds": [], "final_value": 0.0}
        }
        self.param_info_equation_dynamics['tau_theta'][
            'final_value'] = self.doubleSpinBox_tao_theta_dynamics_fixed.value()
        self.param_info_equation_dynamics['beta']['final_value'] = self.doubleSpinBox_beta_dynamics_fixed.value()
        self.param_info_equation_dynamics['ka']['final_value'] = self.doubleSpinBox_ka_dynamics_fixed.value()
        self.param_info_equation_dynamics['ki']['final_value'] = self.doubleSpinBox_ki_dynamics_fixed.value()
        self.param_info_equation_dynamics['Vi']['final_value'] = self.doubleSpinBox_Vi_dynamics_fixed.value()
        self.param_info_equation_dynamics['VT']['final_value'] = self.doubleSpinBox_VT_dynamics_fixed.value()

        self.param_info_equation_dynamics['tau_theta']['bounds'] = [self.doubleSpinBox_tao_theta_dynamics_min.value(),
                                                                    self.doubleSpinBox_tao_theta_dynamics_max.value()]
        self.param_info_equation_dynamics['beta']['bounds'] = [self.doubleSpinBox_beta_dynamics_min.value(),
                                                                self.doubleSpinBox_beta_dynamics_max.value()]
        self.param_info_equation_dynamics['ka']['bounds'] = [self.doubleSpinBox_ka_dynamics_min.value(),
                                                             self.doubleSpinBox_ka_dynamics_max.value()]
        self.param_info_equation_dynamics['ki']['bounds'] = [self.doubleSpinBox_ki_dynamics_min.value(),
                                                             self.doubleSpinBox_ki_dynamics_max.value()]
        self.param_info_equation_dynamics['Vi']['bounds'] = [self.doubleSpinBox_Vi_dynamics_min.value(),
                                                             self.doubleSpinBox_Vi_dynamics_max.value()]
        self.param_info_equation_dynamics['VT']['bounds'] = [self.doubleSpinBox_VT_dynamics_min.value(),
                                                             self.doubleSpinBox_VT_dynamics_max.value()]

    def get_initial_value(self):
        equation_index = self.stackedWidget_equation_parameters.currentIndex() + 1
        initial_value = []
        if equation_index == 3:
            initial_value.extend([self.doubleSpinBox_tao_theta_dynamics_initial.value(),
                                  self.doubleSpinBox_beta_dynamics_initial.value(),
                                  self.doubleSpinBox_ka_dynamics_initial.value(),
                                  self.doubleSpinBox_ki_dynamics_initial.value(),
                                  self.doubleSpinBox_Vi_dynamics_initial.value(),
                                  self.doubleSpinBox_VT_dynamics_initial.value()])
        elif equation_index == 1:
            initial_value.extend(
                [self.doubleSpinBox_tao_theta_origin_initial.value(), self.doubleSpinBox_ka_origin_initial.value(),
                 self.doubleSpinBox_ki_origin_initial.value(), self.doubleSpinBox_Vi_origin_initial.value(),
                 self.doubleSpinBox_VT_origin_initial.value()])
        elif equation_index == 2:
            initial_value.extend([self.doubleSpinBox_tao_theta_rectifier_initial.value(),
                                  self.doubleSpinBox_alpha_rectifier_initial.value(),
                                  self.doubleSpinBox_Vi_rectifier_initial.value(),
                                  self.doubleSpinBox_VT_rectifier_initial.value()])
        return np.array(initial_value)

    def update_equation_origin_param_info(self):
        self.param_info_equation_origin = {
            'tau_theta': {"bounds": [], "final_value": 0.0}, 'ka': {"bounds": [], "final_value": 0.0},
            'ki': {"bounds": [], "final_value": 0.0}, 'Vi': {"bounds": [], "final_value": 0.0},
            'VT': {"bounds": [], "final_value": 0.0}
        }
        self.param_info_equation_origin['tau_theta'][
            'final_value'] = self.doubleSpinBox_tao_theta_origin_fixed.value()
        self.param_info_equation_origin['ka']['final_value'] = self.doubleSpinBox_ka_origin_fixed.value()
        self.param_info_equation_origin['ki']['final_value'] = self.doubleSpinBox_ki_origin_fixed.value()
        self.param_info_equation_origin['Vi']['final_value'] = self.doubleSpinBox_Vi_origin_fixed.value()
        self.param_info_equation_origin['VT']['final_value'] = self.doubleSpinBox_VT_origin_fixed.value()

        self.param_info_equation_origin['tau_theta']['bounds'] = [self.doubleSpinBox_tao_theta_origin_min.value(),
                                                                  self.doubleSpinBox_tao_theta_origin_max.value()]
        self.param_info_equation_origin['ka']['bounds'] = [self.doubleSpinBox_ka_origin_min.value(),
                                                           self.doubleSpinBox_ka_origin_max.value()]
        self.param_info_equation_origin['ki']['bounds'] = [self.doubleSpinBox_ki_origin_min.value(),
                                                           self.doubleSpinBox_ki_origin_max.value()]
        self.param_info_equation_origin['Vi']['bounds'] = [self.doubleSpinBox_Vi_origin_min.value(),
                                                           self.doubleSpinBox_Vi_origin_max.value()]
        self.param_info_equation_origin['VT']['bounds'] = [self.doubleSpinBox_VT_origin_min.value(),
                                                           self.doubleSpinBox_VT_origin_max.value()]

    def update_equation_rectifier_param_info(self):
        self.param_info_equation_rectifier = {
            'tau_theta': {"bounds": [], "final_value": 0.0}, 'alpha': {"bounds": [], "final_value": 0.0},
            'Vi': {"bounds": [], "final_value": 0.0}, 'VT': {"bounds": [], "final_value": 0.0}
        }
        self.param_info_equation_rectifier['tau_theta'][
            'final_value'] = self.doubleSpinBox_tao_theta_rectifier_fixed.value()
        self.param_info_equation_rectifier['alpha']['final_value'] = self.doubleSpinBox_alpha_rectifier_fixed.value()
        self.param_info_equation_rectifier['Vi']['final_value'] = self.doubleSpinBox_Vi_rectifier_fixed.value()
        self.param_info_equation_rectifier['VT']['final_value'] = self.doubleSpinBox_VT_rectifier_fixed.value()

        self.param_info_equation_rectifier['tau_theta']['bounds'] = [self.doubleSpinBox_tao_theta_rectifier_min.value(),
                                                                     self.doubleSpinBox_tao_theta_rectifier_max.value()]
        self.param_info_equation_rectifier['alpha']['bounds'] = [self.doubleSpinBox_alpha_rectifier_min.value(),
                                                                 self.doubleSpinBox_alpha_rectifier_max.value()]
        self.param_info_equation_rectifier['Vi']['bounds'] = [self.doubleSpinBox_Vi_rectifier_min.value(),
                                                              self.doubleSpinBox_Vi_rectifier_max.value()]
        self.param_info_equation_rectifier['VT']['bounds'] = [self.doubleSpinBox_VT_rectifier_min.value(),
                                                              self.doubleSpinBox_VT_rectifier_max.value()]

    def update_fixed_value_button(self, equation_name, best_solution):
        if equation_name == 'FormThree':
            fixed_value_button_group = [self.doubleSpinBox_tao_theta_dynamics_fixed,
                                        self.doubleSpinBox_beta_dynamics_fixed,
                                        self.doubleSpinBox_ka_dynamics_fixed, self.doubleSpinBox_ki_dynamics_fixed,
                                        self.doubleSpinBox_Vi_dynamics_fixed, self.doubleSpinBox_VT_dynamics_fixed]
        elif equation_name == 'FormOne':
            fixed_value_button_group = [self.doubleSpinBox_tao_theta_origin_fixed, self.doubleSpinBox_ka_origin_fixed,
                                        self.doubleSpinBox_ki_origin_fixed, self.doubleSpinBox_Vi_origin_fixed,
                                        self.doubleSpinBox_VT_origin_fixed]
        elif equation_name == 'FormTwo':
            fixed_value_button_group = [self.doubleSpinBox_tao_theta_rectifier_fixed,
                                        self.doubleSpinBox_alpha_rectifier_fixed,
                                        self.doubleSpinBox_Vi_rectifier_fixed, self.doubleSpinBox_VT_rectifier_fixed]
        for i in range(len(fixed_value_button_group)):
            fixed_value_button_group[i].setValue(best_solution[i])

    def init_ui(self):
        math_html = load_html_content('../ui/gama_factor.html')
        self.webEngineView.setHtml(math_html)

        if self.equation_index == 1:
            self.stackedWidget_equation_parameters.setCurrentIndex(0)
            self.threshold_equation_name = "Form 1"
        elif self.equation_index == 2:
            self.stackedWidget_equation_parameters.setCurrentIndex(1)
            self.threshold_equation_name = "Form 2"
        elif self.equation_index == 3:
            self.stackedWidget_equation_parameters.setCurrentIndex(2)
            self.threshold_equation_name = "Form 3"

    def algorithm_panel_change(self):
        index = self.comboBox_algorithm.currentIndex()
        self.stackedWidget_optimization_algorithm.setCurrentIndex(index)

    def close(self):
        self.equation_option_combobox.setEnabled(True)
        super().close()

    def closeEvent(self, event):
        self.equation_option_combobox.setEnabled(True)
        super().closeEvent(event)


    def on_optimization_finished(self, msg):
        self.pushButton_run.setEnabled(True)
        self.pushButton_terminate.setEnabled(False)
        if msg == "Batch Completed Success":
            if hasattr(self, 'progress_dialog') and self.progress_dialog:
                self.progress_dialog.close()

            QMessageBox.information(
                self, "Batch Finished",
                f"Batch optimization completed successfully.\n\n Results saved to:\n{config.fitting_results_excel_path}\n\n"
                f"Generated plots (Gamma factors & Steady-state θ) have been saved to the same directory."
            )

            main_win = self.main_window
            if main_win.widget_physiological_data.listWidget_imported_recordings.count() > 0:
                cur_item = main_win.widget_physiological_data.listWidget_imported_recordings.item(0)
                main_win.widget_physiological_data.listWidget_imported_recordings.setCurrentItem(cur_item)
                main_win.widget_physiological_data.listWidget_imported_recordings.itemClicked.emit(cur_item)

        elif msg == "Batch Interrupted":
            if hasattr(self, 'progress_dialog') and self.progress_dialog:
                self.progress_dialog.close()
            QMessageBox.warning(self, "Batch Interrupted", "The batch optimization was terminated by user.")
        elif msg.startswith("Error:"):
            if hasattr(self, 'progress_dialog') and self.progress_dialog:
                self.progress_dialog.close()
            QMessageBox.critical(self, "Batch Error", f"An error occurred during batch execution:\n{msg}")

    def stop_optimization(self):
        self.plainTextEdit_optimization.appendPlainText("Requesting optimization interruption...")
        self.pushButton_terminate.setEnabled(False)
        self.is_interrupted = True
        # sys.stdout = self._original_stdout

    def ok_clicked(self, batch_optimize=False):
        if (self.stackedWidget_equation_parameters.currentIndex() + 1) == 1:
            self.get_equation_param_value_form_one()
        elif (self.stackedWidget_equation_parameters.currentIndex() + 1) == 2:
            self.get_equation_param_value_form_two()
        elif (self.stackedWidget_equation_parameters.currentIndex() + 1) == 3:
            self.get_equation_param_value_form_three()

        if self.checkBox_batch_predict.isChecked():
            # Predict spikes for all imported recordings
            main_win = self.main_window
            config.batch_predict = True
            total_tasks = main_win.widget_physiological_data.listWidget_imported_recordings.count()
            if total_tasks == 0:
                self.signal_emitter.finish_signal.emit("Error: No imported recordings found for batch optimization!")
                config.batch_optimization = False
                return
            batch_recordings = [main_win.widget_physiological_data.listWidget_imported_recordings.item(i).text()
                                for i in range(total_tasks)]

            self.progress_dialog = BatchProgressDialog(total_tasks=total_tasks, parent=self.main_window)
            self.progress_dialog.setWindowModality(Qt.ApplicationModal)
            self.signal_emitter.progress_signal.connect(self.progress_dialog.update_progress)

            self.progress_dialog.show()
            conn = sqlite3.connect(config.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM predicted_threshold')
            conn.commit()

            vth_pred_info = []
            fa_info = []
            for idx, rec_name in enumerate(batch_recordings):
                # 1. Update progress bar
                print(f'\n[Batch] 正在预测 {rec_name} 放电 ({idx + 1}/{total_tasks})...')
                progress_pct = int((idx + 1) / total_tasks * 100)
                progress_msg = f"Processing ({idx + 1}/{total_tasks}): {rec_name}"
                self.signal_emitter.progress_signal.emit(progress_pct, progress_msg)
                # 2. Switch to the current recording
                cur_item = main_win.widget_physiological_data.listWidget_imported_recordings.item(idx)
                main_win.widget_physiological_data.listWidget_imported_recordings.setCurrentItem(cur_item)
                main_win.widget_physiological_data.listWidget_imported_recordings.itemClicked.emit(cur_item)
                # 3. Extract single APs
                data_source, voltage_option, data, dt = data_source_check(
                    self.main_window)

                voltage = np.array(get_voltage_from_data(data=data, data_source=data_source,
                                                         voltage_option=voltage_option))
                timestamp = get_timestamp_from_data(data=data)
                dialog = AutoExtractAPWindow(voltage=voltage, timestamp=timestamp)
                dialog.ok_pushButton.click()
                self.main_window.adjust_AP_buttons(timestamp=timestamp, ap_boundaries=config.AP_bounds)
                # 4. Predict threshold trajectory and spikes
                self.main_window.threshold_equation_workflow_1_panel.calculate_data(False)
                # 5. Save AP bounds and predicted thresholds to SQLite
                save_array_to_sqlite(conn=conn, table_name='AP_bounds', sweep_name=rec_name,
                                     array=config.AP_bounds)
                save_tree_to_sqlite(conn=conn, sweep_name=rec_name, table_name='predicted_threshold',
                                    current_sweep_dict=self.main_window.threshold_equation_workflow_1_panel.data)
                vth_pred = self.main_window.threshold_equation_workflow_1_panel.data['All']['features']['Vth_pred']
                vth_pred_info.append((rec_name, vth_pred))
                # 6. Calculate false alarm (FA) rate
                if 'Vth_est' in self.main_window.threshold_equation_workflow_1_panel.data['All']['features']:
                    fa = self.main_window.threshold_equation_workflow_1_panel.calculate_clicked()
                    fa_info.append((rec_name, fa))

            save_vth_data_predefined_model_to_excel(vth_data=vth_pred_info, fa_info=fa_info, excel_name='predicted_threshold')
            cur_item = main_win.widget_physiological_data.listWidget_imported_recordings.item(0)
            main_win.widget_physiological_data.listWidget_imported_recordings.setCurrentItem(cur_item)
            main_win.widget_physiological_data.listWidget_imported_recordings.itemClicked.emit(cur_item)
            self.close()
            self.progress_dialog.close()
            if len(fa_info) > 0:

                bins = np.arange(0, 102, 2)
                FA_list = [fa for name,fa in fa_info]
                fa_array = np.array(FA_list)

                # Convert FA rate to percentage
                if fa_array.size > 0 and fa_array.max() <= 1.0:
                    fa_array = fa_array * 100

                # Plot and save the FA rate histogram
                counts, bin_edges = np.histogram(fa_array, bins=bins)
                fig, ax = plt.subplots(figsize=(3.5, 2.625))
                ax.bar(bin_edges[:-1], counts, width=1.6, align='edge', color='steelblue', edgecolor='black')
                ax.set_xlim(0, 100)
                ax.set_xticks([0, 20, 40, 60, 80, 100])
                ax.set_xlabel("False Alarm Rate (%)", fontsize=11)  # 修改标签使其更准确
                ax.set_ylabel("Number of prediction tasks", fontsize=11)
                ax.grid(axis='y', linestyle='--', alpha=0.5)
                plt.tight_layout()
                plt.savefig(os.path.join('Results', config.batch_dir_name, "false_alarms.png"), dpi=300)

                QMessageBox.information(
                    self,
                    "Batch Completed",
                    f"Batch run successfully.\n\nResults saved to:\n{config.predicted_threshold_excel_path}\nGenerated plot (false alarms) has been saved to the same directory"
                )
            else:
                QMessageBox.information(
                    self,
                    "Batch Completed",
                    f"Batch run successfully.\n\nResults saved to:\n{config.predicted_threshold_excel_path}"
                )
        else:
            if not batch_optimize:
                self.main_window.threshold_equation_workflow_1_panel.calculate_data(visual=True)
                self.close()
            else:
                self.main_window.threshold_equation_workflow_1_panel.calculate_data(visual=False)

    def get_equation_param_value_form_three(self):
        self.params_res = {
            "tau_theta": self.doubleSpinBox_tao_theta_dynamics_fixed.value(),
            "beta": self.doubleSpinBox_beta_dynamics_fixed.value(),
            'ka': self.doubleSpinBox_ka_dynamics_fixed.value(),
            'ki': self.doubleSpinBox_ki_dynamics_fixed.value(),
            'Vi': self.doubleSpinBox_Vi_dynamics_fixed.value(),
            'VT': self.doubleSpinBox_VT_dynamics_fixed.value()
        }

    def get_equation_param_value_form_one(self):
        self.params_res = {
            "tau_theta": self.doubleSpinBox_tao_theta_origin_fixed.value(),
            'ka': self.doubleSpinBox_ka_origin_fixed.value(),
            'ki': self.doubleSpinBox_ki_origin_fixed.value(),
            'Vi': self.doubleSpinBox_Vi_origin_fixed.value(),
            'VT': self.doubleSpinBox_VT_origin_fixed.value()
        }

    def get_equation_param_value_form_two(self):
        self.params_res = {
            "tau_theta": self.doubleSpinBox_tao_theta_rectifier_fixed.value(),
            "alpha": self.doubleSpinBox_alpha_rectifier_fixed.value(),
            'Vi': self.doubleSpinBox_Vi_rectifier_fixed.value(),
            'VT': self.doubleSpinBox_VT_rectifier_fixed.value()
        }

    def adjust_height(self):
        self.webEngineView.page().runJavaScript("""
                Math.max(
                    document.body.scrollHeight, document.body.offsetHeight, 
                    document.documentElement.clientHeight, document.documentElement.scrollHeight, 
                    document.documentElement.offsetHeight
                );
            """, 0, self.set_height)

    def set_height(self, height):
        if height and isinstance(height, (int, float)):
            self.webEngineView.setMinimumHeight(int(height))


class SignalEmitter(QObject):
    update_signal = Signal(str)
    finish_signal = Signal(str)
    progress_signal = Signal(int, str)
    batch_plots_signal = Signal(list, list, list, list)


class StreamRedirector(QObject):
    text_written = Signal(str)

    def write(self, text):
        self.text_written.emit(str(text))
        sys.__stdout__.write(str(text))

    def flush(self):
        sys.__stdout__.flush()

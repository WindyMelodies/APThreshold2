"""Utility functions for data processing, file saving, and SQLite database operations."""
import ast
import pandas as pd
from openpyxl.utils import get_column_letter

from utils import config
import sqlite3
import pathlib
import re
import copy
import importlib
import json
import logging
import os
import pickle
import re
import h5py
import scipy
import unicodeit
from PySide6.QtWidgets import QFileDialog, QMessageBox, QAbstractItemView, QHeaderView, QTableWidgetItem
import numpy as np
from scipy.signal import find_peaks
from utils.threshold_equation import FormOne, FormTwo, FormThree


def add_item_to_combox(name_list, combobox):
    for i in name_list:
        combobox.addItem(i)


def get_voltage_names(compartment_num):
    if compartment_num == 1:
        return ['Vm']
    elif compartment_num == 2:
        return ['Vs', 'Vd']
    else:
        name_list = []
        for i in range(compartment_num):
            name = 'V' + '{}'.format(i + 1)
            name_list.append(name)
        return name_list


def get_current_names(compartment_num):
    if compartment_num == 1:
        return ['Istim']
    elif compartment_num == 2:
        return ['Is', 'Id']
    else:
        name_list = []
        for i in range(compartment_num):
            name = 'I' + '{}'.format(i + 1)
            name_list.append(name)
        return name_list


def get_model_names():
    path = os.path.join(os.getcwd(), 'models')
    name_list = []
    for filename in os.listdir(path):
        if filename.endswith('model.py') or 'model' in filename:
            name_list.append(filename.strip('.py'))
    return name_list


def get_model_attributes(model_name):
    model = importlib.import_module("models."+model_name)
    number_of_compartment = model.Model.number_of_compartment
    dynamic_variables = model.Model.dynamic_variables
    initial_value = model.Model.initial_value
    return {'number_of_compartment': number_of_compartment, 'dynamic_variables': dynamic_variables,
            'initial_value': initial_value}


def split_str_to_num(str):
    str = re.split(',|，|。', str)
    str_filter = []
    for i in str:
        if i == '':
            pass
        else:
            str_filter.append(float(i))
    return str_filter


def get_decimal_digits(num):
    str_num = format(num, 'f')
    if '.' in str_num:
        a, b = str_num.split('.')
        return len(b)
    else:
        return 0


def round_timestamp(timestamp, dt):
    decimal_digit = get_decimal_digits(dt)
    return np.around(timestamp, decimal_digit)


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


def get_AP_or_K_names(data):
    name_list = []
    for i in data:
        if i == 'All':
            pass
        else:
            name_list.append(i)
    return name_list


def get_voltage_from_AP_data(AP_data, AP_name, data_source, voltage_option=None):
    if data_source == 'simulation':
        voltage = AP_data[AP_name]['voltage']['{}'.format(voltage_option)]
    else:
        voltage = AP_data[AP_name]['voltage']['voltage']
    return voltage


def get_voltage_from_data(data, data_source, voltage_option=None):
    if data_source == 'simulation':
        voltage = data['voltage'][voltage_option]
    else :
        voltage = data['voltage']['voltage']
    return voltage

def get_timestamp_from_data(data):
    timestamp = data['timestamp']['timestamp']
    return timestamp


def get_max_num(array):
    max = -np.inf
    for i in range(len(array)):
        if array[i] == None or array[i] == np.nan:
            pass
        else:
            if max < array[i]:
                max = array[i]
    return max


def save_to_mat(file_path, data):
    def dict_to_struct(data, data_new):
        for key, value in data.items():
            if key == 'label':
                pass
            else:
                if '²' in key or '³' in key:
                    key_replaced = key.replace('²', '^2').replace('³', '^3')
                    data_new[key_replaced] = value
                else:
                    if isinstance(value, dict):
                        if '=' in key or '.' in key:
                            data_new[key.replace('=', '_').replace('.', '_')] = dict_to_struct(value, data_new={})
                        else:
                            data_new[key] = dict_to_struct(value, data_new={})
                    elif isinstance(value, np.ndarray):
                        data_new[key] = value
        return data_new

    data_new = {}
    _ = dict_to_struct(data, data_new)
    scipy.io.savemat(file_path, data_new)


def save_to_pickle(file_path, data):
    with open(file_path, 'wb') as f:
        pickle.dump(data, f)


def save_to_json(file_path, data):
    def delete_label(data, data_new):
        for key, value in data.items():
            if key == 'label':
                pass
            else:
                if isinstance(value, dict):
                    data_new[key] = delete_label(value, data_new={})
                elif isinstance(value, np.ndarray):
                    data_new[key] = [None if np.isnan(x) else x for x in value]
        return data_new

    data_new = {}
    with open(file_path, 'w') as json_file:
        json.dump(delete_label(data, data_new), json_file, indent=4)


def save_to_hdf5(file_path, data):
    with h5py.File(file_path, 'w') as f:
        def recursively_save_dict_contents_to_group(h5file, path, dic):
            for key, item in dic.items():
                if key == 'label':
                    pass
                else:
                    if isinstance(item, dict):
                        group = h5file.create_group(f"{path}/{key}")
                        recursively_save_dict_contents_to_group(h5file, f"{path}/{key}", item)
                    else:
                        if '/' in key:
                            key_new = key.replace('/', '_')
                            h5file.create_dataset(f"{path}/{key_new}", data=np.array(item))
                        else:
                            h5file.create_dataset(f"{path}/{key}", data=np.array(item))

        recursively_save_dict_contents_to_group(f, '/', data)


def open_save_data_window(data):
    """
    Save data to different file formats
    """
    file_filters = "MAT Files (*.mat);;HDF5 Files (*.hdf5);;JSON Files (*.json);;Pickle Files (*.pkl)"
    default_file_name = 'data.mat'
    options = QFileDialog.Options()
    default_dir = os.path.join(os.path.abspath('.'), 'results', default_file_name)
    file_path, _ = QFileDialog.getSaveFileName(None, "Save File", default_dir, file_filters, options=options)

    if file_path:
        logging.info(f"File path selected by user: {file_path}")
        if file_path.endswith('hdf5'):
            save_to_hdf5(file_path, data)
        elif file_path.endswith('pkl'):
            save_to_pickle(file_path, data)
        elif file_path.endswith('mat'):
            save_to_mat(file_path, data)
        elif file_path.endswith('json'):
            save_to_json(file_path, data)
    else:
        logging.info("No file is selected.")



def identify_single_aps_hard_cut(index_peaks, voltage, timestamp,
                                 depolar_len_ms, repolar_len_ms):
    """Find the start and stop indices of each AP around its peak.

    Parameters
    ----------
    depolar_len_ms : float
        Time length before the peak (ms).
    repolar_len_ms : float
        Time length after the peak (ms).
    """
    print(type(voltage))
    ap_boundaries = []
    dt = timestamp[1] - timestamp[0]
    total_len = len(voltage)

    # Convert time lengths (ms) to numbers of data points
    pts_left_need = int(depolar_len_ms / dt)
    pts_right_need = int(repolar_len_ms / dt)

    for i, peak in enumerate(index_peaks):
        # 1. Find the start index before the peak
        start_idx = max(0, peak - pts_left_need)

        # Avoid overlapping the previous AP by cutting at the minimum voltage between peaks
        if i > 0:
            prev_peak = index_peaks[i - 1]
            valley_idx = prev_peak + np.argmin(voltage[prev_peak:peak])
            start_idx = max(start_idx, valley_idx)

        # 2. Find the stop index after the peak
        stop_idx = min(total_len - 1, peak + pts_right_need)

        # Avoid overlapping the next AP by cutting at the minimum voltage between peaks
        if i < len(index_peaks) - 1:
            next_peak = index_peaks[i + 1]
            print(peak)
            print(next_peak)
            print('='*10)
            valley_idx = peak + np.argmin(voltage[peak:next_peak])
            stop_idx = min(stop_idx, valley_idx)

        # 3. Save valid AP interval
        if stop_idx > peak > start_idx:
            ap_boundaries.append((start_idx, stop_idx))

    return ap_boundaries

def identify_single_aps(index_peaks, voltage, dVdt1, timestamp):
    ap_start_stop_index = []
    if len(index_peaks) == 0:
        msg_box = QMessageBox(QMessageBox.Information, 'Message', 'No spike data!')
        msg_box.exec()
        return ap_start_stop_index

    spike_timing = timestamp[index_peaks]
    for i in range(len(index_peaks)):
        spike_num = i
        # identify AP onset
        if spike_num == 0:
            dV_before_peak = dVdt1[timestamp <= spike_timing[spike_num]]
            left_ind_front = 0
        else:
            dV_before_peak = dVdt1[
                (timestamp <= spike_timing[spike_num]) & (timestamp >= spike_timing[spike_num - 1])]
            left_ind_front = np.argmax(timestamp >= spike_timing[spike_num - 1])
        min_dv = np.min(dV_before_peak[2:])
        max_dv_ind = np.argmax(dV_before_peak[1:]) + 1
        dV_before_peak = dV_before_peak[1:max_dv_ind]
        # Find the last index where dV/dt is less than or equal to half of its minimum
        list_temp = np.where(dV_before_peak <= min_dv * 0.5)[0]
        if len(list_temp):
            left_ind_1 = list_temp[-1]
        else:
            left_ind_1 = 0
        left_ind_2 = np.where(dV_before_peak[left_ind_1:] > 0)[0][0]
        start_index = left_ind_front + left_ind_1 + left_ind_2
        # identify AP offset
        if spike_num == len(index_peaks) - 1:
            index_after_peak = timestamp >= timestamp[index_peaks[spike_num]]
        else:
            index_after_peak = (timestamp >= timestamp[index_peaks[spike_num]]) & (
                    timestamp <= timestamp[index_peaks[spike_num + 1]])
        dv_after_peak = dVdt1[index_after_peak]
        v_after_peak = voltage[index_after_peak]
        timestamp_after_peak = timestamp[index_after_peak]
        index = np.array([])
        i_loop = 0
        max_loop = 10
        reverse_v_after_peak = -v_after_peak
        peak_prominence = 1
        while index.size == 0:
            index = find_peaks(x=reverse_v_after_peak, prominence=peak_prominence)[0]
            i_loop += 1
            peak_prominence = peak_prominence / 10
            if i_loop >= max_loop:
                break
        if i_loop >= max_loop:
            max_dv = max(dv_after_peak)
            min_dv_index = np.argmin(dv_after_peak)
            dv_after_peak = dv_after_peak[min_dv_index:]
            right_index_1 = np.where(dv_after_peak >= max_dv * 0.3)[0]
            if right_index_1.size == 0:
                right_index_1 = len(dv_after_peak) - 1
            else:
                right_index_1 = right_index_1[0]
            right_index_2 = 0
            right_index = min_dv_index + right_index_2
        else:
            right_index = index[0]
        stop_index = np.where(timestamp >= timestamp[index_peaks[spike_num]])[0][0] + right_index
        ap_start_stop_index.append((start_index, stop_index))
    return ap_start_stop_index


def get_threshold_equation(combobox_index):
    if combobox_index == 1:
        return FormOne
    elif combobox_index == 2:
        return FormTwo
    elif combobox_index==3:
        return FormThree

def get_kwargs_for_optimization():
    pass

def explained_variance(Vth_est, Vth_pred):
    average_threshold_estimated = np.average(Vth_est)
    part1 = 0.
    part2 = 0.
    for i in range(len(Vth_pred)):
        part1 += (Vth_pred[i]-Vth_est[i])**2
        part2 += (Vth_est[i]-average_threshold_estimated)**2
    ev = 1. - (part1 / part2)
    return ev

def str_in_dir(a_str, a_dict):
    temp = []
    for i in a_dict.keys():
        if a_str in i:
            temp.append(i)
    if len(temp)>0:
        return True
    else:
        return False

def float_equality_judgement(num, array):
    if num is None:
        return np.nan
    array = np.asarray(array)
    mask = ~np.isnan(array)  # Keep non-NaN elements
    if not np.any(mask):
        raise ValueError("All elements are NaN.")
    valid_array = array[mask]
    min_index_in_valid = np.argmin(np.abs(valid_array - num))

    # Map back to the index in the original array
    original_indices = np.where(mask)[0]
    return original_indices[min_index_in_valid]

def add_features_to_TableWidget_threshold_equation(tableWidget_features, data):
    """
    Add calculated spike features to table widget.
    """
    tableWidget_features.clear()

    font = tableWidget_features.horizontalHeader().font()
    font.setBold(True)
    tableWidget_features.setEditTriggers(QAbstractItemView.NoEditTriggers)

    # Set the vertical title of the table
    tableWidget_features.setRowCount(len(data) - 1)
    row = 0
    for i in data:
        if i == 'All':
            pass
        else:
            item = QTableWidgetItem()
            item.setText(i)
            tableWidget_features.setVerticalHeaderItem(row, item)
            row += 1
    # Set the horizontal title of the table
    # Vth: spike threshold, t_Vth: time of spike threshold, ISI: inter-spike interval, dV/dt:rate of depolarization
    # <V>: average voltage preceding to spike
    col_names = ['Vth', 't_Vth', 'ISI', 'dV/dt', '<V>']
    col_count = 5
    tableWidget_features.setColumnCount(col_count)
    col = 0
    for i in col_names:
        item = QTableWidgetItem()
        item.setText(i)
        tableWidget_features.setHorizontalHeaderItem(col, item)
        tableWidget_features.setColumnWidth(col, 50)
        col += 1
    row = 0
    for i in data:
        if i == 'All':
            pass
        else:
            item_Vth = QTableWidgetItem()
            if data[i]['features']['Vth_pred'][0]:
                item_Vth.setText(str(round(data[i]['features']['Vth_pred'][0], 3)))
            tableWidget_features.setItem(row, 0, item_Vth)
            item_t_Vth = QTableWidgetItem()
            if data[i]['timestamp']['timestamp_Vth_pred'][0]:
                item_t_Vth.setText(str(round(data[i]['timestamp']['timestamp_Vth_pred'][0], 3)))
            tableWidget_features.setItem(row, 1, item_t_Vth)
            if 'ISI' in data[i]['features']:
                item_ISI = QTableWidgetItem()
                item_ISI.setText(str(round(data[i]['features']['ISI'][0], 3)))
                tableWidget_features.setItem(row, 2, item_ISI)
            if 'dV/dt_pred' in data[i]['features']:
                item_dVdt = QTableWidgetItem()
                item_dVdt.setText(str(round(data[i]['features']['dV/dt_pred'][0], 3)))
                tableWidget_features.setItem(row, 3, item_dVdt)
            if '<V>_pred' in data[i]['features']:
                item_average_V = QTableWidgetItem()
                item_average_V.setText(str(round(data[i]['features']['<V>_pred'][0], 3)))
                tableWidget_features.setItem(row, 4, item_average_V)
            row += 1
    tableWidget_features.horizontalHeader().setStretchLastSection(True)  # Stretch the last column to fill the space
    tableWidget_features.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)


def remove_nan_pairs(X, Y):
    X = np.asarray(X)
    Y = np.asarray(Y)

    # Keep indices where both X and Y are not NaN
    mask = ~np.isnan(X) & ~np.isnan(Y)
    X_clean = X[mask]
    Y_clean = Y[mask]

    return X_clean, Y_clean

def create_next_batch_folder(base_dir="results"):
    """Create the next Batch folder under base_dir (e.g., results/Batch1, results/Batch2) and set db_path."""
    base_path = pathlib.Path(base_dir).resolve()
    base_path.mkdir(exist_ok=True)

    # Match existing folders named Batch1, Batch2, etc.
    pattern = re.compile(r'^Batch(\d+)$')
    max_num = 0

    for item in base_path.iterdir():
        if item.is_dir():
            match = pattern.match(item.name)
            if match:
                num = int(match.group(1))
                if num > max_num:
                    max_num = num

    next_num = max_num + 1
    if not config.batch_dir_name:
        config.batch_dir_name = f"Batch{next_num}"
        new_folder = base_path / f"Batch{next_num}"
        new_folder.mkdir(exist_ok=True)
        config.db_path = os.path.join('results', f'Batch{next_num}', config.db_filename)

def db_table_raw(table_name):
    conn = sqlite3.connect(config.db_path)
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def save_vth_data_to_excel(vth_data, excel_name):
    if not vth_data:
        return

    recording_names = [name for name, vth in vth_data]
    means = [np.mean(vth) if len(vth)>0 else np.nan for _, vth in vth_data]
    stds = [np.std(vth) if len(vth)>0 else np.nan for _, vth in vth_data]
    mins = [np.min(vth) if len(vth)>0 else np.nan for _, vth in vth_data]
    maxs = [np.max(vth) if len(vth)>0 else np.nan for _, vth in vth_data]
    vths = [vth if len(vth)>0 else np.nan for _, vth in vth_data]

    stats = {
        'Recording': recording_names,
        'Min': mins,
        'Max': maxs,
        'Mean': means,
        'Std': stds,
        'Threshold voltages':vths,
    }

    df_records = pd.DataFrame(stats, columns=['Recording', 'Min', 'Max', 'Mean', 'Std', 'Threshold voltages'])

    # Save results to Excel
    config.estimated_threshold_excel_path = os.path.join('Results',config.batch_dir_name, f'{excel_name}.xlsx')
    with pd.ExcelWriter(config.estimated_threshold_excel_path, engine='openpyxl') as writer:
        df_records.to_excel(writer, sheet_name=f'{excel_name}', index=False)
        worksheet = writer.sheets[f'{excel_name}']
        worksheet.column_dimensions[get_column_letter(1)].width = 70
    logging.info(f"Estimated threshold statistics saved to {config.estimated_threshold_excel_path}")

def save_vth_data_predefined_model_to_excel(vth_data, fa_info,excel_name):
    if not vth_data:
        return
    recording_names = [name for name, vth in vth_data]
    means = [np.mean(vth) if len(vth) > 0 else np.nan for _, vth in vth_data]
    stds = [np.std(vth) if len(vth) > 0 else np.nan for _, vth in vth_data]
    mins = [np.min(vth) if len(vth) > 0 else np.nan for _, vth in vth_data]
    maxs = [np.max(vth) if len(vth) > 0 else np.nan for _, vth in vth_data]
    if len(fa_info)>0:
        fa_dict = dict(fa_info)
        fa_info_temp = [fa_dict.get(name, np.nan) for name in recording_names]
        stats = {
            'Recording': recording_names,
            'Min of threshold': mins,
            'Max of threshold': maxs,
            'Mean of threshold': means,
            'Std of threshold': stds,
            'False alarm rate': fa_info_temp
        }

        df_records = pd.DataFrame(stats, columns=['Recording', 'Min of threshold', 'Max of threshold', 'Mean of threshold', 'Std of threshold', 'False alarm rate'])
    else:

        stats = {
            'Recording': recording_names,
            'Min': mins,
            'Max': maxs,
            'Mean': means,
            'Std': stds
        }

        df_records = pd.DataFrame(stats, columns=['Recording', 'Min', 'Max', 'Mean', 'Std'])

    # Save results to Excel
    config.predicted_threshold_excel_path = os.path.join('Results',config.batch_dir_name, f'{excel_name}.xlsx')
    with pd.ExcelWriter(config.predicted_threshold_excel_path, engine='openpyxl') as writer:
        df_records.to_excel(writer, sheet_name=f'{excel_name}', index=False)
        worksheet = writer.sheets[f'{excel_name}']
        worksheet.column_dimensions[get_column_letter(1)].width = 70

def save_fa_to_excel(fa_data, excel_name):
    if not fa_data:
        return

    recording_names = [name for name, fa in fa_data]
    fa_list = [fa for name, fa in fa_data]
    stats = {
        'Recording': recording_names,
        'False alarms': fa_list
    }

    df_records = pd.DataFrame(stats, columns=['Recording', 'False alarms'])

    # Save results to Excel
    config.false_alarms_excel_path = os.path.join('Results',config.batch_dir_name, f'{excel_name}.xlsx')
    with pd.ExcelWriter(config.false_alarms_excel_path, engine='openpyxl') as writer:
        df_records.to_excel(writer, sheet_name=f'{excel_name}', index=False)
        worksheet = writer.sheets[f'{excel_name}']
        worksheet.column_dimensions[get_column_letter(1)].width = 70

    logging.info(f"False alarms saved to {config.false_alarms_excel_path}")

def init_cache_database(db_path):
    """Initialize the SQLite database and create the five data tables."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # Remove old tables if they exist
    cursor.execute('DROP TABLE IF EXISTS spike_train')
    cursor.execute('DROP TABLE IF EXISTS predicted_threshold')
    cursor.execute('DROP TABLE IF EXISTS estimated_threshold')
    cursor.execute('DROP TABLE IF EXISTS AP_bounds')
    cursor.execute('DROP TABLE IF EXISTS fitting_results')

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS spike_train
                   (
                       path
                       TEXT
                       PRIMARY
                       KEY,
                       data_blob
                       BLOB,
                       dtype
                       TEXT
                   )
                   ''')
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS AP_bounds
                   (
                       path
                       TEXT
                       PRIMARY
                       KEY,
                       data_blob
                       BLOB,
                       dtype
                       TEXT,
                       shape
                       TEXT
                   )
                   ''')

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS estimated_threshold
                   (
                       path
                       TEXT
                       PRIMARY
                       KEY,
                       data_blob
                       BLOB,
                       dtype
                       TEXT
                   )
                   ''')
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS predicted_threshold
                   (
                       path
                       TEXT
                       PRIMARY
                       KEY,
                       data_blob
                       BLOB,
                       dtype
                       TEXT
                   )
                   ''')
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS fitting_results
                   (
                       path
                       TEXT
                       PRIMARY
                       KEY,
                       threshold_equation_parameters
                       TEXT,
                       gamma_factor
                       REAL
                   )
                   ''')
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_ap_path ON spike_train (path);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_bounds_path ON AP_bounds (path);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_est_thresh_path ON estimated_threshold (path);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_pred_thresh_path ON predicted_threshold (path);")

    conn.commit()
    conn.close()


def save_tree_to_sqlite(conn, table_name, sweep_name, current_sweep_dict):
    """Save a nested dictionary of arrays into a SQLite table as path-value pairs."""

    cursor = conn.cursor()

    def walk_and_save(current_node, current_path):
        if isinstance(current_node, dict):
            for key, child in current_node.items():
                safe_key = key
                if '/' in key:
                    safe_key = key.replace('/', '_')
                walk_and_save(child, f"{current_path}/{safe_key}")
        else:
            final_path = current_path
            if isinstance(current_node, (np.ndarray, list)):
                arr_np = np.array(current_node)
                cursor.execute(f'''
                    INSERT OR REPLACE INTO {table_name} (path, data_blob, dtype)
                    VALUES (?, ?, ?)
                ''', (final_path, arr_np.tobytes(), str(arr_np.dtype)))
            else:
                pass

    walk_and_save(current_sweep_dict, sweep_name)
    conn.commit()


def save_array_to_sqlite(conn, table_name, sweep_name, array):
    """Save a NumPy array and its shape into a SQLite table."""
    cursor = conn.cursor()
    arr_np = np.array(array)
    cursor.execute(f'''
        INSERT OR REPLACE INTO {table_name} (path, data_blob, dtype, shape)
        VALUES (?, ?, ?, ?)
    ''', (sweep_name, arr_np.tobytes(), str(arr_np.dtype), str(arr_np.shape)))
    conn.commit()


def sweep_tree_exists(conn, table_name, sweep_name):
    """Check if any record starting with 'sweep_name/' exists in the table."""
    cursor = conn.cursor()

    cursor.execute(
        f"SELECT EXISTS(SELECT 1 FROM {table_name} WHERE path LIKE ?)",
        (f"{sweep_name}/%",)
    )
    exists = cursor.fetchone()[0] == 1
    return exists



def sweep_exists(conn, table_name, sweep_name):
    """Check if a record with path equal to sweep_name exists in the table."""

    cursor = conn.cursor()

    cursor.execute(f"SELECT EXISTS(SELECT 1 FROM {table_name} WHERE path = ?)", (sweep_name,))
    exists = cursor.fetchone()[0] == 1
    return exists



def load_sweep_array(conn, table_name, sweep_name):
    """Load a NumPy array stored under sweep_name from the table."""
    cursor = conn.cursor()

    cursor.execute(f"SELECT data_blob, dtype, shape FROM {table_name} WHERE path = ?", (sweep_name,))
    row = cursor.fetchone()
    if row is None:
        return None
    blob, dtype_str, shape_str = row
    arr = np.frombuffer(blob, dtype=dtype_str)
    if shape_str:
        shape = ast.literal_eval(shape_str)
        arr = arr.reshape(shape)
    return arr



def load_single_sweep_tree(conn, table_name, sweep_name):
    """Load all arrays for one recording from SQLite and rebuild the nested dictionary."""
    cursor = conn.cursor()

    reconstructed_tree = {}

    def set_nested_value(d, path_str, val):
        parts = path_str.split('/')
        for part in parts[:-1]:
            d = d.setdefault(part, {})

        final_key = parts[-1]
        if final_key == 'dV_dt':
            final_key = 'dV/dt'
        elif final_key == unicodeit.replace('d^2V_dt^2'):
            final_key = unicodeit.replace('d^2V/dt^2')
        elif final_key == unicodeit.replace('d^3V_dt^3'):
            final_key = unicodeit.replace('d^3V/dt^3')
        elif final_key == 'dV_dt_pred':
            final_key = 'dV/dt_pred'
        elif final_key == 'dV_dt_est':
            final_key = 'dV/dt_est'

        d[final_key] = val

    cursor.execute(f"SELECT path, data_blob, dtype FROM {table_name} WHERE path LIKE ?", (f"{sweep_name}/%",))
    for path, blob, dtype in cursor.fetchall():
        local_path = path.replace(f"{sweep_name}/", "", 1)
        actual_array = np.frombuffer(blob, dtype=dtype)
        set_nested_value(reconstructed_tree, local_path, actual_array)

    return reconstructed_tree
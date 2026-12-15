import copy
import numpy as np
from utils.tools import get_voltage_from_AP_data, float_equality_judgement


def update_estimated_data(estimated_data):
    """Copy measured threshold data and add '_est' suffix to distinguish it from predicted data."""
    predicted_data = copy.deepcopy(estimated_data)
    # 'All' 'features'
    temp = list(predicted_data['All']['features'].keys())
    for i in temp:
        if 'ISI' in i or 'label' in i:
            pass
        else:
            predicted_data['All']['features'][i + '_est'] = predicted_data['All']['features'].pop(i)
    # 'All' 'timestamp'
    temp = list(predicted_data['All']['timestamp'].keys())
    for i in temp:
        if 'Vth' in i:
            predicted_data['All']['timestamp'][i + '_est'] = predicted_data['All']['timestamp'].pop(i)

    # 'AP'
    temp = list(predicted_data.keys())
    for i in temp:
        if i == 'All':
            pass
        elif 'AP' in i:
            update_AP_data(predicted_data[i])
    return predicted_data


def update_AP_data(estimated_AP_data):
    temp = list(estimated_AP_data['features'].keys())
    for i in temp:
        if 'ISI' in i:
            pass
        else:
            estimated_AP_data['features'][i + '_est'] = estimated_AP_data['features'].pop(i)
    temp = list(estimated_AP_data['timestamp'].keys())
    for i in temp:
        if 'Vth' in i:
            estimated_AP_data['timestamp'][i + '_est'] = estimated_AP_data['timestamp'].pop(i)


def add_theta_to_data(theta, theta_inf, data, v_theta_inf):
    """Add theta and theta_inf to data."""
    # For single recording
    data['All']['theta'] = {'theta': theta, 'theta_inf': theta_inf, 'v_theta_inf': v_theta_inf}
    # For single APs of this recording
    timestamp = data['All']['timestamp']['timestamp']
    for i in data:
        if "AP" in i:
            start = np.min(data[i]['timestamp']['timestamp'])
            stop = np.max(data[i]['timestamp']['timestamp'])
            start_index = float_equality_judgement(start, timestamp)
            stop_index = float_equality_judgement(stop, timestamp)
            data[i]['theta'] = {'theta': theta[start_index:stop_index + 1],
                                'theta_inf': theta_inf[start_index:stop_index + 1],
                                'v_theta_inf': v_theta_inf[start_index:stop_index + 1]}


def calculate_superposition_APs(data, voltage_option, data_source, dt):
    """Align extracted single APs at their peaks for superposition plotting."""
    list_index_voltage_max = {}

    for i in data:
        if 'AP' in i:
            voltage = get_voltage_from_AP_data(AP_data=data, AP_name=i, data_source=data_source,
                                               voltage_option=voltage_option)
            index = list(voltage).index(max(voltage))
            list_index_voltage_max[i] = index
    store_ap_pre_length = {}
    store_ap_post_length = {}
    max_ap_pre_length = None
    max_ap_post_length = None
    for i in data:
        if 'AP' in i:
            voltage = get_voltage_from_AP_data(AP_data=data, AP_name=i, data_source=data_source,
                                               voltage_option=voltage_option)
            ap_pre_length = list_index_voltage_max[i] + 1
            ap_post_length = len(voltage) - ap_pre_length
            if max_ap_post_length is None:
                max_ap_pre_length = ap_pre_length
            else:
                if max_ap_pre_length < ap_pre_length:
                    max_ap_pre_length = ap_pre_length
            if max_ap_post_length is None:
                max_ap_post_length = ap_post_length
            else:
                if max_ap_post_length < ap_post_length:
                    max_ap_post_length = ap_post_length
            store_ap_pre_length[i] = ap_pre_length
            store_ap_post_length[i] = ap_post_length
    timestamp_superposition_list = []
    V_superposition_list = []
    for j in data:
        if 'AP' in j:
            voltage = get_voltage_from_AP_data(AP_data=data, AP_name=j, data_source=data_source,
                                               voltage_option=voltage_option)
            ap_voltage_complete = copy.deepcopy(voltage)
            pre = np.full((int(max_ap_pre_length - store_ap_pre_length[j]),), np.nan)
            post = np.full((int(max_ap_post_length - store_ap_post_length[j], )), np.nan)
            voltage_superposition = np.concatenate((pre, ap_voltage_complete, post))
            timestamp_superposition = np.linspace(0,
                                                  (len(voltage_superposition) - 1) * dt,
                                                  len(voltage_superposition))
            data[j]['voltage']['V_superposition'] = voltage_superposition
            data[j]['timestamp']['timestamp_superposition'] = timestamp_superposition
            timestamp_superposition_list.append(timestamp_superposition)
            V_superposition_list.append(voltage_superposition)
    data['All']['timestamp']['timestamp_superposition'] = timestamp_superposition_list
    data['All']['voltage']['V_superposition'] = V_superposition_list


def predict_spike_threshold(theta, timestamp, voltage):
    """Find predicted spike threshold and time where voltage crosses theta upward before the peak."""
    voltage = np.asarray(voltage)
    theta = np.asarray(theta)
    crossings = np.where((voltage[:-1] <= theta[:-1]) & (voltage[1:] >= theta[1:]))[0] + 1
    peak_index = np.argmax(voltage)

    if len(crossings) > 0:
        pre_peak_crossings = crossings[crossings < peak_index]
        if len(pre_peak_crossings) == 0:
            return np.nan, np.nan
        threshold_index = np.max(pre_peak_crossings)
        spike_threshold = voltage[threshold_index]
        time_spike_threshold = timestamp[threshold_index]
        return spike_threshold, time_spike_threshold

    return None, None

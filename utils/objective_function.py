"""Functions for calculating the gamma factor and counting coincident spikes."""

import numpy as np
from matplotlib import pyplot as plt
from utils.threshold_equation import solve_threshold_model_euler, FormOne


def gama_factor(time_window_sigma, r_rec, N_coinc, N_rec, N_pred):
    """Calculate the gamma factor (time_window_sigma in ms, r_rec in 1/ms)."""
    return (1. / (1. - 2. * time_window_sigma * r_rec)) * (
            (N_coinc - 2. * N_rec * time_window_sigma * r_rec) / (N_rec/2. + N_pred/2.))


def gama_factor_reverse(time_window_sigma, r_rec, N_coinc, N_rec, N_pred):
    """Return the negative gamma factor for minimization."""
    value = gama_factor(time_window_sigma, r_rec, N_coinc, N_rec, N_pred)
    return -value


def calculate_gama_factor_reverse(x_virtual, kwargs):
    """Objective function for parameter optimization.

    Maps normalized parameters from [0, 1] back to their real ranges, solves the
    threshold model, predicts spikes, and returns the negative gamma factor.
    """
    timestamp = kwargs['timestamp']
    voltage = kwargs['voltage']
    time_window_sigma=kwargs['time_window_sigma']
    ThresholdEquation=kwargs['ThresholdEquation']
    time_threshold_estimation = kwargs['time_threshold_estimation']
    AP_bounds = kwargs['AP_bounds']

    ISIs = kwargs['ISIs']
    lower_bounds_real = kwargs['lower_bounds']
    upper_bounds_real = kwargs['upper_bounds']
    x_real = lower_bounds_real + x_virtual * (upper_bounds_real - lower_bounds_real)
    params_name = ThresholdEquation.params_name
    for i in range(len(params_name)):
        kwargs[params_name[i]] = x_real[i]
    dt = timestamp[1] - timestamp[0]
    # solve threshold equation
    theta = solve_threshold_model_euler(dt=dt, ThresholEquation=ThresholdEquation, **kwargs)
    # calculate firing rate
    r_rec = calculate_firing_rate(ISIs=ISIs)
    time_threshold_predict, threshold_predict = predict_spike_count(voltage=voltage, timestamp=timestamp, theta=theta)

    time_threshold_predict_AP, threshold_predict_AP = predict_spike_in_AP(time_threshold_predict=time_threshold_predict, threshold_predict=threshold_predict,
                        ap_boundaries=AP_bounds, timestamp=timestamp, time_threshold_estimation=time_threshold_estimation)

    coincident_predict_index, coincident_spike_num = coincident_spike_count(
        time_threshold_predict_AP=time_threshold_predict_AP, time_threshold_estimation=time_threshold_estimation,
        time_window=time_window_sigma)
    N_rec = len(time_threshold_estimation)
    N_coinc = coincident_spike_num
    N_pred = len(time_threshold_predict)
    return gama_factor_reverse(time_window_sigma=time_window_sigma, r_rec=r_rec, N_rec=N_rec, N_pred=N_pred,
                               N_coinc=N_coinc)


def calculate_firing_rate(ISIs):
    mean_ISI = np.mean(ISIs)
    return 1. / mean_ISI

def coincident_spike_count(time_threshold_predict_AP, time_threshold_estimation,
                           time_window):
    """Count coincident spikes between predicted and measured spike times.

    Parameters
    ----------
    time_threshold_predict_AP : list
        Predicted spike time (ms) for each AP, or None if not predicted.
    time_threshold_estimation : list or array
        Measured spike time (ms) for each AP.
    time_window : float
        Coincidence time window (ms).

    Returns
    -------
    coinc_mask : list of bool
        True if the predicted spike coincides with the measured spike within time_window.
    N_coinc : int
        Total number of coincident spikes.
    """

    assert len(time_threshold_predict_AP) == len(time_threshold_estimation)

    coinc_mask = []
    N_coinc = 0
    for pred_time, est_time in zip(time_threshold_predict_AP, time_threshold_estimation):
        if pred_time is not None and abs(pred_time - est_time) <= time_window:
            coinc_mask.append(True)
            N_coinc += 1
        else:
            coinc_mask.append(False)

    return coinc_mask, N_coinc


def predict_spike_in_AP(time_threshold_predict, threshold_predict,
                        ap_boundaries, timestamp, time_threshold_estimation):
    """Match global predicted spikes to each AP interval.

    If multiple predicted spikes fall inside an AP interval, choose the one
    closest to the measured spike time.
    """
    time_threshold_predict_AP = []
    threshold_predict_AP = []

    time_pred = np.array(time_threshold_predict)
    thresh_pred = np.array(threshold_predict)

    for i, (start_idx, stop_idx) in enumerate(ap_boundaries):
        t_start = timestamp[start_idx]
        t_stop = timestamp[stop_idx]
        est_time = time_threshold_estimation[i]
        # Find all predicted spikes inside this AP interval
        mask = (time_pred >= t_start) & (time_pred <= t_stop)
        if not np.any(mask):
            # No predicted spike
            time_threshold_predict_AP.append(None)
            threshold_predict_AP.append(None)
        else:
            ap_times = time_pred[mask]
            ap_threshs = thresh_pred[mask]
            # Choose the predicted spike closest to the measured spike time
            idx_closest = np.argmin(np.abs(ap_times - est_time))
            time_threshold_predict_AP.append(ap_times[idx_closest])
            threshold_predict_AP.append(ap_threshs[idx_closest])

    return time_threshold_predict_AP, threshold_predict_AP


def predict_spike_count(voltage, timestamp, theta, check=False):
    """Predict spikes where membrane voltage crosses the threshold curve theta upward.

    Returns
    -------
    time_threshold_predict : list
        Predicted spike times (ms).
    threshold_predict : list
        Predicted threshold voltages (mV).
    """
    cross = False
    time_threshold_predict = []
    threshold_predict = []
    for i in range(len(voltage)):
        if voltage[i] > theta[i]:
            if cross is False:
                cross = True
                time_threshold_predict.append(timestamp[i])
                threshold_predict.append(voltage[i])
        else:
            cross = False

    # Visualization
    if check:
        plt.plot(timestamp, voltage, color="black", zorder=1)
        plt.plot(timestamp, theta, color="red", zorder=2)
        plt.scatter(time_threshold_predict, threshold_predict, zorder=3, color="green")
        plt.title(f"Predicted spike count: {len(threshold_predict)}")
        plt.show()

    return time_threshold_predict, threshold_predict
"""Dynamic threshold models (Form 1, Form 2, and Form 3) and Numba-accelerated Euler ODE solvers."""
import numpy as np
from utils.exceptions import OptimizationInterruptedException
from numba import jit


def solve_threshold_model_euler(voltage, dt, ThresholEquation, **kwargs):
    """Solve the dynamic threshold ODE using the Euler method with Numba acceleration."""
    theta = np.zeros_like(voltage)
    model_name = ThresholEquation.__name__
    theta[0] = ThresholEquation.theta_inf(v=voltage[0], **kwargs)
    total_len = len(voltage)
    chunk_size = 500

    # Select the Numba-accelerated solver function for the chosen threshold model
    if model_name == "FormOne":
        kernel = lambda s, e: _solve_form_1(voltage, dt, kwargs['tau_theta'], kwargs['ka'], kwargs['ki'], kwargs['Vi'],
                                            kwargs['VT'], s, e, theta)
    elif model_name == "FormTwo":
        kernel = lambda s, e: _solve_form_2(voltage, dt, kwargs['tau_theta'], kwargs['alpha'], kwargs['Vi'],
                                            kwargs['VT'], s, e, theta)
    else :
        kernel = lambda s, e: _solve_form_3(voltage, dt, kwargs['tau_theta'], kwargs['beta'], kwargs['ka'],
                                            kwargs['ki'], kwargs['Vi'], kwargs['VT'], s, e, theta)

    for start in range(1, total_len, chunk_size):
        end = min(start + chunk_size, total_len)
        kernel(start, end)

    return theta

@jit(nopython=True)
def _solve_form_1(voltage, dt, tau_theta, ka, ki, Vi, VT, start_idx, end_idx, theta_arr):
    """Euler ODE solver for Form 1 accelerated with Numba JIT."""
    for i in range(start_idx, end_idx):
        v_prev = voltage[i - 1]
        theta_inf = VT + ka * np.log(1.0 + np.exp((Vi - v_prev) / ki))
        dy = (theta_inf - theta_arr[i - 1]) / tau_theta
        theta_arr[i] = theta_arr[i - 1] + dt * dy

@jit(nopython=True)
def _solve_form_2(voltage, dt, tau_theta, alpha, Vi, VT, start_idx, end_idx, theta_arr):
    """Euler ODE solver for Form 2 accelerated with Numba JIT."""
    for i in range(start_idx, end_idx):
        v_prev = voltage[i - 1]
        theta_inf = VT if v_prev < Vi else alpha * (v_prev - Vi) + VT
        dy = (theta_inf - theta_arr[i - 1]) / tau_theta
        theta_arr[i] = theta_arr[i - 1] + dt * dy

@jit(nopython=True)
def _solve_form_3(voltage, dt, tau_theta, beta, ka, ki, Vi, VT, start_idx, end_idx, theta_arr):
    """Euler ODE solver for Form 3 accelerated with Numba JIT."""
    for i in range(start_idx, end_idx):
        v_prev = voltage[i - 1]
        theta_inf = beta * (v_prev - Vi) + VT + ka * np.log(1.0 + np.exp((Vi - v_prev) / ki))
        dy = (theta_inf - theta_arr[i - 1]) / tau_theta
        theta_arr[i] = theta_arr[i - 1] + dt * dy

class FormThree:
    """Dynamic threshold model Form 3 (Fontaine et al., 2014)."""
    params_name = ['tau_theta', 'beta', 'ka', 'ki', 'Vi', 'VT']

    @staticmethod
    def theta_inf(v, **kwargs):
        return kwargs['beta'] * (v - kwargs['Vi']) + kwargs['VT'] + kwargs['ka'] * np.log(1 + np.exp((kwargs['Vi'] - v) / kwargs['ki']))


class FormOne:
    """Dynamic threshold model Form 1 (Platkiewicz and Brette, 2010)."""
    params_name = ['tau_theta', 'ka', 'ki', 'Vi', 'VT']

    @staticmethod
    def theta_inf(v, **kwargs):
        return kwargs['VT'] + kwargs['ka'] * np.log(1 + np.exp((kwargs['Vi'] - v) / kwargs['ki']))


class FormTwo:
    """Dynamic threshold model Form 2 with piecewise linear steady-state threshold (Platkiewicz and Brette, 2011)."""
    params_name = ['tau_theta', 'alpha', 'Vi', 'VT']

    @staticmethod
    def theta_inf(v, **kwargs):
        if isinstance(v, np.ndarray):
            return np.where(v < kwargs['Vi'], kwargs['VT'], kwargs['alpha'] * (v - kwargs['Vi']) + kwargs['VT'])
        return kwargs['VT'] if v < kwargs['Vi'] else kwargs['alpha'] * (v - kwargs['Vi']) + kwargs['VT']
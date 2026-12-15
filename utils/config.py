"""Global configuration and shared state variables for APThreshold 2."""
from datetime import datetime
import os

# SQLite database settings
os.makedirs("results", exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
db_filename = f"{timestamp}.db"
db_path = ''

# Parameters and results for automatic AP extraction
AP_bounds = None
index_peaks = None
AP_id =None
AP_spike_data_id = None

peak = -10.
depolarization_length = 5.
repolarization_length = 5.
skip_first_spikes_num = 0

# Default data import settings
sample_rate = 40
v_unit = "mV"

# Current batch output folder name
batch_dir_name = None

# Output Excel file paths
estimated_threshold_excel_path = None
fitting_results_excel_path = None
predicted_threshold_excel_path = None
false_alarms_excel_path = None

# Batch processing flags
batch_optimization = False
batch_predict = False


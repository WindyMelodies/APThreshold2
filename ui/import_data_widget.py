"""Widget for importing experimental recordings and switching between imported traces."""
import json
from ui.batch_import_widget import BatchImportWidget
from ui.ui_import_data_window import Ui_import_datas_widget
from PySide6.QtWidgets import QWidget, QDialog
import sqlite3
from utils import config
from utils.plotting import Plotting
from utils.tools import load_sweep_array, sweep_exists, sweep_tree_exists, load_single_sweep_tree


class ImportDataWidget(Ui_import_datas_widget, QWidget):
    """Widget for batch importing recordings and loading a selected recording from SQLite."""
    flag_for_fig_window = 'import_datas'

    def __init__(self, main_window):
        super().__init__()
        self.batch_import_widget = None
        self.setupUi(self)
        self.data = None
        self.figure_set = None
        self.figure_set_origin = None
        self.spike_data_id = None
        self.dt = None
        self.file_path = config.db_path
        self.main_window = main_window
        self.setAcceptDrops(True)
        self.set_signal_slot()
        self.get_figure_set_origin()

    def set_signal_slot(self):
        self.pushButton_batch_import.clicked.connect(self.load_data)
        self.listWidget_imported_recordings.itemClicked.connect(self.on_sweep_clicked)

    def load_data(self):
        dialog = BatchImportWidget()
        if dialog.exec() == QDialog.Accepted:
            self.refresh_sweep_list_from_db()

    def refresh_sweep_list_from_db(self):
        """Read all imported recording names from SQLite and show them in the list."""
        self.listWidget_imported_recordings.clear()

        conn = sqlite3.connect(config.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT path FROM spike_train")
        paths = cursor.fetchall()

        sweep_names = set()
        for (path,) in paths:
            sweep_names.add(path.split('/')[0])

        for name in sorted(sweep_names):
            self.listWidget_imported_recordings.addItem(name)
        if self.listWidget_imported_recordings.count() > 0:
            first_item = self.listWidget_imported_recordings.item(0)
            self.listWidget_imported_recordings.setCurrentItem(first_item)
            self.listWidget_imported_recordings.itemClicked.emit(first_item)

        conn.close()

    def on_sweep_clicked(self, item, ):
        """Load the selected recording and its relevant data from SQLite into memory."""
        conn = sqlite3.connect(config.db_path)
        sweep_name = item.text()
        self.data = load_single_sweep_tree(conn, 'spike_train', sweep_name)
        timestamp = self.data['timestamp']['timestamp']
        self.dt = timestamp[1] - timestamp[0]
        batch_optimization = config.batch_optimization
        batch_predict = config.batch_predict
        if not (batch_optimization or batch_predict):
            self.figure_set = self.main_window.figure_set_experiment
            self.plotting_simulation = Plotting(data=self.data, figure_set=self.figure_set,
                                                axes=self.main_window.names['axes_AP'])
            # Update the SetFigWindow_AP with the new data.
            self.main_window.names['Canvas_AP'].draw()

        # Load AP bounds and update AP buttons
        if sweep_exists(table_name='AP_bounds', sweep_name=sweep_name, conn=conn):
            config.AP_bounds = load_sweep_array(table_name='AP_bounds', sweep_name=sweep_name, conn=conn)
            self.main_window.adjust_AP_buttons(timestamp=timestamp, ap_boundaries=config.AP_bounds)
        # Load measured threshold data and update the table and plot
        if self.main_window.CurvatureSpikeThreshold:
            if sweep_tree_exists(conn=conn, table_name='estimated_threshold', sweep_name=sweep_name):
                self.main_window.CurvatureSpikeThreshold.data = load_single_sweep_tree(conn=conn,
                                                                                       table_name='estimated_threshold',
                                                                                       sweep_name=sweep_name)
                if not (batch_optimization and batch_predict):
                    self.main_window.update_single_ui_visualization()
        # Load fitted threshold model parameters if available
        if sweep_exists(table_name='fitting_results', sweep_name=sweep_name, conn=conn):
            cur = conn.cursor()
            cur.execute(f"SELECT threshold_equation_parameters FROM fitting_results WHERE path = ?", (sweep_name,))
            row  = cur.fetchone()
            params = json.loads(row[0])
            self.update_threshold_equation_parameters(params_dict=params)

        # Load predicted threshold data if available
        if sweep_tree_exists(conn=conn, table_name='predicted_threshold', sweep_name=sweep_name):
            self.main_window.threshold_equation_workflow_1_panel.data = load_single_sweep_tree(conn=conn, table_name='predicted_threshold', sweep_name=sweep_name)
            self.main_window.threshold_equation_workflow_1_panel.display_res()

        conn.close()

    def update_threshold_equation_parameters(self, params_dict):
        params_list = []
        params_name_list = ['tau_theta', 'alpha','beta', 'ka', 'ki', 'Vi', 'VT']

        for i, name in enumerate(params_name_list):
            if name in params_dict:
                params_list.append(params_dict[name])

        if len(params_list) == 5:
            equation_name = 'FormOne'
        elif len(params_list) == 4:
            equation_name = 'FormTwo'
        elif len(params_list) == 6:
            equation_name = 'FormThree'
        self.main_window.threshold_equation_workflow_1_panel.configure_parameters_window.update_fixed_value_button(
            equation_name=equation_name, best_solution=params_list)

    def get_figure_set_origin(self):
        fig_1_1 = {'1': {'x': ('timestamp', 'timestamp'), 'y': ('voltage', 'voltage'),
                         'label': ''}}
        fig_1_2 = {'1': {'x': ('voltage', 'voltage'), 'y': ('voltage', 'dV/dt'),
                         'label': ''}}
        fig_2_1 = {}
        fig_2_2 = {}
        self.figure_set_origin = {(1, 1): fig_1_1, (1, 2): fig_1_2, (2, 1): fig_2_1, (2, 2): fig_2_2}
        self.figure_set = self.figure_set_origin
        self.main_window.figure_set_experiment = self.figure_set_origin.copy()

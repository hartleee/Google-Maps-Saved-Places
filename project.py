from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QAbstractTableModel, Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, QTableView, QFileDialog, QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox, QCheckBox, QScrollArea, QLineEdit

from pathlib import Path
import pandas as pd
import df2tables as df2t

from UI.Scripts.csv_reader import open_csv, save_csv_to_file
from UI.Scripts.env_file import check_env_file
from UI.Scripts.fields_from_gmaps import fields_from_gmaps as fields_list, fields_for_columnDefs, convert_fields
from UI.Scripts.gmaps_api import update_data_through_api

# =======
# RUN GUI
# =======

def main():
    app = QApplication([])
    window = MainWindow()

    window.show()
    app.exec()


# --- PySide6 table that allows editing. From https://www.pythonguis.com/faq/editing-pyside6-tableview/ ---

class ListModel(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

        # map headers to dict 
        self._column_map = {}
        for i, header in enumerate(self._data[0]):
            self._column_map[header] = i

    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self._data[0])
    
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if index.isValid():
            if role == Qt.ItemDataRole.DisplayRole or role == Qt.ItemDataRole.EditRole:
                value = self._data[index.row()][index.column()]
                return str(value)
            if role == Qt.ItemDataRole.ForegroundRole:
                row = index.row()
                col = index.column()

                # find index of Place ID, Address, textQuery, and Title
                if row != 0:
                    marker_headers = ["Place ID", "Address", "textQuery", "Title"]
                    
                    selected = None
                    for header in marker_headers:

                        # if header exists in columns, get column index
                        if header in self._column_map:
                            # get column index
                            col_index = self._column_map[header]

                            # if data exists and is not empty
                            if self._data[row][col_index] and str(self._data[row][col_index]).strip() != "":
                                selected = header
                                break

                    # if selected exists and the current column index is the selected column index
                    if selected and col == self._column_map.get(selected):
                        if QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark:
                            return QColor(88, 166, 255)     # https://github.com/orgs/community/discussions/51233
                        else:
                            return QColor(0, 0, 255)


    def setData(self, index, value, role):
        if role == Qt.ItemDataRole.EditRole:
            # don't allow changing of headers
            if index.row() != 0:
                self._data[index.row()][index.column()] = value
                return True
            else:
                return False
        return False

    def headerData(self, section, orientation, role):    # https://www.pythonguis.com/tutorials/pyside6-qtableview-modelviews-numpy-pandas/
        # section is the index of the column/row.
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data[0][section])

    def flags(self, index):
        return (
            Qt.ItemFlag.ItemIsSelectable
            | Qt.ItemFlag.ItemIsEnabled
            | Qt.ItemFlag.ItemIsEditable
        )


# ===========
# MAIN WINDOW
# ===========

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        width = 1000
        height = 700

        # set dark theme
        QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark)        # https://stackoverflow.com/questions/77016334/new-way-of-dark-mode-in-pyqt6-pyside6
        self.current_mode = QGuiApplication.styleHints().colorScheme()

        self.csv_filepath = ""

        self.setWindowTitle("Google Maps Saved Places - Data for API")
        self.resize(width, height)
        
        # central container
        container = QWidget()
        self.setCentralWidget(container)

        # create layouts and build sidebar
        main_layout = QHBoxLayout(container)
        tableview_layout = QVBoxLayout()
        bot_buttons_layout = QHBoxLayout()
        sidebar_layout = self.build_sidebar()

        # buttons
        self.btn_dark = QPushButton("Toggle Dark Mode")
        self.btn_dark.clicked.connect(self.dark_mode_toggle)

        self.btn_open_csv = QPushButton("Open CSV")
        self.btn_open_csv.clicked.connect(self.open_file)

        self.btn_update = QPushButton("Save CSV")
        self.btn_update.clicked.connect(self.save_csv)

        self.btn_process = QPushButton("Process Table")
        self.btn_process.clicked.connect(self.run_final_checks_before_processing)        

        # table and data
        self.table = QTableView()
        data = [
            ['Title', 'Note','URL','Tags','Comment'],
        ]
        self.model = ListModel(data)
        self.table.setModel(self.model)
        self.table.hideRow(0)

        # label with instructions
        self.instructions = QLabel("<b>Instructions</b>: Ensure your Google Maps API key is in a .env file in the same directory as this script. Then, press <u>Open CSV</u> at the bottom to open the CSV file you received from Google Takeout.<br>")
        self.instructions.setWordWrap(True)

        # add to layouts
        bot_buttons_layout.addWidget(self.btn_dark)
        bot_buttons_layout.addWidget(self.btn_open_csv)
        bot_buttons_layout.addWidget(self.btn_update)
        bot_buttons_layout.addSpacing(500)
        bot_buttons_layout.addWidget(self.btn_process)

        tableview_layout.addWidget(self.instructions)
        tableview_layout.addWidget(self.table)

        tableview_layout.addLayout(bot_buttons_layout)
        
        main_layout.addLayout(sidebar_layout)
        main_layout.addLayout(tableview_layout)

        self.popup_dialog = None


    # ----------------
    # Dark Mode Toggle
    # ----------------

    def dark_mode_toggle(self) -> None:
        if self.current_mode == Qt.ColorScheme.Dark:
            QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Light)
            self.current_mode = Qt.ColorScheme.Light
            if "color:" in self.instructions.text():
                self.instructions.setText(self.instructions.text().replace("#58a6ff", "#0000EE"))

        else:
            QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark)
            self.current_mode = Qt.ColorScheme.Dark
            if "color:" in self.instructions.text():
                self.instructions.setText(self.instructions.text().replace("#0000EE", "#58a6ff"))


    # -------------
    # Build Sidebar
    # -------------

    def build_sidebar(self) -> QVBoxLayout:
        
        self.some_widget = QWidget()
        self.some_widget.setMinimumWidth(200)

        scrollArea = QScrollArea()
        scrollArea.setWidgetResizable(True)

        layout = QVBoxLayout(self.some_widget)

        scrollArea.setWidget(self.some_widget)
        scrollArea.setMinimumWidth(200)
        scrollArea.setMaximumWidth(300)

        sidebar_layout = QVBoxLayout()
        sidebar_layout.addWidget(scrollArea)

        # for tracking
        self.checkbox_tracker = []

        # loop through fields (from fields_from_gmaps) and add checkboxes 
        for name, fields in fields_list:
            layout.addWidget(QLabel(f"<h3>{name}</h3>"))

            for key, value in fields.items():
                checkbox = QCheckBox()
                checkbox.setText(key)
                layout.addWidget(checkbox)

                # if photos, add max width and max height input fields
                if key == "Photos":
                    self.photo_sizer_width = QLineEdit()
                    self.photo_sizer_width.setPlaceholderText("Max width (px, default 150)")
                    self.photo_sizer_width.setMaximumWidth(170)
                    layout.addWidget(self.photo_sizer_width)

                    self.photo_sizer_height = QLineEdit()
                    self.photo_sizer_height.setPlaceholderText("Max height (px, default 150)")
                    self.photo_sizer_height.setMaximumWidth(170)
                    layout.addWidget(self.photo_sizer_height)

                    self.photo_embed = QCheckBox()
                    self.photo_embed.setText("Embed Photos")
                    self.photo_embed.setStyleSheet("QCheckBox {color: #00a64d;}")
                    layout.addWidget(self.photo_embed)

                # timezone is required for Current Hours or Regular hours, so automatically check timezone checkbox if either of these is checked
                if key == "Current Hours" or key == "Regular Hours":
                    checkbox.stateChanged.connect(self.check_timezone)
                    
                self.checkbox_tracker.append((checkbox, value))


        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addStretch()
        
        return sidebar_layout

    # --------------
    # Check Timezone
    # --------------

    # --- Timezone is required to process Current Hours or Regular hours, so automatically check the timezone checkbox if either of these is checked. checkbox_tracker contains rows of (checkbox, value) ---

    def check_timezone(self, state) -> None:    # https://www.pythonguis.com/docs/qcheckbox/
        state =  Qt.CheckState(state)
        if state == Qt.CheckState.Checked:
            for thing in self.checkbox_tracker:
                if thing[1] == "timeZone":
                    thing[0].setChecked(True)
                    break

    # ----------
    # Show Error
    # ----------

    # --- Showing an error message box ---

    def show_error(self, some_title: str, some_text: str, testing=False) -> None:  
        error_dialog = QMessageBox(self)
        error_dialog.setWindowTitle(some_title)
        error_dialog.setText(some_text)
        error_dialog.setIcon(QMessageBox.Icon.Warning)
        self.popup_dialog = error_dialog
        if not testing:     # https://learnpyqt.dev/testing/#dialogs-in-tests
            error_dialog.exec()

    # ---------
    # Open File
    # ---------
    
    # --- when button is pressed, open a dialog to pick a .csv file --- 

    def open_file(self, testing=False, test_path="") -> None:    # https://stackoverflow.com/questions/63123909/refreshing-qtableview-after-loading-new-data
        self.popup_dialog = QFileDialog()
        self.popup_dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)       # https://stackoverflow.com/questions/40732850/how-to-set-stylesheet-on-qfiledialog#comment68804582_40733220    https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QFileDialog.html#PySide6.QtWidgets.QFileDialog.Option        
        self.popup_dialog.setNameFilter("CSV from Google Takeout (*.csv)")
        self.popup_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)

        if not testing:
            dialog_success = self.popup_dialog.exec()

            if dialog_success:
                selected_files = self.popup_dialog.selectedFiles()
            else:
                print("Cancelled")
                return
        else:
            dialog_success = True
            if test_path == "":
                raise ValueError("Test path must have a value and must not be empty.")
            else:
                selected_files = [test_path]

        # if success and file is a .csv with proper headers, open and load .csv as list and add additional headers

        if selected_files[0].lower().endswith(".csv"):
            csv_list = open_csv(selected_files[0])

            if self.check_csv_headers(csv_list, testing):

                self.csv_filepath = selected_files[0]
                self.add_additional_headers(csv_list)

                # if dark theme vs light theme, use different blue
                if self.current_mode == Qt.ColorScheme.Dark:
                    blue_font_color = "#58a6ff"    # https://github.com/orgs/community/discussions/51233
                else:
                    blue_font_color = "#0000FF"

                self.instructions.setText(f"<b>Instructions</b>: Ensure data below is ready to search via Google Maps API. By default, it will search the <u>Title</u>. If multiple matches are found, it will return the first match.<br><br>To enhance/pinpoint the search, you can enter values under the following headers (which will be searched in this order and whichever exists first): <u>Place ID</u>, <u>Address</u>, <u>textQuery</u>. The <span style=\"color:{blue_font_color};\">blue</span> text below indicates which one will be searched. Here is more info about each field:<ul><li><b>Place ID</b>: Use <a href=\"https://developers.google.com/maps/documentation/javascript/examples/places-placeid-finder\">Google's Place ID Finder</a> to find the Place ID.</li><li><b>Address</b>: Searched as \"(Title) at (Address)\". For example, for Title = \"Harry's home\" and Address = \"4 Privet Drive\", the API search = \"Harry's home at 4 Privet Drive\".</li><li><b>textQuery</b>: Text string to search. Find more info at <a href=\"https://developers.google.com/maps/documentation/places/web-service/text-search#textquery\">Google Maps documentation</a>.</li></ul>As you make changes to the table below, you can save those changes back to the original .csv file using the <u>Save CSV</u> button.<br><br>On the left sidebar, select the fields you wish to show from the Google Maps API. See API global pricing at <a href=\"https://developers.google.com/maps/billing-and-pricing/pricing#places-pricing\">Price List for Places API (New)</a>.<br>")
                self.instructions.setWordWrap(True)

                # Update model and table
                self.model = ListModel(csv_list)
                self.table.setModel(self.model) 
                self.model.layoutChanged.emit()
                return
            else:
                return

        else:
            self.show_error("File not CSV", "Selected file is not a .CSV file. Please select the .CSV file generated from Google Takeout.", testing)
            return

        

    # -----------------
    # Check CSV Headers
    # -----------------

    # --- Ensure that .csv headers are correct before loading .csv into interface ---

    def check_csv_headers(self, csv_list: list, test=False) -> bool:

        # if .csv list is not empty
        if csv_list:
            csv_headers = csv_list[0]
            standard_headers = ["Title", "Note", "URL", "Tags", "Comment"]
            missing_headers = [header for header in standard_headers if header not in csv_headers]

            # if .csv doesn't have the right headers
            if missing_headers:
                if len(missing_headers) == 1:
                    missing_headers_display = f"The missing header in the selected file is:\n{missing_headers[0]}"
                else:
                    missing_headers_display = f"The missing headers in the selected file are:\n{", ".join(missing_headers)}"

                self.show_error("CSV is missing headers", f"Please ensure that the CSV file has headers from Google Takeout:\nTitle, Note, URL, Tags, Comment\n\n{missing_headers_display}", test)

                return False

            else:
                return True
        
        else:
            self.show_error("CSV is empty", "The selected file is empty.", test)
            return False

    # ----------------------
    # Add Additional Headers
    # ----------------------

    # --- Once .csv is verified, add additional headers if needed ---

    def add_additional_headers(self, some_csv_list: list) -> list:
        csv_headers = some_csv_list[0]
        additional_headers = ["textQuery", "Address", "Place ID"]
        missing_addl_headers = [header for header in additional_headers if header not in csv_headers]

        if missing_addl_headers:
            # add to header row
            some_csv_list[0].extend(missing_addl_headers)

            # add blanks to rest of rows
            for index in range(1, len(some_csv_list)):
                some_csv_list[index].extend([""] * len(missing_addl_headers))
        return some_csv_list

    # --------
    # Save CSV
    # --------

    # --- Save button will open a dialog window to save the file ---

    def save_csv(self, testing=False) -> None:
        if self.csv_filepath:
            save_csv_to_file(self.model._data, self.csv_filepath)
            save_success_dialog = QMessageBox(self)
            save_success_dialog.setWindowTitle("Saved")
            save_success_dialog.setText(f"Table has been saved to {self.csv_filepath}")
            if not testing:
                save_success_dialog.exec()

        else: 
            self.show_error("No file opened", "No file has been opened", testing)
   
    # -------------------------------
    # Run Final Checks For Processing
    # -------------------------------

    # --- Run final checks, then process data, run API, convert to dataframe, and save as HTML using df2tables ---
    
    def run_final_checks_before_processing(self, testing=False, test_filepath="", test_filename="") -> None:
        if check_env_file():    # check if .env file exists and API key is present 
            if self.model.rowCount(0) > 1:  # check if there is data in the rows
                if self.check_final_headers_for_processing():
                    if self.verify_checkboxes_timezone_hours():
                        if len(self.get_selected_checkboxes()) >= 1:
                            if "photos" in self.get_selected_checkboxes():
                                if self.check_width_height():
                                    self.run_process(testing, test_filepath, test_filename)
                                else:
                                    self.show_error("Check Width/Height", 
                                                    "Please ensure that the width and height are positive integers.", testing)
                            else:
                                self.run_process(testing, test_filepath, test_filename)
                        else:
                            self.show_error("Check Fields", 
                                            "Please select at least one field in the checkboxes on the left sidebar.", testing)
                    else:
                        self.show_error("Time Zone Required", 
                                        "When 'Regular Hours' or 'Current Hours' is selected, 'Time Zone' must also be selected. Please select 'Time Zone'.", testing)
                else:
                    self.show_error("Check Headers", 
                                        "Headers should contain Title, textQuery, Address, and Place ID.", testing)
            else:
                self.show_error("Table empty", 
                                "No rows to process", testing)
        else:
            self.show_error("Check .env file",
                            "Check that a .env file exists in this script's directory. Also check that the gmaps_api key exists in the .env file. See .env.example for an example.<br><br>You can get an API key from the <a href=\"https://console.cloud.google.com/apis/credentials\">Google Cloud console</a>.", testing)

    # ----------------------------------
    # Check Final Headers For Processing
    # ----------------------------------

    def check_final_headers_for_processing(self) -> bool:
        important_headers = ['Title', 'textQuery', 'Address', 'Place ID']

        return all(_ in self.model._data[0] for _ in important_headers)  # https://www.tutorialspoint.com/article/python-check-if-a-list-is-contained-in-another-list

    # ------------------------------------------------------------------
    # Verify Checkboxes: Specifically Timezone For Current/Regular Hours
    # ------------------------------------------------------------------

    def verify_checkboxes_timezone_hours(self) -> bool:
        selected_checkboxes = self.get_selected_checkboxes()

        # Check if TimeZone checkbox is selected with Current Hours/Regular Hours
        if ('regularOpeningHours' in selected_checkboxes or 'currentOpeningHours' in selected_checkboxes) and 'timeZone' not in selected_checkboxes:
            return False
        else:
            return True
        
    # -----------------------
    # Get Selected Checkboxes
    # -----------------------

    def get_selected_checkboxes(self) -> list:
        selected_checkboxes = []
        for checkbox, field in self.checkbox_tracker:
            if checkbox.isChecked():
                selected_checkboxes.append(field)

        return selected_checkboxes

    # ----------------------------
    # Check Input for Width/Height
    # ----------------------------

    def check_width_height(self) -> bool:
        if not self.photo_sizer_width.text() and not self.photo_sizer_height.text():
            return True
        else:
            try:
                photo_width = int(self.photo_sizer_width.text())
                photo_height = int(self.photo_sizer_height.text())
                if photo_width > 0 and photo_height > 0:
                    return True
                else:
                    return False
            except ValueError:
                return False


    # -----------
    # Run Process
    # -----------

    # process data, run api, and then convert to df and save as html

    def run_process(self, testing=False, filepath="", filename="") -> None:
       
        print("Processing...")

        # convert field codes to field names
        selected_checkboxes_names = convert_fields(self.get_selected_checkboxes(), 'names')
        
        # extend header rows with additional columns
        current_headers_ref = self.model._data[0]
        num_headers_to_add = sum(1 for header in selected_checkboxes_names if header not in current_headers_ref)

        current_headers_ref.extend(header for header in selected_checkboxes_names if header not in current_headers_ref)     # only add non-duplicate headers: https://www.geeksforgeeks.org/python/python-combine-two-lists-by-maintaining-duplicates-in-first-list/

        for data_row in range(1, len(self.model._data)):
            self.model._data[data_row].extend([None] * num_headers_to_add)
        
        set_photo_width = 150
        set_photo_height = 150
        if self.photo_sizer_width.text():
            set_photo_width = int(self.photo_sizer_width.text())
        if self.photo_sizer_height.text():
            set_photo_height = int(self.photo_sizer_height.text())

        embed_photos = self.photo_embed.isChecked()
        
        processed_list = update_data_through_api(self.model._data, self.get_selected_checkboxes(), set_photo_width, set_photo_height, embed_photos)
        df_processed = self.convert_to_dataframe(processed_list)

        if testing:
            if filepath == "" or filename == "" or not isinstance(filepath, str) or not isinstance(filename, str):
                raise ValueError("For testing, please provide a test path for the first argument, and the filename without extension for the second argument.")
            else:
                save_path, saved_filename = self.get_save_filename(testing, filepath, filename)
        else:
            save_path, saved_filename = self.get_save_filename()

        render_HTML_with_df2tables(df_processed, save_path, saved_filename, set_photo_width, testing)
        
        print("Done.")
        self.close()
                
    # --------------------
    # Convert To Dataframe
    # --------------------

    # --- convert list to dataframe and drop blank columns ---

    def convert_to_dataframe(self, some_list: list) -> pd.DataFrame:
        df = pd.DataFrame(some_list)
        df.columns = df.iloc[0]     # https://www.statology.org/pandas-set-first-row-as-header/
        df = df[1:]
        df.reset_index(drop=True, inplace=True)
        df = df.fillna('')

        # drop blank columns that are not selected
        drop_col_names = ['Note', 'Tags', 'Comment', 'textQuery']

        for col_to_drop in drop_col_names:
            drop_if_all_blank_strs(df, col_to_drop)

        return df

    # -----------
    # Save Dialog
    # -----------

    # --- save dialog to get filename ---

    def get_save_filename(self, testing=False, test_path="", test_filename="") -> tuple:

        if testing:
            if test_path == "" or test_filename == "":
                raise ValueError("For testing, please provide a test path for the first argument, and the filename without extension for the second argument.")
            else:
                return test_path, test_filename
        else:
            save_dialog = QFileDialog()
            save_dialog.setNameFilter("HTML (*.html)")
            save_dialog.setFileMode(QFileDialog.FileMode.AnyFile)

            saved_file_path = save_dialog.getSaveFileName(self, "Save File", "Google Maps Saved Places.html","HTML (*.html")

            saved_file_path_only, *rest = saved_file_path
            saved_filename_no_ext = Path(saved_file_path_only).stem

            return saved_file_path_only, saved_filename_no_ext


# ============================================================
# RENDER AS HTML USING https://github.com/ts-kontakt/df2tables
# ============================================================

def render_HTML_with_df2tables(some_dataframe: pd.DataFrame, some_path: str, some_filename: str, some_width: float, testing=False) -> None:
    template_path = Path(__file__).parent.joinpath('UI/updated_template.html')       # https://stackoverflow.com/questions/4060221/how-to-reliably-open-a-file-in-the-same-directory-as-the-currently-running-scrip#comment140071114_65174822

    custom_config = {
        "fixedColumns": {
            "left": 1
        },
        "pageLength": 500,
        'colReorder': True,
        'columnDefs': [],
        'scrollY': ''   # default 70vh, set to blank to fit to content and not viewport
    }

    buttons_list = ['csv', 'excel', 'pdf', 'copy']

    # adjust custom_config based on what is selected

    if 'Photo 1' in some_dataframe.columns:
        photo_1_index = some_dataframe.columns.get_loc("Photo 1")
        photo_2_index = some_dataframe.columns.get_loc("Photo 2")
        photo_3_index = some_dataframe.columns.get_loc("Photo 3")
        
        photos_config = {
            'targets': [photo_1_index, photo_2_index, photo_3_index],
            'width': str(some_width * 2.2) + 'px'
        }

        try_column_defs(custom_config, photos_config)

    if 'Types' in some_dataframe.columns:
        some_dataframe['Types'] = some_dataframe['Types'].apply(lambda x: ', '.join(x)).astype(str)    # https://www.w3schools.com/python/pandas/ref_df_apply.asp
    
    for i, header in enumerate(some_dataframe.columns):       # add column defs for columnControl since in the render() function, load_column_control is False (default of True was producing bugs)
        field_columnDefs = fields_for_columnDefs.get(header, [])
        
        some_config = {
            'targets': i
        }
        for columnDef in field_columnDefs:
            some_config.update(columnDef)

        try_column_defs(custom_config, some_config)
    
    if testing:
        df2t.render(some_dataframe, 
                    to_file=some_path,
                    title=some_filename,
                    buttons=buttons_list,   # type: ignore      (ignore type error: https://github.com/microsoft/pylance-release/issues/196#issuecomment-668102195) (my pull request: https://github.com/ts-kontakt/df2tables/pull/7)
                    js_opts=custom_config,
                    templ_path=template_path, 
                    render_opts={"load_column_control": False},
                    startfile=False
                    )
    else:
        df2t.render(some_dataframe, 
                    to_file=some_path,
                    title=some_filename,
                    buttons=buttons_list,   # type: ignore      (ignore type error: https://github.com/microsoft/pylance-release/issues/196#issuecomment-668102195) (my pull request: https://github.com/ts-kontakt/df2tables/pull/7)
                    js_opts=custom_config,
                    templ_path=template_path,
                    render_opts={"load_column_control": False}
                    )


# ===============
# TRY COLUMN DEFS
# ===============

# --- Try adding a dict to columnDefs in custom config, setting if columnDefs doesn't exist or appending if does exist ---

def try_column_defs(some_config: dict, some_dict_to_add: dict) -> None:
    try:
        some_config["columnDefs"].append(
            some_dict_to_add
        )
    except KeyError:
        some_config["columnDefs"] = [some_dict_to_add]


# ======================
# DROP IF ALL BLANK STRS
# ======================

# --- Drop column if it is all blank ---

def drop_if_all_blank_strs(some_df, some_col: str) -> None:   # https://stackoverflow.com/questions/49677060/pandas-count-empty-strings-in-a-column

    if some_col in some_df:

        # if number of blanks is equal to length of df
        if (some_df[some_col] == '').sum() == len(some_df[some_col]):

            # drop in place
            some_df.drop(columns=[some_col], inplace=True)

if __name__ == "__main__":
    main()

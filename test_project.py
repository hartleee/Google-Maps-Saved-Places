from project import MainWindow
from UI.Scripts.fields_from_gmaps import fields_from_gmaps

from pathlib import Path
from PySide6.QtWidgets import QTableView, QPushButton, QMessageBox, QCheckBox, QLineEdit

from dotenv import load_dotenv, set_key, unset_key
import os
import csv

# =========
# VARIABLES
# =========

starting_instructions = "<b>Instructions</b>: Ensure your Google Maps API key is in a .env file in the same directory as this script. Then, press <u>Open CSV</u> at the bottom to open the CSV file you received from Google Takeout.<br>"
updated_instructions = f"<b>Instructions</b>: Ensure data below is ready to search via Google Maps API. By default, it will search the <u>Title</u>. If multiple matches are found, it will return the first match.<br><br>To enhance/pinpoint the search, you can enter values under the following headers (which will be searched in this order and whichever exists first): <u>Place ID</u>, <u>Address</u>, <u>textQuery</u>. The <span style=\"color:#58a6ff;\">blue</span> text below indicates which one will be searched. Here is more info about each field:<ul><li><b>Place ID</b>: Use <a href=\"https://developers.google.com/maps/documentation/javascript/examples/places-placeid-finder\">Google's Place ID Finder</a> to find the Place ID.</li><li><b>Address</b>: Searched as \"(Title) at (Address)\". For example, for Title = \"Harry's home\" and Address = \"4 Privet Drive\", the API search = \"Harry's home at 4 Privet Drive\".</li><li><b>textQuery</b>: Text string to search. Find more info at <a href=\"https://developers.google.com/maps/documentation/places/web-service/text-search#textquery\">Google Maps documentation</a>.</li></ul>As you make changes to the table below, you can save those changes back to the original .csv file using the <u>Save CSV</u> button.<br><br>On the left sidebar, select the fields you wish to show from the Google Maps API. See API global pricing at <a href=\"https://developers.google.com/maps/billing-and-pricing/pricing#places-pricing\">Price List for Places API (New)</a>.<br>"
starting_headers = ['Title', 'Note','URL','Tags','Comment']
additional_headers = ['Title', 'Note','URL','Tags','Comment', "textQuery", "Address", "Place ID"]



# ====================================
# TEST MAIN WINDOW - ELEMENTS CREATION
# ====================================

# Checks to make sure all checkboxes created in the window have matching and correct text from fields_from_gmaps

def test_checkboxes_created(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    window_checkboxes_text = []
    field_checkboxes_text = []

    window_checkboxes = window.findChildren(QCheckBox)

    for checkbox in window_checkboxes:
        window_checkboxes_text.append(checkbox.text())

    for _, dict in fields_from_gmaps:
        for checkbox_name in dict.keys():
            field_checkboxes_text.append(checkbox_name)

    field_checkboxes_text.append("Embed Photos")    # add "Embed Photos" checkbox as well
    assert set(window_checkboxes_text) == set(field_checkboxes_text)


# Checks to make sure the starting instructions are correct

def test_instructions_starting(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)
 
    assert window.instructions.text() == starting_instructions


# Checks to make sure the buttons exist

def test_buttons(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    open_csv_btn = None
    save_csv_btn = None
    process_csv_btn = None

    for button in window.findChildren(QPushButton):
        if button.text() == "Open CSV":
            open_csv_btn = button
        elif button.text() == "Save CSV":
            save_csv_btn = button
        elif button.text() == "Process Table":
            process_csv_btn = button

    assert open_csv_btn is not None
    assert save_csv_btn is not None
    assert process_csv_btn is not None


# Checks the instantiation of QTableView and its starting header row

def test_table_view(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    table_view = None
    table_view = window.findChild(QTableView)

    assert table_view is not None
    assert window.model._data[0] == starting_headers



# ============================
# TEST MAIN WINDOW - FUNCTIONS
# ============================

# -----------------------
# Test Time Zone Checkbox
# -----------------------

# Test to make sure when "Regular Hours" is checked, "Time Zone" should also be checked automatically

def test_check_timezone_regular_hours(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    regular_hours_checkbox = None
    time_zone_checkbox = None


    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Regular Hours":
            regular_hours_checkbox = checkbox
        elif checkbox.text() == "Time Zone":
            time_zone_checkbox = checkbox

    assert regular_hours_checkbox is not None
    assert time_zone_checkbox is not None

    # Check Regular Hours and Assert
    regular_hours_checkbox.setChecked(True)
    assert time_zone_checkbox.isChecked()


# Test to make sure when "Current Hours" is checked, "Time Zone" should also be checked automatically

def test_check_timezone_current_hours(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    current_hours_checkbox = None
    time_zone_checkbox = None

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Current Hours":
            current_hours_checkbox = checkbox
        elif checkbox.text() == "Time Zone":
            time_zone_checkbox = checkbox

    assert current_hours_checkbox is not None
    assert time_zone_checkbox is not None

    # Check Current Hours and Assert
    current_hours_checkbox.setChecked(True)
    assert time_zone_checkbox.isChecked()


# Test to make sure when "Regular Hours" or "Current Hours" is checked and unchecked, "Time Zone" should be checked/unchecked appropriately, and checking other checkboxes does not affect "Time Zone" checkbox

def test_check_timezone_current_regular_other(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    regular_hours_checkbox = None
    current_hours_checkbox = None
    time_zone_checkbox = None
    status_checkbox = None
    allows_dogs_checkbox = None

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Regular Hours":
            regular_hours_checkbox = checkbox
        elif checkbox.text() == "Current Hours":
            current_hours_checkbox = checkbox
        elif checkbox.text() == "Time Zone":
            time_zone_checkbox = checkbox
        elif checkbox.text() == "Status":
            status_checkbox = checkbox
        elif checkbox.text() == "Allows Dogs":
            allows_dogs_checkbox = checkbox

    assert regular_hours_checkbox is not None
    assert current_hours_checkbox is not None
    assert time_zone_checkbox is not None
    assert status_checkbox is not None
    assert allows_dogs_checkbox is not None

    # Check Regular Hours and Assert
    regular_hours_checkbox.setChecked(True)
    assert time_zone_checkbox.isChecked()

    # reset 
    regular_hours_checkbox.setChecked(False)
    time_zone_checkbox.setChecked(False)

    assert not time_zone_checkbox.isChecked()

    # Check Current Hours and Assert
    current_hours_checkbox.setChecked(True)
    assert time_zone_checkbox.isChecked()

    # reset 
    current_hours_checkbox.setChecked(False)
    time_zone_checkbox.setChecked(False)

    assert not time_zone_checkbox.isChecked()

    # Check Status and Assert (Time Zone NOT checked)
    status_checkbox.setChecked(True)
    assert not time_zone_checkbox.isChecked()

    # reset 
    status_checkbox.setChecked(False)
    time_zone_checkbox.setChecked(False)

    assert not time_zone_checkbox.isChecked()

    # Check Allows Dogs and Assert (Time Zone NOT checked)
    allows_dogs_checkbox.setChecked(True)
    assert not time_zone_checkbox.isChecked()



# ---------------------------
# Test Error Message Creation
# ---------------------------

# Test if error message is created successfully

def test_show_error_version1(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    window.show_error("Test Title", "Test Message", testing=True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Test Title"
    assert window.popup_dialog.text() == "Test Message"


# Test if another error message is created successfully

def test_show_error_version2(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    window.show_error("Another Test Title", "Another Test Message", testing=True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Another Test Title"
    assert window.popup_dialog.text() == "Another Test Message"



# -----------------
# Test Opening File
# -----------------

# VALID CSVs   (Alternative method for testing modal: https://stackoverflow.com/questions/76249068/pytest-qt-handle-qfiledialog-automatically)

# Valid CSV - 3 places

def test_open_file_valid_3(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    assert window.csv_filepath == some_test_path_3
    assert window.model.rowCount(0) > 3        # 3 data rows + 1 header row
    assert window.instructions.text() == updated_instructions


# Valid CSV - 10 places

def test_open_file_valid_10(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_10 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 10 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_10)

    assert window.csv_filepath == some_test_path_10
    assert window.model.rowCount(0) > 10        # 10 data rows + 1 header row
    assert window.instructions.text() == updated_instructions


# INVALID CSVs

# Invalid test - not a CSV

def test_open_file_not_CSV(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_not_csv = str(Path(__file__).parent.joinpath('Tests/Test - Invalid - Not a CSV.txt'))
    window.open_file(testing=True, test_path=some_test_path_not_csv)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "File not CSV"
    assert window.popup_dialog.text() == "Selected file is not a .CSV file. Please select the .CSV file generated from Google Takeout."
    assert window.csv_filepath != some_test_path_not_csv
    assert window.instructions.text() == starting_instructions


# Invalid test - Empty CSV

def test_open_file_empty_CSV(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_empty = str(Path(__file__).parent.joinpath('Tests/Test - Invalid - Empty.csv'))
    window.open_file(testing=True, test_path=some_test_path_empty)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "CSV is empty"
    assert window.popup_dialog.text() == "The selected file is empty."
    assert window.csv_filepath != some_test_path_empty
    assert window.instructions.text() == starting_instructions



# ----------------------
# Test Check CSV Headers
# ----------------------

# Test if check_csv_headers works properly for invalid CSVs (through open_file)

# Invalid test - Missing headers: Comment

def test_check_csv_headers_missing_comment(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_missing_comment = str(Path(__file__).parent.joinpath('Tests/Test - Invalid - Missing Header - Comment.csv'))
    window.open_file(testing=True, test_path=some_test_path_missing_comment)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "CSV is missing headers"
    assert window.popup_dialog.text() == "Please ensure that the CSV file has headers from Google Takeout:\nTitle, Note, URL, Tags, Comment\n\nThe missing header in the selected file is:\nComment"
    assert window.csv_filepath != some_test_path_missing_comment
    assert window.instructions.text() == starting_instructions


# Invalid test - Missing headers: Tags & Comment

def test_check_csv_headers_missing_tags_comment(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_missing_tags_comment = str(Path(__file__).parent.joinpath('Tests/Test - Invalid - Missing Headers - Tags and Comment.csv'))
    window.open_file(testing=True, test_path=some_test_path_missing_tags_comment)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "CSV is missing headers"
    assert window.popup_dialog.text() == "Please ensure that the CSV file has headers from Google Takeout:\nTitle, Note, URL, Tags, Comment\n\nThe missing headers in the selected file are:\nTags, Comment"
    assert window.csv_filepath != some_test_path_missing_tags_comment
    assert window.instructions.text() == starting_instructions



# ------------------------------
# Test Adding Additional Headers
# ------------------------------

# Test if additional headers are added after a CSV is successfully loaded - 3 places

def test_add_additional_headers_3(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    assert window.model._data[0] == additional_headers


# Test if additional headers are added after a CSV is successfully loaded - 10 places

def test_add_additional_headers_10(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_10 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 10 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_10)

    assert window.model._data[0] == additional_headers


# Test if a CSV is saved after making changes

def test_save_csv_success(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    some_test_save_path = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places (Test).csv'))
    window.csv_filepath = some_test_save_path

    # make edits to data
    window.model._data[1][4] = "Test Comment"
    window.model._data[2][3] = "Test Tag"
    window.model._data[3][5] = "Test textQuery"

    window.save_csv(True)

    # check saved file for edits
    with open(some_test_save_path) as test_csvfile:
        reader = csv.reader(test_csvfile)
        for rownum, row in enumerate(reader):
            if rownum == 1:
                assert row[4] == "Test Comment"
            elif rownum == 2:
                assert row[3] == "Test Tag"
            elif rownum == 3:
                assert row[5] == "Test textQuery"



# -----------------
# Test Final Checks
# -----------------

# Test final checks before processing

# No data popup

def test_run_final_checks_no_data(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_no_data = str(Path(__file__).parent.joinpath('Tests/Test - Invalid - Only Headers, No Data.csv'))
    window.open_file(testing=True, test_path=some_test_path_no_data)

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Table empty"
    assert window.popup_dialog.text() == "No rows to process"
    assert window.csv_filepath == some_test_path_no_data
    assert window.instructions.text() == updated_instructions


# incorrect headers popup - missing letter

def test_run_final_checks_bad_headers_missing_letter(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    window.model._data[0][0] = "Titl"

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check Headers"
    assert window.popup_dialog.text() == "Headers should contain Title, textQuery, Address, and Place ID."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# incorrect headers popup - extra letter

def test_run_final_checks_bad_headers_extra_letter(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    window.model._data[0][0] = "Titlee"

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check Headers"
    assert window.popup_dialog.text() == "Headers should contain Title, textQuery, Address, and Place ID."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# test popup for timezone checkbox if regular hours is checked

def test_run_final_checks_timezone_regular(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    regular_hours_checkbox = None
    time_zone_checkbox = None

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Regular Hours":
            regular_hours_checkbox = checkbox
        elif checkbox.text() == "Time Zone":
            time_zone_checkbox = checkbox

    assert regular_hours_checkbox is not None
    assert time_zone_checkbox is not None

    regular_hours_checkbox.setChecked(True)
    time_zone_checkbox.setChecked(False)

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Time Zone Required"
    assert window.popup_dialog.text() == "When 'Regular Hours' or 'Current Hours' is selected, 'Time Zone' must also be selected. Please select 'Time Zone'."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# test popup for timezone checkbox if current hours is checked

def test_run_final_checks_timezone_current(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    current_hours_checkbox = None
    time_zone_checkbox = None

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Current Hours":
            current_hours_checkbox = checkbox
        elif checkbox.text() == "Time Zone":
            time_zone_checkbox = checkbox

    assert current_hours_checkbox is not None
    assert time_zone_checkbox is not None

    current_hours_checkbox.setChecked(True)
    time_zone_checkbox.setChecked(False)

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Time Zone Required"
    assert window.popup_dialog.text() == "When 'Regular Hours' or 'Current Hours' is selected, 'Time Zone' must also be selected. Please select 'Time Zone'."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# test popup for missing .env file

def test_run_final_checks_missing_env(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)
    
    env_in_original_folder = Path(__file__).with_name('.env')
    env_in_test_folder = Path(__file__).parent.joinpath('Tests/.env')

    env_file_exists = env_in_original_folder.is_file()      # check if .env file exists

    if env_file_exists:
        env_in_original_folder.move(env_in_test_folder)     # move env folder 

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check .env file"
    assert window.popup_dialog.text() == "Check that a .env file exists in this script's directory. Also check that the gmaps_api key exists in the .env file. See .env.example for an example.<br><br>You can get an API key from the <a href=\"https://console.cloud.google.com/apis/credentials\">Google Cloud console</a>."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions

    if env_file_exists:
        env_in_test_folder.move(env_in_original_folder)     # move env file back


# test popup for missing key in .env file

def test_run_final_checks_env_key_missing(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)
    
    env_in_original_folder = Path(__file__).with_name('.env')
    assert env_in_original_folder.is_file()

    load_dotenv(override=True)
    current_key = os.getenv("gmaps_api")                                                # save current key to put back later
    assert current_key is not None and len(current_key) == 39                           # https://stackoverflow.com/questions/70204768/why-google-map-api-key-have-39-chars

    unset_key(env_in_original_folder, "gmaps_api")
    load_dotenv(override=True)

    window.run_final_checks_before_processing(True)

    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check .env file"
    assert window.popup_dialog.text() == "Check that a .env file exists in this script's directory. Also check that the gmaps_api key exists in the .env file. See .env.example for an example.<br><br>You can get an API key from the <a href=\"https://console.cloud.google.com/apis/credentials\">Google Cloud console</a>."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions

    set_key(env_in_original_folder, "gmaps_api", current_key, quote_mode="never")       # resolved key encapsulated in quotes using quote_mode: https://stackoverflow.com/questions/73894323/how-to-update-a-int-value-on-a-env-file-using-python


# test popup for no fields checked (Google API requires at least 1 field checked)

def test_run_final_checks_no_fields_checked(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    window.run_final_checks_before_processing(True)
    
    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check Fields"
    assert window.popup_dialog.text() == "Please select at least one field in the checkboxes on the left sidebar."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# test popup for invalid width

def test_run_final_checks_invalid_width(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Place ID":
            place_id_checkbox = checkbox
        elif checkbox.text() == "Photos":
            photos_checkbox = checkbox

    assert place_id_checkbox is not None
    assert photos_checkbox is not None

    photos_checkbox.setChecked(True)
    window.photo_sizer_width.setText("something")

    window.run_final_checks_before_processing(True)
    
    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check Width/Height"
    assert window.popup_dialog.text() == "Please ensure that the width and height are positive integers."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# test popup for invalid height

def test_run_final_checks_invalid_height(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Place ID":
            place_id_checkbox = checkbox
        elif checkbox.text() == "Photos":
            photos_checkbox = checkbox

    assert place_id_checkbox is not None
    assert photos_checkbox is not None

    photos_checkbox.setChecked(True)
    window.photo_sizer_height.setText("two")

    window.run_final_checks_before_processing(True)
    
    assert window.popup_dialog is not None
    assert isinstance(window.popup_dialog, QMessageBox)
    assert window.popup_dialog.windowTitle() == "Check Width/Height"
    assert window.popup_dialog.text() == "Please ensure that the width and height are positive integers."
    assert window.csv_filepath == some_test_path_3
    assert window.instructions.text() == updated_instructions


# -------------------
# Test Successful Run
# -------------------

# Test if HTML file was created

def test_successful_run(qtbot):
    window = MainWindow()
    window.show()
    qtbot.addWidget(window)

    some_test_path_3 = str(Path(__file__).parent.joinpath('Tests/Test - Valid - 3 Places.csv'))
    window.open_file(testing=True, test_path=some_test_path_3)

    test_filepath = Path(__file__).parent.joinpath('Tests/Test File.html')
    test_filename = "Test File"

    for checkbox in window.findChildren(QCheckBox):
        if checkbox.text() == "Place ID":
            place_id_checkbox = checkbox
        elif checkbox.text() == "Photos":
            photos_checkbox = checkbox

    assert place_id_checkbox is not None
    assert photos_checkbox is not None

    place_id_checkbox.setChecked(True)
    photos_checkbox.setChecked(True)

    window.run_process(True, str(test_filepath), test_filename)

    assert test_filepath.is_file()
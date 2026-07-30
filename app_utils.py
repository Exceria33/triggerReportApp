"""
-------------------------------------------------------------------------
app_utils.py grants helper functions that performs:

    Logging:
        Client run event data (saved as: Client_log.json)
        Total run event data (saved as: Totals_log.json)
        Errors (saved as: Error_log.json)

    Colored printing

    User Input Coloring and Verification

    Returns a given date, formatted and divided up

    Returns the saving path for reports per given date

=========================================================================
"""

import app_utils

import os
from datetime import datetime
import json
import traceback

# Text colors:
RED_TEXT_COLOR = "\033[31m"
GREEN_TEXT_COLOR = "\033[32m"
YELLOW_TEXT_COLOR = "\033[33m"
BLUE_TEXT_COLOR = "\033[34m"
MAGENTA_TEXT_COLOR = "\033[35m"
RESET_TEXT_COLOR = "\033[0m"


# Writes a client log for newly recorded information as well as any errors:
def write_log(data, log_type):

    if log_type == "clients":
        log_json = "Clients_log.json"

    elif log_type == "errors":
        log_json = "Errors_log.json"

    try:
        if not os.path.exists(log_json):
            log_file = {"log_entries": {}}
        else:
            with open(log_json, "r") as f:
                log_file = json.load(f)

                entries = log_file["log_entries"]
                next_num = max([int(k.split("_")[1]) for k in entries.keys()], default=0) + 1
                next_entry = f"entry_{next_num}"

                entries[next_entry] = {
                    "timestamp": datetime.now().isoformat(),
                    log_type: data,
                }

        tmp_file = log_json + ".tmp"

        with open(tmp_file, "w") as fw:
            json.dump(log_file, fw, indent=4, default=str)

        os.replace(tmp_file, log_json)

    except Exception as e:
        app_utils.print_red(f"Log File Error: ")
        traceback.print_exc()


# Writes a log for all of the new information recorded as the totals
def write_final_log(process_date, entry_data):
    try:

        totals_file = "Totals_log.json"

        if not os.path.exists(totals_file):
            totals_log_file = {"log_entries": {}}
            totals_log_entries = totals_log_file["log_entries"]
        else:
            with open(totals_file, "r") as lf:
                totals_log_file = json.load(lf)
                totals_log_entries = totals_log_file["log_entries"]

        # Setting up the current users entry:
        current_entry = f"entry_{str(process_date)}"

        # Records the first clients data for entry date
        if not current_entry in totals_log_entries.keys():
            totals_log_entries[current_entry] = entry_data
            updated_entry_data = entry_data

        # If records already exist for specified date add next client records to it:
        else:
            entry = entry_data["Date's Total Entries"]
            client_rows = entry["rows_read"]
            client_inserts = entry["rows_inserted"]
            client_duplicates = entry["duplicates"]
            client_row_errors = entry["errors"]

            dates_totals = totals_log_entries[current_entry]["Date's Total Entries"]
            updated_rows_read = dates_totals["rows_read"] + client_rows
            updated_rows_insert = dates_totals["rows_inserted"] + client_inserts
            updated_rows_duplicate = dates_totals["duplicates"] + client_duplicates
            updated_rows_errors = dates_totals["errors"] + client_row_errors

            updated_entry_data = {
                "timestamp": datetime.now().isoformat(),
                "Date's Total Entries": {
                    "report_date": process_date,
                    "rows_read": updated_rows_read,
                    "rows_inserted": updated_rows_insert,
                    "duplicates": updated_rows_duplicate,
                    "errors": updated_rows_errors,
                },
            }

            totals_log_entries[current_entry] = updated_entry_data

        tmp_totals_file = totals_file + ".tmp"

        with open(tmp_totals_file, "w") as fw:
            json.dump(totals_log_file, fw, indent=4, default=str)

        os.replace(tmp_totals_file, totals_file)

        return updated_entry_data

    except Exception:
        app_utils.print_red(f"Failed Total Log:")
        traceback.print_exc()


def print_green(text):
    print(f"{GREEN_TEXT_COLOR}{text}{RESET_TEXT_COLOR}\n")


def print_red(text):
    print(f"{RED_TEXT_COLOR}{text}{RESET_TEXT_COLOR}\n")


def print_yellow(text):
    print(f"{YELLOW_TEXT_COLOR}{text}{RESET_TEXT_COLOR}\n")


def print_blue(text):
    print(f"{BLUE_TEXT_COLOR}{text}{RESET_TEXT_COLOR}\n")


def print_magenta(text):
    print(f"{MAGENTA_TEXT_COLOR}{text}{RESET_TEXT_COLOR}\n")


# with given list of colors and list of texts, prints out a string-line multi colored
def print_custom_color(colors, texts):

    print_string = ""
    color_dict = {
        "RED": RED_TEXT_COLOR,
        "GREEN": GREEN_TEXT_COLOR,
        "YELLOW": YELLOW_TEXT_COLOR,
        "BLUE": BLUE_TEXT_COLOR,
        "MAGENTA": MAGENTA_TEXT_COLOR,
    }

    for color, text in zip(colors, texts):
        if color.upper() in color_dict.keys():
            print_string += f"{color_dict[color]}{text} "
    print_string += f"{RESET_TEXT_COLOR}"

    print(print_string)


# Get Input from the user and validates it by its type
def user_input(validation, text):
    current_input = input(f"{YELLOW_TEXT_COLOR}{text}{MAGENTA_TEXT_COLOR}\n")
    print(f"{RESET_TEXT_COLOR}")

    if validation == str:
        if current_input.lower() not in ["y", "n"]:
            print_red("Invalid Input...")
            return user_input(validation, text)

    else:
        try:
            input_to_int = int(current_input)
            if input_to_int < 1 or input_to_int > 14:
                print_red("Invalid Number Choose between 1 - 14...")
                return user_input(validation, text)

        except Exception:
            print_red("Please enter a number... ")
            return user_input(validation, text)

    return current_input


def get_date_formatted(date):
    date_formatted = datetime.strptime(date, "%Y-%m-%d")
    date_day = date_formatted.strftime("%d")
    date_month = date_formatted.strftime("%B")
    date_year = date_formatted.strftime("%Y")

    return date_formatted, date_day, date_month, date_year


def get_report_save_path(process_date):
    date_formatted, date_day, date_month, date_year = app_utils.get_date_formatted(process_date)

    if not os.path.exists("Reports"):
        os.mkdir("Reports")

    month_report_path = os.path.join("Reports", f"{date_month}_{date_year}")

    if not os.path.exists(month_report_path):
        os.mkdir(month_report_path)

    report_filename = f"Trigger_Report_{date_day}.xlsx"
    report_filepath = os.path.join(month_report_path, report_filename)
    if os.path.exists(report_filepath):
        verify_file_overwrite = app_utils.user_input(
            str,
            f"File: {report_filename} already exists. \nPress ( y ) to overwrite, or ( n ) to skip/abort.",
        )

        if verify_file_overwrite.lower() != "y":
            return None

        os.remove(report_filepath)

    return report_filepath

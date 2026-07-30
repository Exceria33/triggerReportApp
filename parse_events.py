"""
-------------------------------------------------------------------------
parse_events.py performs tasks as:

    filters event entries (only using row[3] Camera Entries)
    identifies data points
    converting those data points
    starts the recording of events to the database
    starts the logging for clients, errors on occurrence and total at end

=========================================================================
"""

import app_utils
import db_utils

from datetime import datetime
from openpyxl import load_workbook
import traceback

RESPONSES_DIR = "Responses"


# Separates the date and time from single entry containing both
def split_datetime_str(value):
    if not value:
        return None, None

    dt = datetime.strptime(value.strip(), "%d/%m/%Y %H:%M:%S")
    return dt.date(), dt.time()


# Some cameras "input1" are 101 instead of 1, converting for consistency
def normalize_camera_input(val):

    try:
        val = val.replace("'", "")
        num = int(str(val).strip())
        if num > 100:
            num = num % 100

        return num

    except Exception:
        traceback.print_exc()
        return None


# Collects events from spreadsheet for client and records it to a database
def process_client_for_date(conn, process_date, client_data_path, client_name):

    client_cursor = conn.cursor()

    # data points for the final log
    total_rows = 0
    total_inserts = 0
    total_duplicates = 0
    total_row_errors = 0

    try:

        # data points for the client log
        client_rows = 0
        client_inserts = 0
        client_duplicates = 0
        client_row_errors = 0

        wb = load_workbook(client_data_path)
        ws = wb.active

        for row in ws.iter_rows(min_row=2, values_only=True):
            total_rows += 1
            client_rows += 1

            # Event ID 3 are the camera trigger events other information is not needed here
            if str(row[3]).strip() != "1":
                continue

            sa_date, sa_time = split_datetime_str(row[28])
            server_date, server_time = split_datetime_str(row[2])

            input1 = normalize_camera_input(row[9])

            # update the current rows event entry to database
            try:
                event_items = [
                    str(sa_date),
                    str(sa_time),
                    row[24],  # Client_Name
                    row[0],  # Event_ID
                    row[5],  # Details
                    row[6],  # AI_Tag
                    row[7],  # AI_Sub_Tag
                    input1,
                    str(server_date),
                    str(server_time),
                ]

                db_utils.record_event(client_cursor, event_items)

                if client_cursor.rowcount == 1:
                    total_inserts += 1
                    client_inserts += 1

                else:
                    total_duplicates += 1
                    client_duplicates += 1

            except Exception as row_ex:
                app_utils.print_red(f"Record Trigger parse Failed: \n{row_ex}")
                traceback.print_exc()
                total_row_errors += 1
                client_row_errors += 1
                app_utils.write_log(
                    {
                        "report_date": process_date,
                        "error": str(row_ex),
                        "event_id": row[0],
                        "client_file": client_name,
                    },
                    "errors",
                )

                continue

        conn.commit()

        client_log_data = {
            "report_date": process_date,
            "rows_read": client_rows,
            "rows_inserted": client_inserts,
            "duplicates": client_duplicates,
            "errors": client_row_errors,
        }
        app_utils.write_log(client_log_data, "clients")
        db_utils.mark_client_update_success(client_cursor, process_date, client_name)

    except Exception as db_err:
        conn.rollback()
        app_utils.print_red(f"Processing Client Date Failed: ")
        traceback.print_exc()
        app_utils.write_log(
            {
                "report_date": process_date,
                "error": str(db_err),
                "event_id": row[0],
                "client_file": client_name,
            },
            "errors",
        )

    else:
        entry_for_final_log = {
            "timestamp": datetime.now().isoformat(),
            "Date's Total Entries": client_log_data,
        }

        final_log_results = app_utils.write_final_log(process_date, entry_for_final_log)

        return final_log_results

    finally:
        wb.close()
        client_cursor.close()

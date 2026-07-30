"""
-------------------------------------------------------------------------
master_update.py is the starting point for the application
it's main() start tasks as:

    Generating a list of dates and loops them for:

        getting event entries
        updating the database
        creating report files

    This version must use a predefined date list ranging:
        2026-07-06 - 2026-07-19

=========================================================================
"""

import app_utils
import db_utils
import get_events
import reporting

from datetime import date, timedelta
import traceback

# temp library for screenshots
import time

DATABASE_FILE = "ClientTriggerDB.db"


# Original method for calculating the days based on qty of days
def generate_process_days(days_requested):

    today = date.today()

    # Never process current day
    end_day = today - timedelta(days=1)

    # Oldest day in range
    start_day = end_day - timedelta(days=days_requested - 1)

    process_days = []

    current = start_day
    while current <= end_day:
        process_days.append(current)
        current += timedelta(days=1)

    return process_days


# This replaces date list function above:
def generate_process_days_list():

    reporting_days = 1
    end_day = date.fromisoformat("2026-07-19")

    # Oldest day in range
    start_day = end_day - timedelta(days=reporting_days - 1)

    process_days = []

    current = start_day
    while current <= end_day:
        process_days.append(current)
        current += timedelta(days=1)

    return process_days


# main() generates dates as required and loops them to start the required workflow tasks.
def main():

    try:
        conn, cur = db_utils.get_connection(DATABASE_FILE)

        # User was asked how many days of reporting days to process:
        # number_of_days = app_utils.user_input(int, "Enter number of days: (Max 14 Days)")

        # days_to_process = generate_process_days(number_of_days)
        days_to_process = generate_process_days_list()
        for p_date in days_to_process:

            process_date = str(p_date)
            app_utils.print_green(f" Starting Date: {process_date}")

            if db_utils.is_date_processed(cur, process_date):
                app_utils.print_red(f"<< -- Date already processed — skipping -- >>")
                continue

            try:

                # Data was downloaded with Newman and a collection file
                totals_data = get_events.run_client_tasks(conn, cur, process_date)

                # Mark the current date's run success
                db_utils.mark_date_success(cur, process_date)
                conn.commit()

                if totals_data:
                    app_utils.print_blue(f"""Totals SQL log updated:
                        processed_date: {process_date}
                        total_rows_read: {totals_data["Date's Total Entries"]["rows_read"]}
                        total_rows_inserted: {totals_data["Date's Total Entries"]["rows_inserted"]}
                        total_duplicates: {totals_data["Date's Total Entries"]["duplicates"]}
                        total_errors: {totals_data["Date's Total Entries"]["errors"]}
                        """)

                app_utils.print_green(
                    "\nCompleted Download and Database Update successfully\n==================================================="
                )

            except Exception:
                conn.rollback()
                app_utils.print_red("Failed Download & Database Update:")
                traceback.print_exc()

            else:
                app_utils.print_green(f"\n<< -- Processing Report for {process_date} -- >>")
                reporting.run_reports_main(cur, process_date)
    except Exception:
        conn.rollback()
        app_utils.print_red("Failed Download & Database Update:")
        traceback.print_exc()

    finally:
        cur.close()
        conn.close()


# entry for master_update.py
if __name__ == "__main__":
    main()

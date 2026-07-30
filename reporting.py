"""
-------------------------------------------------------------------------
reporting.py performs tasks as:

    filters event entries (only using row[3] Camera Entries)
    identifies data points
    converting those data points
    starts the recording of events to the database
    starts the logging for clients, errors on occurrence and total at end

=========================================================================
"""

import app_utils
import db_utils
import xl_utils as xl_utils

from datetime import datetime, timedelta
import traceback

report_file = "Master_Report.xlsx"
Summary = "Daily_Summary"

period_list = [
    {
        "type": "Daily",
        "detail": "Daily Summary",
    },
    {
        "type": "Weekly",
        "detail": "Weekly Summary",
    },
    {
        "type": "Monthly",
        "detail": "Monthly Summary",
    },
]

# Header and cell info for each report type:
report_types = [
    {
        "type": "Client",
        "detail": "Total per Client:",
        "column": 1,
        "headers": [
            "Client Name",
            "Triggers Raised",
            "Total Triggers",
        ],
    },
    {
        "type": "Camera",
        "detail": "Total per Camera:",
        "column": 5,
        "headers": [
            "Client Name",
            "Trigger Type - Camera",
            "Triggers Raised",
            "Total Triggers",
        ],
    },
    {
        "type": "Hour",
        "detail": "Total per Hour:",
        "column": 10,
        "headers": [
            "Hours of Day (UK)",
            "Triggers Raised",
            "Total Triggers",
        ],
    },
]


def run_reports_main(cursor, process_date):

    if db_utils.is_date_reported(cursor, process_date):
        app_utils.print_red(f"<< -- Report period already saved on report — skipping -- >>\n")

    report_save_path = app_utils.get_report_save_path(process_date)
    date_formatted = datetime.strptime(process_date, "%Y-%m-%d")

    # User selected to not overwrite file..
    if not report_save_path:
        app_utils.print_red("<< -- Skipping Report -- >>")
        return

    workbook = xl_utils.select_workbook(report_save_path)

    # Setup Summary Sheets:
    for period in period_list:
        ws = xl_utils.get_sheet(workbook, period["type"])

        # Reporting Period Header cell:
        period_header_cell = ws.cell(row=1, column=1, value=period["type"] + ":")
        period_header_cell.border = xl_utils.THICK_BORDER
        period_header_cell.font = xl_utils.BOLD_HEADER_FONT

        if period == period_list[0]:
            period_type = "Daily"
            where_condition_string = f"WHERE server_date BETWEEN '{str(date_formatted.date())}' AND '{str(date_formatted.date())}'"

        elif period == period_list[1]:
            period_type = "Weekly"
            where_condition_string = f"WHERE server_date BETWEEN '{str(date_formatted.date() - timedelta(days=7))}' AND '{str(date_formatted.date())}'"

        elif period == period_list[2]:
            period_type = "Monthly"
            where_condition_string = f"WHERE server_date BETWEEN '{str(date_formatted.date() - timedelta(days=30))}' AND '{str(date_formatted.date())}'"
            # choosing 30 days as a fixed period for consistency in reports

        for report in report_types:
            try:
                report_type = report["type"]

                if report == report_types[0]:
                    report_data = db_utils.fetch_total_client_triggers(
                        cursor, where_condition_string
                    )

                elif report == report_types[1]:
                    report_data = db_utils.fetch_total_camera_triggers(
                        cursor, where_condition_string
                    )

                elif report == report_types[2]:
                    report_data = db_utils.fetch_total_hourly_triggers(
                        cursor, where_condition_string
                    )

            except Exception:
                traceback.print_exc()

            app_utils.print_custom_color(
                [
                    "YELLOW",
                    "MAGENTA",
                    "YELLOW",
                    "MAGENTA",
                    "YELLOW",
                ],
                [
                    f"<< -- Getting",
                    f"{period_type}",
                    "Totals per",
                    f"{report_type}",
                    f"Report Details -- >>\n",
                ],
            )

            # Report Type Header:
            report_type_header = ws.cell(
                row=2,
                column=report["column"],
                value=report["detail"],
            )
            report_type_header.border = xl_utils.THICK_BORDER
            report_type_header.font = xl_utils.BOLD_SUB_HEADER_FONT

            # Date Header and Value cells:
            date_header = ws.cell(row=4, column=report["column"], value="Date: ")
            date_cell = ws.cell(row=4, column=report["column"] + 1, value=process_date)
            date_header.border = xl_utils.THICK_BORDER_LEFT_CELL
            date_cell.border = xl_utils.THICK_BORDER_RIGHT_CELL

            headers_size = len(report["headers"])
            for i in range(headers_size):
                header_cell = ws.cell(
                    row=5,
                    column=report["column"] + i,
                    value=report["headers"][i],
                )
                if i == 0:
                    header_cell.border = xl_utils.THICK_BORDER_LEFT_CELL
                elif i > 0 and i < headers_size - 1:
                    header_cell.border = xl_utils.THICK_BORDER_MIDDLE_H_CELL
                elif i == headers_size - 1:
                    header_cell.border = xl_utils.THICK_BORDER_RIGHT_CELL

            data_start_row = 6

            for row_index in range(len(report_data)):
                for col_index in range(len(report_data[row_index])):

                    cell_value = report_data[row_index][col_index]

                    write_cell = ws.cell(
                        row=data_start_row + row_index,
                        column=report["column"] + col_index,
                        value=cell_value,
                    )
                    write_cell.border = xl_utils.THIN_BORDER

    xl_utils.adjust_column_width(workbook)
    workbook.save(report_save_path)

    db_utils.mark_report_success(cursor, process_date)

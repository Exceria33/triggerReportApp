"""
-------------------------------------------------------------------------
xl_utils.py assists with openpyxl / xlsx workloads:

    holding cell style variables
    selecting / creating workbooks
    selecting / creating worksheets in workbook
    adjusting column widths

=========================================================================
"""

import os
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Border, Side

# Cell formatting / Bordering / Coloring:
BOLD_FONT = Font(bold=True)
BOLD_HEADER_FONT = Font(bold=True, size=20)
BOLD_SUB_HEADER_FONT = Font(bold=True, size=14)

# Thin border for single cell
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
# Thick border for single cell
THICK_BORDER = Border(
    left=Side(style="medium"),
    right=Side(style="medium"),
    top=Side(style="medium"),
    bottom=Side(style="medium"),
)
# Thick border for multiple cells
THICK_BORDER_LEFT_CELL = Border(
    left=Side(style="medium"),
    top=Side(style="medium"),
    bottom=Side(style="medium"),
)
THICK_BORDER_RIGHT_CELL = Border(
    right=Side(style="medium"),
    top=Side(style="medium"),
    bottom=Side(style="medium"),
)
THICK_BORDER_MIDDLE_H_CELL = Border(
    top=Side(style="medium"),
    bottom=Side(style="medium"),
)


def select_workbook(report_filepath):
    if os.path.exists(report_filepath):
        wb = load_workbook(report_filepath)
    else:
        wb = Workbook()
        wb.remove(wb.active)

    return wb


def get_sheet(workbook, sheet_name):
    if sheet_name in workbook.sheetnames:
        ws = workbook[sheet_name]
    else:
        ws = workbook.create_sheet(sheet_name)

    return ws


def adjust_column_width(wb):
    for sheet_names in wb.sheetnames:
        ws = wb[sheet_names]
        dimensions = {}

        for row in ws.iter_rows(min_row=0, max_row=ws.max_row, min_col=0, max_col=ws.max_column):
            for cell in row:

                if cell.value:
                    font_headroom = 2

                    if int(cell.font.sz) > 11:
                        font_headroom = int(cell.font.sz) / 2

                    if cell.column in dimensions.keys():
                        if len(str(cell.value)) > dimensions[cell.column]:
                            dimensions[cell.column] = max(
                                dimensions.get(cell.column, 0),
                                (int(len(str(cell.value))) * 0.85) + font_headroom,
                            )

                    else:
                        dimensions[cell.column] = max(
                            dimensions.get(cell.column, 0),
                            (int(len(str(cell.value))) * 0.85) + font_headroom,
                        )
        for column, value in dimensions.items():
            ws.column_dimensions[get_column_letter(column)].width = value + 1

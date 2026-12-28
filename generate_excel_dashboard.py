import csv
from pathlib import Path
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.worksheet.table import Table, TableStyleInfo

BASE_DIR = Path(__file__).parent
REPORT_DIR = BASE_DIR / "reports"
OUTPUT_FILE = REPORT_DIR / "sap_product_coordination_dashboard.xlsx"


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def add_data_sheet(workbook, title, headers, rows):
    sheet = workbook.create_sheet(title)
    sheet.append(headers)

    for row in rows:
        sheet.append(row)

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center")

    for column in sheet.columns:
        max_length = max(
            len(str(cell.value or "")) for cell in column
        )
        sheet.column_dimensions[column[0].column_letter].width = min(
            max(max_length + 3, 14), 40
        )

    if sheet.max_row > 1:
        table = Table(
            displayName="Table" + str(len(workbook.sheetnames)),
            ref=sheet.dimensions
        )
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showRowStripes=True,
            showColumnStripes=False
        )
        sheet.add_table(table)

    return sheet


def add_status_chart(sheet, title, data, anchor):
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = title
    chart.y_axis.title = "Number of Records"
    chart.x_axis.title = "Status"
    chart.height = 7
    chart.width = 12

    data_ref = Reference(
        sheet,
        min_col=2,
        min_row=data,
        max_row=data + 2
    )
    categories = Reference(
        sheet,
        min_col=1,
        min_row=data + 1,
        max_row=data + 2
    )

    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(categories)
    sheet.add_chart(chart, anchor)


def main():
    REPORT_DIR.mkdir(exist_ok=True)

    products = read_csv(BASE_DIR / "product_master.csv")
    approvals = read_csv(BASE_DIR / "approval_workflow.csv")
    npi_requests = read_csv(BASE_DIR / "npi_requests.csv")

    product_summary = read_csv(
        REPORT_DIR / "product_master_summary.csv"
    )
    pending_approvals = read_csv(
        REPORT_DIR / "pending_approvals_report.csv"
    )
    npi_report = read_csv(
        REPORT_DIR / "npi_status_report.csv"
    )

    workbook = Workbook()
    dashboard = workbook.active
    dashboard.title = "Dashboard"

    dashboard["A1"] = "SAP PRODUCT COORDINATION DASHBOARD"
    dashboard["A1"].font = Font(
        bold=True, size=18, color="FFFFFF"
    )
    dashboard["A1"].fill = PatternFill(
        "solid", fgColor="17365D"
    )
    dashboard.merge_cells("A1:F1")

    dashboard["A3"] = "KEY PERFORMANCE INDICATORS"
    dashboard["A3"].font = Font(bold=True, size=13)

    metrics = [
        ("Total Products", len(products)),
        ("Total Approval Requests", len(approvals)),
        ("Pending Approvals", len(pending_approvals)),
        ("Total NPI Requests", len(npi_requests)),
        (
            "Approved NPI Requests",
            sum(
                1 for item in npi_requests
                if item["Approval_Status"] == "Approved"
            )
        ),
        (
            "Rejected NPI Requests",
            sum(
                1 for item in npi_requests
                if item["Approval_Status"] == "Rejected"
            )
        )
    ]

    dashboard.append([])
    dashboard.append(["Metric", "Value"])

    for metric, value in metrics:
        dashboard.append([metric, value])

    for cell in dashboard[5]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")

    for row in dashboard.iter_rows(min_row=6, max_row=11):
        row[0].font = Font(bold=True)

    dashboard["D3"] = "NPI APPROVAL STATUS"
    dashboard["D3"].font = Font(bold=True, size=13)
    dashboard["D4"] = "Status"
    dashboard["E4"] = "Count"

    npi_counts = Counter(
        item["Approval_Status"] for item in npi_requests
    )

    for row_num, status in enumerate(
        ["Pending", "Approved", "Rejected"], start=5
    ):
        dashboard.cell(row_num, 4, status)
        dashboard.cell(row_num, 5, npi_counts.get(status, 0))

    dashboard["D10"] = "APPROVAL WORKFLOW STATUS"
    dashboard["D10"].font = Font(bold=True, size=13)
    dashboard["D11"] = "Status"
    dashboard["E11"] = "Count"

    approval_counts = Counter(
        item["Approval_Status"] for item in approvals
    )

    for row_num, status in enumerate(
        ["Pending", "Approved", "Rejected"], start=12
    ):
        dashboard.cell(row_num, 4, status)
        dashboard.cell(row_num, 5, approval_counts.get(status, 0))

    for cell in ["D4", "E4", "D11", "E11"]:
        dashboard[cell].font = Font(bold=True, color="FFFFFF")
        dashboard[cell].fill = PatternFill(
            "solid", fgColor="1F4E78"
        )

    add_status_chart(
        dashboard, "NPI Approval Status", 4, "A14"
    )

    add_status_chart(
        dashboard, "Approval Workflow Status", 11, "H14"
    )

    dashboard.column_dimensions["A"].width = 30
    dashboard.column_dimensions["B"].width = 18
    dashboard.column_dimensions["D"].width = 28
    dashboard.column_dimensions["E"].width = 15

    add_data_sheet(
        workbook,
        "Product Master Summary",
        list(product_summary[0].keys()) if product_summary else [],
        [list(row.values()) for row in product_summary]
    )

    add_data_sheet(
        workbook,
        "Pending Approvals",
        list(pending_approvals[0].keys())
        if pending_approvals else
        [
            "Approval_ID", "Request_Type", "Request_ID",
            "Approval_Level", "Assigned_To",
            "Approval_Status", "Comments"
        ],
        [list(row.values()) for row in pending_approvals]
    )

    add_data_sheet(
        workbook,
        "NPI Status",
        list(npi_report[0].keys()) if npi_report else [],
        [list(row.values()) for row in npi_report]
    )

    add_data_sheet(
        workbook,
        "Approval Workflow",
        list(approvals[0].keys()) if approvals else [],
        [list(row.values()) for row in approvals]
    )

    add_data_sheet(
        workbook,
        "Product Master",
        list(products[0].keys()) if products else [],
        [list(row.values()) for row in products]
    )

    workbook.save(OUTPUT_FILE)
    print(f"Excel dashboard generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

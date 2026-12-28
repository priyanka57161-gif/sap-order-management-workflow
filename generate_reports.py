
import csv
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).parent
REPORT_DIR = BASE_DIR / "reports"


def read_csv(filename):
    file_path = BASE_DIR / filename

    with open(file_path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_report(filename, headers, rows):
    REPORT_DIR.mkdir(exist_ok=True)
    file_path = REPORT_DIR / filename

    with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"Report generated: {file_path.name}")


def generate_product_master_summary():
    products = read_csv("product_master.csv")

    print("\n--- PRODUCT MASTER SUMMARY ---")

    plant_counts = Counter(
        product["Plant_ID"] for product in products
    )

    material_counts = Counter(
        product["Material_Type"] for product in products
    )

    status_counts = Counter(
        product["Product_Status"] for product in products
    )

    rows = []

    for category, counts in [
        ("Plant", plant_counts),
        ("Material Type", material_counts),
        ("Product Status", status_counts)
    ]:
        for name, count in sorted(counts.items()):
            rows.append([category, name, count])
            print(f"{category}: {name} = {count}")

    write_report(
        "product_master_summary.csv",
        ["Category", "Value", "Product_Count"],
        rows
    )


def generate_pending_approvals_report():
    approvals = read_csv("approval_workflow.csv")

    print("\n--- PENDING APPROVALS REPORT ---")

    pending = [
        approval for approval in approvals
        if approval["Approval_Status"].strip() == "Pending"
    ]

    rows = []

    for approval in pending:
        rows.append([
            approval["Approval_ID"],
            approval["Request_Type"],
            approval["Request_ID"],
            approval["Approval_Level"],
            approval["Assigned_To"],
            approval["Approval_Status"],
            approval["Comments"]
        ])

        print(
            f'{approval["Approval_ID"]}: '
            f'{approval["Request_ID"]} - '
            f'{approval["Assigned_To"]}'
        )

    write_report(
        "pending_approvals_report.csv",
        [
            "Approval_ID", "Request_Type", "Request_ID",
            "Approval_Level", "Assigned_To",
            "Approval_Status", "Comments"
        ],
        rows
    )

    print(f"Total Pending Approvals: {len(pending)}")


def generate_npi_status_report():
    requests = read_csv("npi_requests.csv")

    print("\n--- NPI STATUS REPORT ---")

    rows = []

    for request in requests:
        rows.append([
            request["NPI_Request_ID"],
            request["Product_Name"],
            request["Category"],
            request["Material_Type"],
            request["Plant_ID"],
            request["Target_Launch_Date"],
            request["Approval_Status"],
            request["Current_Stage"]
        ])

        print(
            f'{request["NPI_Request_ID"]}: '
            f'{request["Product_Name"]} - '
            f'{request["Approval_Status"]}'
        )

    write_report(
        "npi_status_report.csv",
        [
            "NPI_Request_ID", "Product_Name", "Category",
            "Material_Type", "Plant_ID", "Target_Launch_Date",
            "Approval_Status", "Current_Stage"
        ],
        rows
    )

    status_counts = Counter(
        request["Approval_Status"] for request in requests
    )

    print("\nNPI Status Summary:")
    for status, count in sorted(status_counts.items()):
        print(f"{status}: {count}")


def generate_all_reports():
    print("\n===================================")
    print(" SAP PRODUCT COORDINATION REPORTS")
    print("===================================")

    generate_product_master_summary()
    generate_pending_approvals_report()
    generate_npi_status_report()

    print("\nAll reports generated successfully.")
    print(f"Report Location: {REPORT_DIR}")


if __name__ == "__main__":
    generate_all_reports()

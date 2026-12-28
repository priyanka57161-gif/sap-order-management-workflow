import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent


def read_csv(filename):
    file_path = BASE_DIR / filename

    with open(file_path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def parse_date(value):
    return datetime.strptime(value.strip(), "%Y-%m-%d")


def validate_product_master():
    products = read_csv("product_master.csv")
    print("\n--- PRODUCT MASTER VALIDATION ---")

    required_fields = [
        "Product_ID", "Product_Name", "Category", "Unit",
        "Material_Type", "Plant_ID", "Product_Status",
        "Creation_Date", "Effective_Date"
    ]

    valid_units = {"EA", "MTR", "KG", "L", "BOX"}
    valid_statuses = {"Active", "Inactive", "Blocked"}
    valid_material_types = {
        "Raw Material", "Finished Product",
        "Semi-Finished Product", "Service"
    }

    product_ids = set()
    errors = 0

    for row_number, product in enumerate(products, start=2):
        row_errors = []

        for field in required_fields:
            if not product.get(field, "").strip():
                row_errors.append(f"Missing {field}")

        product_id = product.get("Product_ID", "").strip()

        if product_id in product_ids:
            row_errors.append("Duplicate Product ID")
        elif product_id:
            product_ids.add(product_id)

        unit = product.get("Unit", "").strip()
        if unit and unit not in valid_units:
            row_errors.append("Invalid Unit")

        status = product.get("Product_Status", "").strip()
        if status and status not in valid_statuses:
            row_errors.append("Invalid Product Status")

        material = product.get("Material_Type", "").strip()
        if material and material not in valid_material_types:
            row_errors.append("Invalid Material Type")

        try:
            created = parse_date(product.get("Creation_Date", ""))
            effective = parse_date(product.get("Effective_Date", ""))

            if effective < created:
                row_errors.append("Effective Date before Creation Date")
        except ValueError:
            row_errors.append("Invalid Date Format")

        if row_errors:
            errors += len(row_errors)
            print(f"Row {row_number} ({product_id}): FAILED")
            for error in row_errors:
                print(f"  - {error}")
        else:
            print(f"Row {row_number} ({product_id}): VALID")

    print(f"Product Master Errors: {errors}")
    print("Product Master Data Quality:",
          "PASSED" if errors == 0 else "FAILED")


def validate_npi_requests():
    requests = read_csv("npi_requests.csv")
    print("\n--- NPI REQUEST VALIDATION ---")

    required_fields = [
        "NPI_Request_ID", "Product_Name", "Category",
        "Material_Type", "Requested_By", "Request_Date",
        "Plant_ID", "Target_Launch_Date",
        "Approval_Status", "Current_Stage"
    ]

    valid_material_types = {
        "Raw Material", "Finished Product",
        "Semi-Finished Product", "Service"
    }
    valid_statuses = {"Pending", "Approved", "Rejected"}
    valid_stages = {
        "Request Review", "R&D Review", "Quality Review",
        "Regulatory Review", "Approved", "Rejected"
    }

    request_ids = set()
    errors = 0

    for row_number, request in enumerate(requests, start=2):
        row_errors = []

        for field in required_fields:
            if not request.get(field, "").strip():
                row_errors.append(f"Missing {field}")

        request_id = request.get("NPI_Request_ID", "").strip()

        if request_id in request_ids:
            row_errors.append("Duplicate NPI Request ID")
        elif request_id:
            request_ids.add(request_id)

        material = request.get("Material_Type", "").strip()
        if material and material not in valid_material_types:
            row_errors.append("Invalid Material Type")

        status = request.get("Approval_Status", "").strip()
        if status and status not in valid_statuses:
            row_errors.append("Invalid Approval Status")

        stage = request.get("Current_Stage", "").strip()
        if stage and stage not in valid_stages:
            row_errors.append("Invalid Current Stage")

        try:
            requested = parse_date(request.get("Request_Date", ""))
            launch = parse_date(request.get("Target_Launch_Date", ""))

            if launch < requested:
                row_errors.append("Launch Date before Request Date")
        except ValueError:
            row_errors.append("Invalid Date Format")

        if row_errors:
            errors += len(row_errors)
            print(f"Row {row_number} ({request_id}): FAILED")
            for error in row_errors:
                print(f"  - {error}")
        else:
            print(f"Row {row_number} ({request_id}): VALID")

    print(f"NPI Validation Errors: {errors}")
    print("NPI Data Quality:",
          "PASSED" if errors == 0 else "FAILED")


def validate_product_changes():
    changes = read_csv("product_change_requests.csv")
    products = read_csv("product_master.csv")

    print("\n--- PRODUCT CHANGE MANAGEMENT VALIDATION ---")

    required_fields = [
        "Change_Request_ID", "Product_ID", "Change_Type",
        "Change_Description", "Requested_By", "Request_Date",
        "Approval_Status", "Effective_Date"
    ]

    valid_change_types = {
        "Specification Update", "Description Change",
        "Material Change", "Plant Change"
    }
    valid_statuses = {"Pending", "Approved", "Rejected"}

    product_ids = {
        product["Product_ID"].strip()
        for product in products
    }

    change_ids = set()
    errors = 0

    for row_number, change in enumerate(changes, start=2):
        row_errors = []

        for field in required_fields:
            if not change.get(field, "").strip():
                row_errors.append(f"Missing {field}")

        change_id = change.get("Change_Request_ID", "").strip()
        product_id = change.get("Product_ID", "").strip()

        if change_id in change_ids:
            row_errors.append("Duplicate Change Request ID")
        elif change_id:
            change_ids.add(change_id)

        if product_id and product_id not in product_ids:
            row_errors.append("Unknown Product ID")

        change_type = change.get("Change_Type", "").strip()
        if change_type and change_type not in valid_change_types:
            row_errors.append("Invalid Change Type")

        status = change.get("Approval_Status", "").strip()
        if status and status not in valid_statuses:
            row_errors.append("Invalid Approval Status")

        approved_by = change.get("Approved_By", "").strip()
        if status == "Approved" and not approved_by:
            row_errors.append("Approved By is required")

        try:
            requested = parse_date(change.get("Request_Date", ""))
            effective = parse_date(change.get("Effective_Date", ""))

            if effective < requested:
                row_errors.append("Effective Date before Request Date")
        except ValueError:
            row_errors.append("Invalid Date Format")

        if row_errors:
            errors += len(row_errors)
            print(f"Row {row_number} ({change_id}): FAILED")
            for error in row_errors:
                print(f"  - {error}")
        else:
            print(f"Row {row_number} ({change_id}): VALID")

    print(f"Product Change Errors: {errors}")
    print("Product Change Data Quality:",
          "PASSED" if errors == 0 else "FAILED")


def validate_approval_workflow():
    approvals = read_csv("approval_workflow.csv")
    npi_requests = read_csv("npi_requests.csv")
    product_changes = read_csv("product_change_requests.csv")

    print("\n--- APPROVAL WORKFLOW VALIDATION ---")

    required_fields = [
        "Approval_ID", "Request_Type", "Request_ID",
        "Approval_Level", "Assigned_To", "Approval_Status",
        "Decision_Date", "Comments"
    ]

    valid_types = {"NPI", "Product Change"}
    valid_statuses = {"Pending", "Approved", "Rejected"}

    npi_ids = {
        row["NPI_Request_ID"].strip()
        for row in npi_requests
    }
    change_ids = {
        row["Change_Request_ID"].strip()
        for row in product_changes
    }

    approval_ids = set()
    errors = 0

    for row_number, approval in enumerate(approvals, start=2):
        row_errors = []

        for field in required_fields:
            if not approval.get(field, "").strip():
                if field not in {"Decision_Date", "Comments"}:
                    row_errors.append(f"Missing {field}")

        approval_id = approval.get("Approval_ID", "").strip()
        request_type = approval.get("Request_Type", "").strip()
        request_id = approval.get("Request_ID", "").strip()
        status = approval.get("Approval_Status", "").strip()
        decision_date = approval.get("Decision_Date", "").strip()

        if approval_id in approval_ids:
            row_errors.append("Duplicate Approval ID")
        elif approval_id:
            approval_ids.add(approval_id)

        if request_type not in valid_types:
            row_errors.append("Invalid Request Type")
        elif request_type == "NPI" and request_id not in npi_ids:
            row_errors.append("Unknown NPI Request ID")
        elif request_type == "Product Change" and request_id not in change_ids:
            row_errors.append("Unknown Product Change Request ID")

        if status not in valid_statuses:
            row_errors.append("Invalid Approval Status")

        if status in {"Approved", "Rejected"} and not decision_date:
            row_errors.append("Decision Date required for completed decisions")

        if status == "Pending" and decision_date:
            row_errors.append("Pending approval must not have Decision Date")

        if decision_date:
            try:
                parse_date(decision_date)
            except ValueError:
                row_errors.append("Invalid Decision Date Format")

        if row_errors:
            errors += len(row_errors)
            print(f"Row {row_number} ({approval_id}): FAILED")
            for error in row_errors:
                print(f"  - {error}")
        else:
            print(f"Row {row_number} ({approval_id}): VALID")

    print(f"Approval Workflow Errors: {errors}")
    print("Approval Workflow Data Quality:",
          "PASSED" if errors == 0 else "FAILED")


def validate_p2p():
    purchase_orders = read_csv("purchase_orders.csv")
    goods_receipts = read_csv("goods_receipts.csv")
    supplier_invoices = read_csv("supplier_invoices.csv")

    print("\n--- SAP MM: P2P VALIDATION ---")

    errors = 0

    for po in purchase_orders:
        po_id = po["Purchase_Order_ID"]

        receipt = next(
            (gr for gr in goods_receipts
             if gr["Purchase_Order_ID"] == po_id),
            None
        )

        invoice = next(
            (inv for inv in supplier_invoices
             if inv["Purchase_Order_ID"] == po_id),
            None
        )

        if receipt is None or invoice is None:
            print(f"{po_id}: MISSING RECORD")
            errors += 1
            continue

        supplier_match = invoice["Supplier_ID"] == po["Supplier_ID"]
        product_match = receipt["Product_ID"] == po["Product_ID"]
        quantity_match = (
            int(receipt["Received_Quantity"]) == int(po["Quantity"])
        )
        amount_match = (
            float(invoice["Invoice_Amount"]) == float(po["Total_Amount"])
        )

        if all((supplier_match, product_match, quantity_match, amount_match)):
            print(f"{po_id}: Three-way verification - MATCH")
        else:
            errors += 1
            print(f"{po_id}: VERIFICATION FAILED")
            if not supplier_match:
                print("  - Supplier mismatch")
            if not product_match:
                print("  - Product mismatch")
            if not quantity_match:
                print("  - Quantity mismatch")
            if not amount_match:
                print("  - Invoice amount mismatch")

    print(f"P2P Errors: {errors}")
    print("P2P Data Quality:", "PASSED" if errors == 0 else "FAILED")


def validate_o2c():
    sales_orders = read_csv("sales_orders.csv")
    customer_invoices = read_csv("customer_invoices.csv")
    deliveries = read_csv("delivery_logistics.csv")

    print("\n--- SAP SD: O2C VALIDATION ---")

    errors = 0

    for order in sales_orders:
        order_id = order["Sales_Order_ID"]

        invoice = next(
            (inv for inv in customer_invoices
             if inv["Sales_Order_ID"] == order_id),
            None
        )

        delivery = next(
            (d for d in deliveries
             if d["Sales_Order_ID"] == order_id),
            None
        )

        if invoice is None or delivery is None:
            print(f"{order_id}: MISSING RECORD")
            errors += 1
            continue

        customer_match = (
            invoice["Customer_ID"] == order["Customer_ID"]
            and delivery["Customer_ID"] == order["Customer_ID"]
        )

        amount_match = (
            float(invoice["Invoice_Amount"]) == float(order["Total_Amount"])
        )

        if customer_match and amount_match:
            print(f"{order_id}: Order and invoice - MATCH")
        else:
            errors += 1
            print(f"{order_id}: VERIFICATION FAILED")
            if not customer_match:
                print("  - Customer mismatch")
            if not amount_match:
                print("  - Invoice amount mismatch")

    print(f"O2C Errors: {errors}")
    print("O2C Data Quality:", "PASSED" if errors == 0 else "FAILED")


if __name__ == "__main__":
    validate_product_master()
    validate_npi_requests()
    validate_product_changes()
    validate_approval_workflow()
    validate_p2p()
    validate_o2c()

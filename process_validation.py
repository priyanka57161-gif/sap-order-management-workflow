import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent


def read_csv(filename):
    file_path = BASE_DIR / filename

    with open(file_path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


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

        if product_id:
            if product_id in product_ids:
                row_errors.append("Duplicate Product ID")
            else:
                product_ids.add(product_id)

        unit = product.get("Unit", "").strip()
        if unit and unit not in valid_units:
            row_errors.append("Invalid Unit")

        status = product.get("Product_Status", "").strip()
        if status and status not in valid_statuses:
            row_errors.append("Invalid Product Status")

        material_type = product.get("Material_Type", "").strip()
        if material_type and material_type not in valid_material_types:
            row_errors.append("Invalid Material Type")

        creation_date = product.get("Creation_Date", "").strip()
        effective_date = product.get("Effective_Date", "").strip()

        try:
            created = datetime.strptime(creation_date, "%Y-%m-%d")
            effective = datetime.strptime(effective_date, "%Y-%m-%d")

            if effective < created:
                row_errors.append("Effective Date is before Creation Date")

        except ValueError:
            row_errors.append("Invalid Date Format (use YYYY-MM-DD)")

        if row_errors:
            errors += len(row_errors)
            print(f"Row {row_number} ({product_id}): FAILED")
            for error in row_errors:
                print(f"  - {error}")
        else:
            print(f"Row {row_number} ({product_id}): VALID")

    print("\nProduct Master Summary")
    print(f"Total Products: {len(products)}")
    print(f"Unique Product IDs: {len(product_ids)}")
    print(f"Validation Errors: {errors}")
    print("Product Master Data Quality: " +
          ("PASSED" if errors == 0 else "FAILED"))


def validate_npi_requests():
    requests = read_csv("npi_requests.csv")

    print("\n--- NEW PRODUCT INTRODUCTION (NPI) VALIDATION ---")

    required_fields = [
        "NPI_Request_ID",
        "Product_Name",
        "Category",
        "Material_Type",
        "Requested_By",
        "Request_Date",
        "Plant_ID",
        "Target_Launch_Date",
        "Approval_Status",
        "Current_Stage"
    ]

    valid_material_types = {
        "Raw Material",
        "Finished Product",
        "Semi-Finished Product",
        "Service"
    }

    valid_approval_statuses = {
        "Pending", "Approved", "Rejected"
    }

    valid_stages = {
        "Request Review",
        "R&D Review",
        "Quality Review",
        "Regulatory Review",
        "Approved",
        "Rejected"
    }

    request_ids = set()
    errors = 0

    for row_number, request in enumerate(requests, start=2):
        row_errors = []

        for field in required_fields:
            if not request.get(field, "").strip():
                row_errors.append(f"Missing {field}")

        request_id = request.get("NPI_Request_ID", "").strip()

        if request_id:
            if request_id in request_ids:
                row_errors.append("Duplicate NPI Request ID")
            else:
                request_ids.add(request_id)

        material_type = request.get("Material_Type", "").strip()
        if material_type and material_type not in valid_material_types:
            row_errors.append("Invalid Material Type")

        approval_status = request.get("Approval_Status", "").strip()
        if approval_status and approval_status not in valid_approval_statuses:
            row_errors.append("Invalid Approval Status")

        current_stage = request.get("Current_Stage", "").strip()
        if current_stage and current_stage not in valid_stages:
            row_errors.append("Invalid Current Stage")

        request_date = request.get("Request_Date", "").strip()
        launch_date = request.get("Target_Launch_Date", "").strip()

        try:
            requested = datetime.strptime(request_date, "%Y-%m-%d")
            launch = datetime.strptime(launch_date, "%Y-%m-%d")

            if launch < requested:
                row_errors.append(
                    "Target Launch Date is before Request Date"
                )

        except ValueError:
            row_errors.append("Invalid Date Format (use YYYY-MM-DD)")

        if row_errors:
            errors += len(row_errors)
            print(f"Row {row_number} ({request_id}): FAILED")
            for error in row_errors:
                print(f"  - {error}")
        else:
            print(f"Row {row_number} ({request_id}): VALID")

    print("\nNPI Request Summary")
    print(f"Total NPI Requests: {len(requests)}")
    print(f"Unique NPI Request IDs: {len(request_ids)}")
    print(f"Validation Errors: {errors}")
    print("NPI Data Quality: " +
          ("PASSED" if errors == 0 else "FAILED"))


def validate_p2p():
    purchase_orders = read_csv("purchase_orders.csv")
    goods_receipts = read_csv("goods_receipts.csv")
    supplier_invoices = read_csv("supplier_invoices.csv")

    print("\n--- SAP MM: P2P VALIDATION ---")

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
            print(f"{po_id}: VERIFICATION FAILED")
            if not supplier_match:
                print("  - Supplier mismatch")
            if not product_match:
                print("  - Product mismatch")
            if not quantity_match:
                print("  - Goods receipt quantity mismatch")
            if not amount_match:
                print("  - Invoice amount mismatch")


def validate_o2c():
    sales_orders = read_csv("sales_orders.csv")
    customer_invoices = read_csv("customer_invoices.csv")
    deliveries = read_csv("delivery_logistics.csv")

    print("\n--- SAP SD: O2C VALIDATION ---")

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
            print(f"{order_id}: VERIFICATION FAILED")
            if not customer_match:
                print("  - Customer mismatch")
            if not amount_match:
                print("  - Invoice amount mismatch")


if __name__ == "__main__":
    validate_product_master()
    validate_npi_requests()
    validate_p2p()
    validate_o2c()

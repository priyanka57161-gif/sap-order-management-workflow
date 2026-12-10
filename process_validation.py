import csv
from pathlib import Path

BASE_DIR = Path(__file__).parent


def read_csv(filename):
    with open(BASE_DIR / filename, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def validate_p2p():
    purchase_orders = read_csv("purchase_orders.csv")
    goods_receipts = read_csv("goods_receipts.csv")
    supplier_invoices = read_csv("supplier_invoices.csv")

    print("\n--- SAP MM: P2P VALIDATION ---")

    for po in purchase_orders:
        po_id = po["Purchase_Order_ID"]

        receipt = next(
            (gr for gr in goods_receipts
             if gr["Purchase_Order_ID"] == po_id), None
        )

        invoice = next(
            (inv for inv in supplier_invoices
             if inv["Purchase_Order_ID"] == po_id), None
        )

        if not receipt or not invoice:
            print(f"{po_id}: Missing receipt or invoice")
            continue

        checks = (
            receipt["Supplier_ID"] == po["Supplier_ID"]
            if "Supplier_ID" in receipt else True
        )

        quantity_match = (
            int(receipt["Received_Quantity"]) == int(po["Quantity"])
        )

        amount_match = (
            float(invoice["Invoice_Amount"]) == float(po["Total_Amount"])
        )

        if checks and quantity_match and amount_match:
            print(f"{po_id}: Three-way check - MATCH")
        else:
            print(f"{po_id}: Verification - CHECK REQUIRED")


def validate_o2c():
    sales_orders = read_csv("sales_orders.csv")
    customer_invoices = read_csv("customer_invoices.csv")
    deliveries = read_csv("delivery_logistics.csv")

    print("\n--- SAP SD: O2C VALIDATION ---")

    for order in sales_orders:
        order_id = order["Sales_Order_ID"]

        invoice = next(
            (inv for inv in customer_invoices
             if inv["Sales_Order_ID"] == order_id), None
        )

        delivery = next(
            (d for d in deliveries
             if d["Sales_Order_ID"] == order_id), None
        )

        if not invoice or not delivery:
            print(f"{order_id}: Missing invoice or delivery")
            continue

        amount_match = (
            float(invoice["Invoice_Amount"]) == float(order["Total_Amount"])
        )

        customer_match = (
            invoice["Customer_ID"] == order["Customer_ID"]
        )

        if amount_match and customer_match:
            print(f"{order_id}: Invoice check - MATCH")
        else:
            print(f"{order_id}: Invoice check - MISMATCH")


if __name__ == "__main__":
    validate_p2p()
    validate_o2c()

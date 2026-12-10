import csv
from pathlib import Path

BASE_DIR = Path(__file__).parent


def read_csv(filename):
    file_path = BASE_DIR / filename

    with open(file_path, newline="", encoding="utf-8") as file:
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

        supplier_match = (
            invoice["Supplier_ID"] == po["Supplier_ID"]
        )

        product_match = (
            receipt["Product_ID"] == po["Product_ID"]
        )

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
    validate_p2p()
    validate_o2c()
    

# SAP Order Management & Product Coordination Workflow

A Python-based SAP SD/MM workflow simulation designed to demonstrate order management, product master data validation, New Product Introduction (NPI), product change management, approval tracking, and automated reporting.

## Project Overview

This project simulates key business processes involved in SAP Sales and Distribution (SD) and Materials Management (MM), with additional product coordination capabilities.

It focuses on maintaining accurate product information, tracking approval requests, validating procurement and sales transactions, and generating Excel-based management reports.

Note: This is a workflow simulation built using Python and CSV datasets. It does not connect to or implement an actual SAP ERP system.

## Key Features

1. Product Master Data Management

- Maintain product master records.
- Validate product IDs and required fields.
- Check material types, units, plant IDs, and product status.
- Identify duplicate records and invalid dates.

2. New Product Introduction (NPI)

- Track new product introduction requests.
- Maintain product categories and material types.
- Monitor target launch dates.
- Track approval status and current workflow stage.

3. Product Change Management

- Track product specification updates.
- Manage description, material, and plant changes.
- Validate product references.
- Monitor pending, approved, and rejected changes.

4. Approval Workflow Management

- Track NPI and product change approvals.
- Maintain approval levels and assigned stakeholders.
- Monitor approval decisions and comments.
- Validate approval records and decision dates.

5. Procure-to-Pay (P2P) Validation

- Validate purchase orders.
- Compare goods receipts with purchase orders.
- Verify supplier invoices.
- Identify quantity and amount mismatches.

6. Order-to-Cash (O2C) Validation

- Validate customer sales orders.
- Compare customer invoices.
- Verify delivery and logistics records.
- Identify transaction inconsistencies.

7. Automated Reporting

Generates the following reports:

- Product Master Summary
- Pending Approvals Report
- NPI Status Report

8. Excel Dashboard

Creates an Excel dashboard containing:

- Total Products
- Total Approval Requests
- Pending Approvals
- Total NPI Requests
- Approved and Rejected NPI counts
- Approval workflow status charts
- Detailed supporting worksheets

### Technology Stack

- Python
- CSV Data Processing
- OpenPyXL
- Data Validation
- Excel Reporting
- GitHub Actions
- Git and GitHub

### Project Structure

```text
sap-order-management-workflow/
│
├── .github/
│   └── workflows/
│       └── sap-validation.yml
├── README.md
├── process_validation.py
├── generate_reports.py
├── generate_excel_dashboard.py
├── requirements.txt
├── product_master.csv
├── npi_requests.csv
├── product_change_requests.csv
├── approval_workflow.csv
├── purchase_orders.csv
├── goods_receipts.csv
├── supplier_invoices.csv
├── supplier_master.csv
├── sales_orders.csv
├── customer_invoices.csv
├── customer_master.csv
├── delivery_logistics.csv
├── procure_to_pay_workflow.md
└── order_to_cash_workflow.md

### How to Run the Project

1. Clone the Repository

git clone https://github.com/priyanka57161-gif/sap-order-management-workflow.git
cd sap-order-management-workflow

2. Install Dependencies

pip install -r requirements.txt

3. Run Data Validation

python process_validation.py

4. Generate Reports

python generate_reports.py

5. Generate Excel Dashboard

python generate_excel_dashboard.py

Generated reports and the Excel dashboard are saved in the "reports/" directory.

### GitHub Actions Automation

GitHub Actions automates the project workflow whenever changes are pushed to the "main" branch or a pull request is created.

The workflow:

1. Sets up the Python environment.
2. Installs required dependencies.
3. Executes data validation.
4. Generates product coordination reports.
5. Creates the Excel dashboard.
6. Uploads CSV reports and the Excel dashboard as downloadable artifacts.

### Business Use Cases

- Product master data accuracy
- New product introduction tracking
- Product change coordination
- Approval status monitoring
- Procurement and sales transaction validation
- Management reporting and Excel analytics

### Project Objective

To demonstrate practical Python-based business process automation, structured data validation, product coordination, workflow tracking, and reporting concepts relevant to SAP SD/MM operations.

### Author

Priyanka Erla

GitHub: https://github.com/priyanka57161-gif

import os
import random
from datetime import date, timedelta
from faker import Faker
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()
fake = Faker()
random.seed(42)

SERVER   = os.getenv("AZURE_SQL_SERVER")
DATABASE = os.getenv("AZURE_SQL_DATABASE")
USER     = os.getenv("AZURE_SQL_USER")
PASSWORD = os.getenv("AZURE_SQL_PASSWORD")
DRIVER   = "ODBC Driver 18 for SQL Server"

print(f"Generating data for {DATABASE} on {SERVER}...")

# ---------- suppliers ----------
suppliers = [
    {
        "supplier_id":       f"SUP{i:04d}",
        "supplier_name":     fake.company(),
        "country":           random.choice(["CH", "DE", "FR", "IT", "AT"]),
        "compliance_status": random.choices(
            ["compliant", "non_compliant", "pending"], weights=[0.7, 0.2, 0.1]
        )[0],
        "onboarding_date":   fake.date_between(date(2018, 1, 1), date(2025, 1, 1)),
    }
    for i in range(1, 41)
]

# ---------- cost centers ----------
departments = ["Surgery", "Radiology", "Emergency", "Pharmacy", "Lab", "IT", "Facilities"]
cost_centers = [
    {"cost_center_id": f"CC{i:03d}",
     "cost_center_name": f"{dept} Cost Center",
     "department": dept}
    for i, dept in enumerate(departments, start=1)
]

# ---------- purchase orders ----------
statuses = ["draft", "approved", "received", "cancelled"]
purchase_orders = []
for i in range(1, 501):
    order_date = fake.date_between(date(2024, 1, 1), date(2025, 6, 1))
    purchase_orders.append({
        "po_id":          f"PO{i:05d}",
        "supplier_id":    random.choice(suppliers)["supplier_id"],
        "cost_center_id": random.choice(cost_centers)["cost_center_id"],
        "order_date":     order_date,
        "delivery_date":  order_date + timedelta(days=random.randint(3, 45)),
        "status":         random.choices(statuses, weights=[0.05, 0.35, 0.55, 0.05])[0],
    })

# ---------- purchase order items ----------
categories = ["Medical Supplies", "Pharma", "Devices", "PPE", "Office"]
items, item_no = [], 1
for po in purchase_orders:
    for _ in range(random.randint(1, 5)):
        items.append({
            "po_item_id":   f"POI{item_no:06d}",
            "po_id":        po["po_id"],
            "product_name": fake.word().title() + " " + random.choice(["Set", "Kit", "Pack", "Unit"]),
            "category":     random.choice(categories),
            "quantity":     random.randint(1, 200),
            "unit_price":   round(random.uniform(2, 350), 2),
            "currency":     "CHF",
        })
        item_no += 1

# ---------- load to Azure SQL ----------
# THIS IS THE NEW CONNECTION BLOCK
connection_url = URL.create(
    "mssql+pyodbc",
    username=USER,
    password=PASSWORD,
    host=SERVER,
    port=1433,
    database=DATABASE,
    query={
        "driver": DRIVER,
        "Encrypt": "yes",
        "TrustServerCertificate": "no"
    }
)

engine = create_engine(connection_url)

# Create the 'raw' schema if it doesn't exist
with engine.begin() as conn:
    conn.exec_driver_sql(
        "IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'raw') EXEC('CREATE SCHEMA raw')"
    )

# Load each DataFrame into the database
for df, name in [
    (pd.DataFrame(suppliers),        "suppliers"),
    (pd.DataFrame(cost_centers),     "cost_centers"),
    (pd.DataFrame(purchase_orders),  "purchase_orders"),
    (pd.DataFrame(items),            "purchase_order_items"),
]:
    df.to_sql(name, engine, schema="raw", if_exists="replace", index=False)
    print(f"Loaded {len(df):>4} rows -> raw.{name}")

print("Done. Data is in Azure SQL!")
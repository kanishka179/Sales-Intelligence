import pandas as pd
import numpy as np
import os

np.random.seed(42)

reps = [
    {"name": "S. Rajan",   "region": "West"},
    {"name": "A. Khan",    "region": "East"},
    {"name": "Prachi.M",   "region": "West"},
    {"name": "Prashant.D",  "region": "South"},
    {"name": "Anushka.K",  "region": "East"},
    {"name": "Er. Reddy", "region": "North"},
    {"name": "Rohit.H",   "region": "East"},
]

products = [
    {"name": "Enterprise Suite",  "category": "Software",  "base_price": 25000},
    {"name": "Pro License",       "category": "Software",  "base_price": 8000},
    {"name": "Starter Pack",      "category": "Software",  "base_price": 2500},
    {"name": "Consulting (day)",  "category": "Services",  "base_price": 3500},
    {"name": "Support Contract",  "category": "Services",  "base_price": 1200},
    {"name": "Hardware Bundle",   "category": "Hardware",  "base_price": 15000},
]

stages = ["Prospecting", "Qualified", "Proposal", "Negotiation", "Closed Won", "Closed Lost"]
stage_weights = [0.30, 0.25, 0.20, 0.12, 0.08, 0.05]

records = []
start = pd.Timestamp("2025-01-01")
end   = pd.Timestamp("2026-05-12")
dates = pd.date_range(start, end, freq="D")

for _ in range(1800):
    rep     = reps[np.random.randint(len(reps))]
    product = products[np.random.randint(len(products))]
    order_date = pd.Timestamp(np.random.choice(dates))
    qty     = np.random.randint(1, 6)
    noise   = np.random.uniform(0.75, 1.35)
    sales   = round(product["base_price"] * qty * noise, 2)
    profit  = round(sales * np.random.uniform(0.10, 0.40), 2)
    stage   = np.random.choice(stages, p=stage_weights)
    days_to_close = np.random.randint(7, 120) if "Closed" in stage else np.random.randint(1, 90)

    records.append({
        "order_id":      f"ORD-{np.random.randint(10000,99999)}",
        "order_date":    order_date.strftime("%Y-%m-%d"),
        "rep_name":      rep["name"],
        "region":        rep["region"],
        "product_name":  product["name"],
        "category":      product["category"],
        "quantity":      qty,
        "sales":         sales,
        "profit":        profit,
        "stage":         stage,
        "days_to_close": days_to_close,
    })

df = pd.DataFrame(records).sort_values("order_date").reset_index(drop=True)
os.makedirs("data", exist_ok=True)
df.to_csv("data/sales_data.csv", index=False)
print(f"Generated {len(df)} records -> data/sales_data.csv")


import pandas as pd
import numpy as np
from pathlib import Path

rng = np.random.default_rng(42)

retailers = [
    {
        "name": "Fresh Basket",
        "segment": "Small",
        "customers": 2000,
        "aov": 65,
        "margin": 0.22
    },
    {
        "name": "Green Valley",
        "segment": "Mid-sized",
        "customers": 8000,
        "aov": 85,
        "margin": 0.25
    },
    {
        "name": "Market Central",
        "segment": "Enterprise",
        "customers": 20000,
        "aov": 100,
        "margin": 0.28
    }
]

datasets = []

for retailer in retailers:

    n = retailer["customers"]

    df = pd.DataFrame({
        "customer_id": [
            f"{retailer['name'][:2]}_{i:05d}"
            for i in range(n)
        ],
        "retailer": retailer["name"],
        "retailer_segment": retailer["segment"],
        "days_since_last_order": rng.integers(
            1, 181, n
        ),
        "orders_last_90_days": rng.poisson(4, n),
        "average_order_value": np.clip(
            rng.normal(retailer["aov"], 20, n),
            20, 250
        ).round(2),
        "is_member": rng.choice(
            [True, False], n, p=[0.30, 0.70]
        ),
        "discount_sensitivity": rng.beta(2, 3, n),
        "contribution_margin": retailer["margin"]
    })

    # Ensure purchase recency and order count agree
    lapsed = df["days_since_last_order"] > 90

    df.loc[lapsed, "orders_last_90_days"] = 0

    df.loc[~lapsed, "orders_last_90_days"] = (
        df.loc[~lapsed, "orders_last_90_days"]
        .clip(lower=1)
    )

    datasets.append(df)

customers = pd.concat(
    datasets, ignore_index=True
)

Path("data").mkdir(exist_ok=True)

customers.to_csv(
    "data/customers.csv", index=False
)

print("\nSYNTHETIC RETAILER DATASET\n")

print("Total customers:", len(customers))

print("\nCustomers by retailer:")

print(customers.groupby("retailer").size())

print("\nSample customer records:")

print(customers.head().to_string(index=False))

print("\nDataset saved to data/customers.csv")

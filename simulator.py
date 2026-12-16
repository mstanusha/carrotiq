
import pandas as pd

# Experiment configuration
customers = 10000
average_order_value = 80
contribution_margin = 0.25
baseline_conversion = 0.20

# Campaign strategies
campaigns = [
    {"campaign": "Control", "conversion": 0.20, "discount": 0},
    {"campaign": "Reminder", "conversion": 0.23, "discount": 0},
    {"campaign": "$5 Offer", "conversion": 0.28, "discount": 5},
    {"campaign": "$10 Offer", "conversion": 0.32, "discount": 10}
]

# Calculate baseline GTV
baseline_gtv = (
    customers * baseline_conversion * average_order_value
)

results = []

for campaign in campaigns:

    orders = customers * campaign["conversion"]

    gtv = orders * average_order_value

    incremental_gtv = gtv - baseline_gtv

    incentive_cost = orders * campaign["discount"]

    incremental_contribution = (
        incremental_gtv * contribution_margin
        - incentive_cost
    )


    # Incremental orders
    baseline_orders = customers * baseline_conversion
    incremental_orders = orders - baseline_orders

    # Estimated incentive leakage
    incentive_leakage = min(
        baseline_orders, orders
    ) * campaign["discount"]

    leakage_rate = (
        incentive_leakage / incentive_cost * 100
        if incentive_cost > 0 else 0
    )

    # Cost per incremental order
    cost_per_incremental_order = (
        incentive_cost / incremental_orders
        if incremental_orders > 0 else 0
    )

    # Break-even conversion rate
    margin_per_order = (
        average_order_value * contribution_margin
    )

    net_margin_per_order = (
        margin_per_order - campaign["discount"]
    )

    break_even_conversion = (
        baseline_conversion * margin_per_order
        / net_margin_per_order * 100
        if net_margin_per_order > 0 else float("inf")
    )


    results.append({

        "Incremental Orders": round(incremental_orders),
        "Incentive Leakage ($)": round(incentive_leakage, 2),
        "Leakage Rate (%)": round(leakage_rate, 2),
        "Cost per Incremental Order ($)": round(
            cost_per_incremental_order, 2
        ),
        "Break-even Conversion (%)": round(
            break_even_conversion, 2
        ),

        "Campaign": campaign["campaign"],
        "Conversion (%)": campaign["conversion"] * 100,
        "Orders": int(round(orders)),
        "GTV ($)": round(gtv, 2),
        "Incremental GTV ($)": round(incremental_gtv, 2),
        "Incentive Cost ($)": round(incentive_cost, 2),
        "Incremental Contribution ($)": round(
            incremental_contribution, 2
        )
    })

df = pd.DataFrame(results)

print("\nEXPERIMENT 001: CAMPAIGN ECONOMICS\n")
print(df.to_string(index=False))

best_growth = df.loc[df["Incremental GTV ($)"].idxmax()]
best_contribution = df.loc[
    df["Incremental Contribution ($)"].idxmax()
]

print("\nBest campaign for GTV:")
print(best_growth["Campaign"])

print("\nBest campaign for contribution:")
print(best_contribution["Campaign"])

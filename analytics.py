
import pandas as pd
import numpy as np

def segment_customers(df):

    df = df.copy()

    conditions = [
        (df["days_since_last_order"] <= 30) &
        (df["orders_last_90_days"] >= 6),

        df["days_since_last_order"] <= 30,
        df["days_since_last_order"] <= 60,
        df["days_since_last_order"] <= 90
    ]

    segments = [
        "Champions",
        "Active",
        "At Risk",
        "Lapsed"
    ]

    df["customer_segment"] = np.select(
        conditions,
        segments,
        default="Dormant"
    )

    return df


def analyze_retailer(df):

    summary = df.groupby(
        ["retailer", "customer_segment"]
    ).agg(
        customers=("customer_id", "count"),
        average_order_value=("average_order_value", "mean"),
        avg_discount_sensitivity=("discount_sensitivity", "mean"),
        membership_rate=("is_member", "mean"),
        avg_order_frequency=("orders_last_90_days", "mean")
    ).reset_index()

    summary["membership_rate"] *= 100

    summary["segment_share_pct"] = (
        summary["customers"] /
        summary.groupby("retailer")["customers"].transform("sum")
        * 100
    )

    return summary.round(2)


if __name__ == "__main__":

    customers = pd.read_csv("data/customers.csv")

    customers = segment_customers(customers)

    summary = analyze_retailer(customers)

    print("\nEXPERIMENT 004: CUSTOMER SEGMENTATION\n")

    print(summary.to_string(index=False))

    print("\nRETAILER RETENTION OPPORTUNITIES\n")

    for retailer, group in customers.groupby("retailer"):

        eligible = group[
            group["customer_segment"].isin(
                ["At Risk", "Lapsed", "Dormant"]
            )
        ]

        print(f"\nRetailer: {retailer}")
        print(f"Total customers: {len(group)}")
        print(f"Retention opportunity: {len(eligible)} customers")

        print(
            f"Opportunity share: "
            f"{len(eligible) / len(group):.1%}"
        )

    customers.to_csv(
        "data/segmented_customers.csv",
        index=False
    )

    summary.to_csv(
        "data/segment_summary.csv",
        index=False
    )

    print("\nSegmentation datasets saved successfully.")

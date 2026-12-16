
import pandas as pd
import numpy as np

CAMPAIGNS = {
    "No Action": 0,
    "Reminder": 0,
    "$5 Offer": 5,
    "$10 Offer": 10
}


def optimize_campaigns(customers):

    df = customers[
        customers["customer_segment"].isin(
            ["At Risk", "Lapsed", "Dormant"]
        )
    ].copy()

    # Baseline probability of purchasing
    baseline = np.clip(
        0.45 * np.exp(
            -df["days_since_last_order"] / 100
        ) + df["is_member"].astype(float) * 0.05,
        0.01, 0.95
    )

    df["baseline_probability"] = baseline

    aov = df["average_order_value"]

    margin = df["contribution_margin"]

    sensitivity = df["discount_sensitivity"]

    baseline_gtv = baseline * aov

    baseline_contribution = baseline_gtv * margin

    # Expected campaign response
    uplifts = {
        "No Action": 0,
        "Reminder": 0.03,
        "$5 Offer": 0.04 + 0.12 * sensitivity,
        "$10 Offer": 0.06 + 0.20 * sensitivity
    }

    contribution_columns = []

    for campaign, discount in CAMPAIGNS.items():

        probability = np.clip(
            baseline + uplifts[campaign],
            0, 1
        )

        expected_gtv = probability * aov

        expected_cost = probability * discount

        expected_contribution = (
            expected_gtv * margin - expected_cost
        )

        df[f"{campaign}_gtv"] = (
            expected_gtv - baseline_gtv
        )

        df[f"{campaign}_cost"] = expected_cost

        column = f"{campaign}_contribution"

        df[column] = (
            expected_contribution
            - baseline_contribution
        )

        contribution_columns.append(column)

    # Select the best action for each customer
    df["recommended_action"] = (
        df[contribution_columns]
        .idxmax(axis=1)
        .str.replace(
            "_contribution", "", regex=False
        )
    )

    # Retrieve metrics for recommended action
    for metric in ["gtv", "cost", "contribution"]:

        df[f"optimized_{metric}"] = np.select(
            [
                df["recommended_action"] == campaign
                for campaign in CAMPAIGNS
            ],
            [
                df[f"{campaign}_{metric}"]
                for campaign in CAMPAIGNS
            ],
            default=0
        )

    return df


def compare_strategies(df):

    results = []

    for campaign in CAMPAIGNS:

        results.append({
            "Strategy": campaign,
            "Customers": len(df),
            "Incremental GTV ($)":
                df[f"{campaign}_gtv"].sum(),
            "Incentive Cost ($)":
                df[f"{campaign}_cost"].sum(),
            "Incremental Contribution ($)":
                df[f"{campaign}_contribution"].sum()
        })

    results.append({
        "Strategy": "Personalized",
        "Customers": len(df),
        "Incremental GTV ($)":
            df["optimized_gtv"].sum(),
        "Incentive Cost ($)":
            df["optimized_cost"].sum(),
        "Incremental Contribution ($)":
            df["optimized_contribution"].sum()
    })

    return pd.DataFrame(results).round(2)


if __name__ == "__main__":

    customers = pd.read_csv(
        "data/segmented_customers.csv"
    )

    optimized = optimize_campaigns(customers)

    all_results = []

    print("\nEXPERIMENT 006: PERSONALIZED OPTIMIZATION\n")

    for retailer, group in optimized.groupby("retailer"):

        print(f"\nRETAILER: {retailer}\n")

        results = compare_strategies(group)

        results.insert(0, "Retailer", retailer)

        print(results.to_string(index=False))

        print("\nRecommended action distribution:")

        print(
            group["recommended_action"].value_counts()
        )

        # Compare with best non-personalized strategy
        best_blanket = results[
            results["Strategy"] != "Personalized"
        ]["Incremental Contribution ($)"].max()

        personalized = results.loc[
            results["Strategy"] == "Personalized",
            "Incremental Contribution ($)"
        ].iloc[0]

        improvement = personalized - best_blanket

        print(
            f"\nAdditional contribution from "
            f"personalization: ${improvement:,.2f}"
        )

        if best_blanket > 0:

            print(
                f"Improvement over best blanket campaign: "
                f"{improvement / best_blanket:.2%}"
            )

        all_results.append(results)

    optimized.to_csv(
        "data/optimized_customers.csv",
        index=False
    )

    pd.concat(all_results).to_csv(
        "data/optimization_results.csv",
        index=False
    )

    print("\nOptimization results saved successfully.")

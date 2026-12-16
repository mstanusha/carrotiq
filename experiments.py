
import pandas as pd
import numpy as np
from scipy import stats

CAMPAIGNS = {
    "Control": 0,
    "Reminder": 0,
    "$5 Offer": 5,
    "$10 Offer": 10
}


def run_experiment(customers, seed=42):

    rng = np.random.default_rng(seed)

    df = customers.copy().reset_index(drop=True)

    df = df[df["customer_segment"].isin(
        ["At Risk", "Lapsed", "Dormant"]
    )].copy().reset_index(drop=True)

    # Randomly assign customers to four groups
    groups = np.resize(
        list(CAMPAIGNS.keys()), len(df)
    )

    rng.shuffle(groups)

    df["campaign"] = groups

    df["discount"] = df["campaign"].map(
        CAMPAIGNS
    )

    # Simulated baseline purchase probability
    df["baseline_probability"] = np.clip(
        0.45 * np.exp(
            -df["days_since_last_order"] / 100
        ) + df["is_member"].astype(float) * 0.05,
        0.01, 0.95
    )

    # Simulated incremental campaign response
    uplift = np.select(
        [
            df["campaign"] == "Reminder",
            df["campaign"] == "$5 Offer",
            df["campaign"] == "$10 Offer"
        ],
        [
            0.03,
            0.04 + 0.12 * df["discount_sensitivity"],
            0.06 + 0.20 * df["discount_sensitivity"]
        ],
        default=0
    )

    df["conversion_probability"] = np.clip(
        df["baseline_probability"] + uplift,
        0, 1
    )

    # Simulate individual purchasing outcomes
    df["converted"] = (
        rng.random(len(df)) <
        df["conversion_probability"]
    ).astype(int)

    df["gtv"] = (
        df["converted"] *
        df["average_order_value"]
    )

    df["incentive_cost"] = (
        df["converted"] * df["discount"]
    )

    df["contribution"] = (
        df["gtv"] *
        df["contribution_margin"]
        - df["incentive_cost"]
    )

    return df


def evaluate_experiment(df):

    control = df[df["campaign"] == "Control"]

    results = []

    for campaign, group in df.groupby("campaign"):

        n = len(group)

        conversion = group["converted"].mean()

        control_conversion = (
            control["converted"].mean()
        )

        conversion_lift = (
            conversion - control_conversion
        )

        incremental_gtv = (
            group["gtv"].mean() -
            control["gtv"].mean()
        )

        incremental_contribution = (
            group["contribution"].mean() -
            control["contribution"].mean()
        )

        if campaign == "Control":

            p_value = np.nan
            ci_lower = np.nan
            ci_upper = np.nan

        else:

            test = stats.ttest_ind(
                group["gtv"],
                control["gtv"],
                equal_var=False
            )

            p_value = test.pvalue

            ci = test.confidence_interval(
                confidence_level=0.95
            )

            ci_lower = ci.low
            ci_upper = ci.high

        results.append({

            "Campaign": campaign,

            "Customers": n,

            "Conversion (%)": conversion * 100,

            "Conversion Lift (pp)":
                conversion_lift * 100,

            "GTV per Customer ($)":
                group["gtv"].mean(),

            "Incremental GTV per Customer ($)":
                incremental_gtv,

            "Incremental Contribution per Customer ($)":
                incremental_contribution,

            "Incentive Cost ($)":
                group["incentive_cost"].sum(),

            "GTV CI Lower ($)": ci_lower,

            "GTV CI Upper ($)": ci_upper,

            "P-value": p_value,

            "Significant":
                p_value < 0.05
                if campaign != "Control"
                else False
        })

    return pd.DataFrame(results).round(4)


if __name__ == "__main__":

    customers = pd.read_csv(
        "data/segmented_customers.csv"
    )

    all_results = []
    all_events = []

    print("\nEXPERIMENT 005: RANDOMIZED CAMPAIGNS\n")

    for retailer, group in customers.groupby("retailer"):

        experiment = run_experiment(group)

        results = evaluate_experiment(experiment)

        results.insert(0, "Retailer", retailer)

        all_results.append(results)
        all_events.append(experiment)

        print(f"\nRETAILER: {retailer}\n")

        print(results.to_string(index=False))

    pd.concat(all_results).to_csv(
        "data/experiment_results.csv",
        index=False
    )

    pd.concat(all_events).to_csv(
        "data/experiment_events.csv",
        index=False
    )

    print("\nExperiment results saved successfully.")


import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="CarrotIQ",
    page_icon="🥕",
    layout="wide"
)

# Load existing experiment results
results = pd.read_csv("data/optimization_results.csv")
customers = pd.read_csv("data/optimized_customers.csv")

st.title("🥕 CarrotIQ")
st.subheader("Retailer Campaign Optimizer")

st.write(
    "Grow incremental sales while reducing "
    "unnecessary marketing incentives."
)

# Select retailer
retailer = st.selectbox(
    "Select your retailer",
    results["Retailer"].unique()
)

df = results[results["Retailer"] == retailer]
audience = customers[customers["retailer"] == retailer]

personalized = df[df["Strategy"] == "Personalized"].iloc[0]

blanket = df[df["Strategy"] != "Personalized"]
best = blanket.loc[blanket["Incremental Contribution ($)"].idxmax()]

profit = personalized["Incremental Contribution ($)"]
baseline = best["Incremental Contribution ($)"]
improvement = (profit - baseline) / baseline * 100

# Key business metrics
st.divider()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Eligible customers", f"{len(audience):,}")

c2.metric(
    "Incremental GTV",
    f"${personalized['Incremental GTV ($)']:,.0f}"
)

c3.metric("Incremental contribution", f"${profit:,.0f}")

c4.metric("Contribution improvement", f"{improvement:.2f}%")

# Compare campaign strategies
st.subheader("Which campaign delivers the most value?")

fig = px.bar(
    df,
    x="Strategy",
    y="Incremental Contribution ($)",
    color="Strategy",
    color_discrete_map={"Personalized": "#16803C"}
)

fig.update_layout(showlegend=False)
st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    df.drop(columns=["Retailer"]),
    hide_index=True
)

# Recommended audience allocation
st.subheader("Recommended customer targeting")

allocation = audience["recommended_action"].value_counts()
st.bar_chart(allocation)

# Recommendation
st.subheader("Recommended next step")

st.success(
    f"Test personalized targeting against {best['Strategy']}. "
    f"The modeled opportunity is ${profit - baseline:,.2f} "
    "in additional contribution."
)

st.write(
    "Validate the recommendation through a randomized pilot "
    "before expanding the campaign."
)

st.caption(
    "Independent proof of concept using synthetic data. "
    "Results are modeled estimates, not actual retailer outcomes."
)

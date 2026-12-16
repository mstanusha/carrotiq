# 🥕 CarrotIQ — Retailer Campaign Optimizer
[![Live Demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://carrotiq.streamlit.app)

A product exploration inspired by Instacart's Retailer Growth Platform.

## Overview

CarrotIQ helps grocery retailers evaluate retention campaigns and personalize marketing incentives to increase incremental transaction value while protecting contribution margins.

## The Problem

Blanket promotional campaigns can generate additional sales while unnecessarily subsidizing customers who would have purchased without an incentive.

Retailers need to understand the financial impact of different growth interventions before committing marketing budgets.

## The Solution

CarrotIQ compares four marketing interventions:

- No campaign
- Engagement reminder
- $5 incentive
- $10 incentive

It recommends personalized customer-level interventions based on expected purchase behavior, discount sensitivity, average order value and retailer contribution margins.

## Key Findings

Using 30,000 synthetic customer records across three fictional grocery retailers, the prototype demonstrated the following modeled outcomes:

| Retailer | Best blanket contribution | Personalized contribution | Improvement |
|---|---:|---:|---:|
| Fresh Basket | $695 | $762 | 9.63% |
| Green Valley | $4,262 | $5,553 | 30.27% |
| Market Central | $18,220 | $22,225 | 21.98% |

For Market Central, personalized targeting maintained approximately the same incremental GTV while reducing incentive expenditure by 17.89%.

## Product Demo

The interactive Streamlit dashboard enables retailers to:

- Select their retailer workspace.
- Explore projected growth opportunities.
- Compare campaign economics.
- View recommended customer targeting.
- Identify the next experiment to validate.

### Growth Dashboard

![CarrotIQ Dashboard](dashboard.png)

### Personalized Campaign Recommendations

![Campaign Recommendations](recommendations.png)

## Product Development

1. Campaign economics and contribution analysis.
2. Incentive leakage and break-even analysis.
3. Synthetic customer data generation.
4. Customer segmentation.
5. Randomized campaign simulation.
6. Personalized incentive optimization.
7. Exploratory LLM integration.

## Technology

Python, Pandas, NumPy, SciPy, Streamlit and Plotly.

Developed using AI-assisted prototyping.

## Run Locally

Install the project dependencies using uv.

    uv sync

Generate the analytical datasets:

    uv run python generate_data.py
    uv run python analytics.py
    uv run python experiments.py
    uv run python optimizer.py

Launch the application:

    uv run streamlit run app.py

## Product Roadmap

- **MVP:** Campaign comparison and personalized incentive recommendations.
- **Pilot:** Validate performance through randomized retailer experiments.
- **Scale:** Integrate historical transaction data, budget constraints and learned customer response models.

## Success Metrics

- Incremental GTV per eligible customer
- Incremental contribution
- Cost per incremental order
- Retailer adoption
- Repeat feature usage

## Limitations

All customer data and campaign responses are synthetic. Results represent modeled opportunities, not validated commercial impact.

LLM integration was explored during development but is not required for the final dashboard.

CarrotIQ is an independent product exploration and is not affiliated with or endorsed by Instacart.
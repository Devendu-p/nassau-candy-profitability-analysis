import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Nassau Candy Profitability Dashboard",
    page_icon="🍫",
    layout="wide"
)

st.title("🍫 Nassau Candy Distributor")
st.subheader("Product Line Profitability & Margin Performance Analysis")

st.markdown("""
This dashboard analyzes product-level profitability, gross margins,
division performance, cost structure, and profit contribution.

Use the filters on the left to explore business performance.
""")

df = pd.read_csv("Nassau_Candy_Cleaned.csv")

# Convert Order Date into datetime format
df["Order Date"] = pd.to_datetime(df["Order Date"])

# Dashboard Filters
st.sidebar.header("Dashboard Filters")

# Order Date Filter
min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) == 2:
    start_date, end_date = selected_dates

    df = df[
        (df["Order Date"].dt.date >= start_date) &
        (df["Order Date"].dt.date <= end_date)
    ]

selected_division = st.sidebar.selectbox(
    "Select Division",
    ["All"] + sorted(df["Division"].unique().tolist())
)

if selected_division != "All":
    df = df[df["Division"] == selected_division]

st.success("Dataset loaded successfully!")
st.success("Dataset loaded successfully!")
# Product Search Filter

search_product = st.sidebar.text_input(
    "Search Product"
)

if search_product:
    df = df[
        df["Product Name"].str.contains(
            search_product,
            case=False,
            na=False
        )
    ]
# Gross Margin Filter

margin_threshold = st.sidebar.slider(
    "Minimum Gross Margin (%)",
    min_value=0,
    max_value=100,
    value=0
)

df = df[
    df["Gross Margin %"] >= margin_threshold
]

# Display dataset information
st.write("### Dataset Preview")
st.dataframe(df.head())

st.write("### Dataset Size")
st.write(f"Total Rows: {df.shape[0]}")
st.write(f"Total Columns: {df.shape[1]}")

# Calculate business KPIs

total_revenue = df["Sales"].sum()
total_profit = df["Gross Profit"].sum()
total_units = df["Units"].sum()

overall_margin = (total_profit / total_revenue) * 100

average_profit_per_unit = total_profit / total_units

# Display KPI cards

st.write("## 📊 Business Performance Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Revenue", f"{total_revenue:,.2f}")
col2.metric("Gross Profit", f"{total_profit:,.2f}")
col3.metric("Units Sold", f"{total_units:,}")
col4.metric("Gross Margin", f"{overall_margin:.2f}%")
col5.metric("Profit per Unit", f"{average_profit_per_unit:.2f}")

# Top 5 Most Profitable Products

product_profit = (
    df.groupby("Product Name")["Gross Profit"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
    .reset_index()
)

st.write("## 🏆 Top 5 Most Profitable Products")

fig = px.bar(
    product_profit,
    x="Gross Profit",
    y="Product Name",
    orientation="h",
    title="Top 5 Products by Gross Profit",
    text_auto=".2s"
)

fig.update_layout(yaxis={"categoryorder": "total ascending"})

st.plotly_chart(fig, use_container_width=True)

# Division Performance

division_profit = (
    df.groupby("Division")["Gross Profit"]
    .sum()
    .reset_index()
)

st.write("## 🏢 Division Performance")

fig2 = px.bar(
    division_profit,
    x="Division",
    y="Gross Profit",
    color="Division",
    title="Gross Profit by Division",
    text_auto=".2s"
)

st.plotly_chart(fig2, use_container_width=True)

# Gross Margin by Product

product_margin = (
    df.groupby("Product Name")
    .agg({
        "Sales": "sum",
        "Gross Profit": "sum"
    })
    .reset_index()
)

product_margin["Gross Margin %"] = (
    product_margin["Gross Profit"] /
    product_margin["Sales"] * 100
)

product_margin = product_margin.sort_values(
    "Gross Margin %",
    ascending=True
)

st.write("## 📈 Gross Margin by Product")

fig3 = px.bar(
    product_margin,
    x="Gross Margin %",
    y="Product Name",
    orientation="h",
    color="Gross Margin %",
    title="Gross Margin Percentage by Product",
    text_auto=".2f"
)

st.plotly_chart(fig3, use_container_width=True)

# Cost vs Gross Margin Analysis

cost_analysis = (
    df.groupby("Product Name")
    .agg({
        "Cost": "sum",
        "Sales": "sum",
        "Gross Profit": "sum"
    })
    .reset_index()
)

cost_analysis["Gross Margin %"] = (
    cost_analysis["Gross Profit"] /
    cost_analysis["Sales"] * 100
)

st.write("## 🔍 Cost vs Gross Margin Analysis")

fig4 = px.scatter(
    cost_analysis,
    x="Cost",
    y="Gross Margin %",
    text="Product Name",
    size="Sales",
    title="Product Cost vs Gross Margin",
    hover_data=["Sales", "Gross Profit"]
)

st.plotly_chart(fig4, use_container_width=True)

# Cost Percentage by Product

cost_percentage = (
    df.groupby("Product Name")
    .agg({
        "Cost": "sum",
        "Sales": "sum"
    })
    .reset_index()
)

cost_percentage["Cost %"] = (
    cost_percentage["Cost"] /
    cost_percentage["Sales"] * 100
)

cost_percentage = cost_percentage.sort_values(
    "Cost %",
    ascending=False
)

st.write("## 💰 Cost Percentage by Product")

fig5 = px.bar(
    cost_percentage,
    x="Cost %",
    y="Product Name",
    orientation="h",
    color="Cost %",
    title="Cost Percentage of Sales by Product",
    text_auto=".2f"
)

st.plotly_chart(fig5, use_container_width=True)

# Profit Contribution Analysis

profit_contribution = (
    df.groupby("Product Name")["Gross Profit"]
    .sum()
    .reset_index()
)

total_profit = profit_contribution["Gross Profit"].sum()

profit_contribution["Profit Contribution %"] = (
    profit_contribution["Gross Profit"] /
    total_profit * 100
)

profit_contribution = profit_contribution.sort_values(
    "Profit Contribution %",
    ascending=False
)

profit_contribution["Cumulative Profit %"] = (
    profit_contribution["Profit Contribution %"].cumsum()
)

st.write("## 📊 Profit Contribution Analysis")

fig6 = px.bar(
    profit_contribution,
    x="Product Name",
    y="Profit Contribution %",
    title="Product Contribution to Total Gross Profit",
    text_auto=".2f"
)

st.plotly_chart(fig6, use_container_width=True)

# Pareto Analysis

fig7 = px.line(
    profit_contribution,
    x="Product Name",
    y="Cumulative Profit %",
    markers=True,
    title="Pareto Analysis - Cumulative Profit Contribution"
)

fig7.add_hline(
    y=80,
    line_dash="dash",
    annotation_text="80% Profit Target"
)

fig7.update_layout(
    xaxis_tickangle=-45,
    yaxis_range=[0, 105]
)

st.write("## 🎯 80% Profit Concentration Analysis")

st.plotly_chart(fig7, use_container_width=True)

# Filtered Dataset Preview

st.write("## 📋 Filtered Dataset")

st.write(f"Total Records: {len(df)}")

st.dataframe(df, use_container_width=True)

# Business Insights

st.write("## 💡 Key Business Insights")

st.info("""
1. The top five products contribute approximately 95.06% of total gross profit.

2. Chocolate is the largest division by revenue.

3. Kazookles has a very low gross margin of approximately 7.69%.

4. The overall gross margin of the complete dataset is 65.91%.
""")

# Download Cleaned Dataset

st.write("## 📥 Download Dataset")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Dataset",
    data=csv,
    file_name="Nassau_Candy_Filtered.csv",
    mime="text/csv"
)

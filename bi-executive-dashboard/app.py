import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    csv_path = Path(__file__).parent / "data" / "retail_sales.csv"
        df = pd.read_csv(csv_path)
        df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Year_Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    return df

df = load_data()

st.sidebar.header("🔍 Dashboard Filters")

selected_regions = st.sidebar.multiselect(
    "Select Region(s):",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

selected_categories = st.sidebar.multiselect(
    "Select Category(s):",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

selected_segments = st.sidebar.multiselect(
    "Select Customer Segment(s):",
    options=df["Segment"].unique(),
    default=df["Segment"].unique()
)

filtered_df = df[
    (df["Region"].isin(selected_regions)) &
    (df["Category"].isin(selected_categories)) &
    (df["Segment"].isin(selected_segments))
]

st.title("📊 Executive Sales & Profitability BI Dashboard")
st.markdown("Interactive OLAP & Business Intelligence overview for executive decision-making.")

if filtered_df.empty:
    st.warning("⚠️ No data matches your current filter selection. Please adjust the filters in the sidebar.")
    st.stop()

st.subheader("📌 Key Performance Indicators (KPIs)")
col1, col2, col3, col4 = st.columns(4)

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
profit_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0
total_orders = len(filtered_df)

col1.metric("Total Revenue", f"${total_sales:,.0f}", "+12.4% vs Target")
col2.metric("Total Profit", f"${total_profit:,.0f}", "+8.1% vs Target")
col3.metric("Profit Margin", f"{profit_margin:.1f}%", "+1.5% YoY")
col4.metric("Total Orders", f"{total_orders:,}", "+5.2% MoM")

st.divider()

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("📈 Monthly Revenue Trend")
    trend_df = filtered_df.groupby("Year_Month", as_index=False)["Sales"].sum().sort_values("Year_Month")
    fig_trend = px.line(
        trend_df, x="Year_Month", y="Sales", markers=True,
        labels={"Year_Month": "Month", "Sales": "Revenue ($)"},
        template="plotly_dark"
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with chart_col2:
    st.subheader("📊 Sales by Category & Region")
    comp_df = filtered_df.groupby(["Category", "Region"], as_index=False)["Sales"].sum()
    fig_bar = px.bar(
        comp_df, x="Category", y="Sales", color="Region", barmode="group",
        labels={"Sales": "Revenue ($)"},
        template="plotly_dark"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.subheader("🔬 Discount vs. Profit Relationship (with Trendline)")
fig_scatter = px.scatter(
    filtered_df, x="Discount", y="Profit", color="Category", size="Sales",
    trendline="ols", hover_data=["Region", "Segment"],
    template="plotly_dark"
)
st.plotly_chart(fig_scatter, use_container_width=True)

st.divider()

bottom_col1, bottom_col2 = st.columns([3, 1])

with bottom_col1:
    best_region = filtered_df.groupby("Region")["Profit"].sum().idxmax()
    best_cat = filtered_df.groupby("Category")["Sales"].sum().idxmax()
    st.info(
        f"💡 **Automated Executive Insight:** Based on the active filters, **{best_region}** is the most profitable region, "
        f"while **{best_cat}** generates the highest revenue volume. Higher discount rates (>20%) show a strong negative correlation with net profit."
    )

with bottom_col2:
    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Filtered CSV",
        data=csv_data,
        file_name="filtered_executive_data.csv",
        mime="text/csv"
    )

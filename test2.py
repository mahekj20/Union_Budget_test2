import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(
    page_title="Budget Dashboard 2014–2025",
    page_icon="📊",
    layout="wide"
)

# -------------------- LOAD DATA --------------------
@st.cache_data
def load_data():
    df = pd.read_excel("Budget 2014-2025.xlsx")
    return df

df = load_data()

st.title("📊 Government Budget Dashboard (2014–2025)")
st.markdown("An interactive dashboard to explore plan & non-plan budget allocations.")

# -------------------- SIDEBAR FILTERS --------------------
st.sidebar.header("🔍 Filters")

years = sorted(df["Year"].unique())
selected_year = st.sidebar.selectbox("Select Year", years)

ministries = ["All Ministries"] + sorted(df["Ministry Name"].unique())
selected_ministry = st.sidebar.selectbox("Select Ministry", ministries)

# Filtered data
filtered = df[df["Year"] == selected_year]

if selected_ministry != "All Ministries":
    filtered = filtered[filtered["Ministry Name"] == selected_ministry]

# -------------------- KPIs --------------------
st.subheader("📌 Key Budget Highlights")

col1, col2, col3, col4 = st.columns(4)

total_plan = filtered["Total (Plan)"].sum()
total_non_plan = filtered["Total (Non-Plan)"].sum()
grand_total = filtered["Total Plan & Non-Plan"].sum()
top_ministry = filtered.loc[
    filtered["Total Plan & Non-Plan"].idxmax(), 
    "Ministry Name"
] if not filtered.empty else "N/A"

col1.metric("Total Plan Budget", f"₹ {total_plan:,.2f}")
col2.metric("Total Non-Plan Budget", f"₹ {total_non_plan:,.2f}")
col3.metric("Grand Total", f"₹ {grand_total:,.2f}")
col4.metric("Top-Spending Ministry", top_ministry)

st.markdown("---")

# -------------------- CHART 1: MINISTRY-WISE BAR CHART --------------------
st.subheader(f"🏛 Ministry-wise Total Budget — {selected_year}")

if not filtered.empty:
    bar = (
        alt.Chart(filtered)
        .mark_bar()
        .encode(
            x=alt.X("Ministry Name", sort="-y"),
            y="Total Plan & Non-Plan",
            tooltip=[
                "Ministry Name",
                "Total (Plan)",
                "Total (Non-Plan)",
                "Total Plan & Non-Plan"
            ]
        )
        .properties(height=400)
    )

    st.altair_chart(bar, use_container_width=True)
else:
    st.warning("No data available for this filter.")

# -------------------- CHART 2: PLAN VS NON-PLAN PIE --------------------
st.subheader(f"📘 Plan vs Non-Plan Allocation — {selected_year}")

pie_data = pd.DataFrame({
    "Category": ["Plan", "Non-Plan"],
    "Amount": [total_plan, total_non_plan]
})

pie = (
    alt.Chart(pie_data)
    .mark_arc()
    .encode(
        theta="Amount",
        color="Category",
        tooltip=["Category", "Amount"]
    )
)

st.altair_chart(pie, use_container_width=True)

# -------------------- CHART 3: TIME TREND --------------------
st.subheader("📈 Year-wise Budget Trend (Total Budget by Year)")

trend_df = df.groupby("Year")["Total Plan & Non-Plan"].sum().reset_index()

trend = (
    alt.Chart(trend_df)
    .mark_line(point=True)
    .encode(
        x="Year:O",
        y="Total Plan & Non-Plan:Q",
        tooltip=["Year", "Total Plan & Non-Plan"]
    )
)

st.altair_chart(trend, use_container_width=True)

# -------------------- DATA TABLE --------------------
st.subheader("📄 Filtered Data Table")
st.dataframe(filtered, use_container_width=True)

# -------------------- DOWNLOAD BUTTON --------------------
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv,
    file_name="filtered_budget_data.csv",
    mime="text/csv"
)

st.markdown("---")
st.caption("Built with Streamlit • Interactive Budget Dashboard 2014–2025")

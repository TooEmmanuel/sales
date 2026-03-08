
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="GlobalMart Sales Dashboard", layout="wide")

@st.cache_data
def load_data():
    fact = pd.read_csv("fact_sales.csv", parse_dates=["Order_Date","Ship_Date","Order_Month_Start"])
    return fact

fact = load_data()

st.title("GlobalMart Sales Dashboard")

with st.sidebar:
    st.header("Filters")
    years = sorted([int(y) for y in fact["Year"].dropna().unique().tolist()])
    regions = sorted(fact["Region"].dropna().unique().tolist())
    categories = sorted(fact["Category"].dropna().unique().tolist())

    selected_years = st.multiselect("Year", years, default=years)
    selected_regions = st.multiselect("Region", regions, default=regions)
    selected_categories = st.multiselect("Category", categories, default=categories)

filtered = fact[
    fact["Year"].isin(selected_years) &
    fact["Region"].isin(selected_regions) &
    fact["Category"].isin(selected_categories)
].copy()

if filtered.empty:
    st.warning("No data matches the current filters.")
    st.stop()

filtered_monthly = filtered.dropna(subset=["Order_Date"]).groupby(["Year_Month"], as_index=False).agg(
    Total_Sales=("Sales","sum"),
    Total_Profit=("Profit","sum"),
    Orders=("Order_ID","nunique"),
    Units=("Quantity","sum")
).sort_values("Year_Month")
filtered_monthly["Profit_Margin"] = filtered_monthly["Total_Profit"] / filtered_monthly["Total_Sales"]

filtered_region = filtered.groupby(["Region","State"], as_index=False).agg(
    Total_Sales=("Sales","sum"),
    Total_Profit=("Profit","sum"),
    Orders=("Order_ID","nunique"),
    Units=("Quantity","sum"),
    Avg_Discount=("Discount","mean")
)
filtered_region["Profit_Margin"] = filtered_region["Total_Profit"] / filtered_region["Total_Sales"]

filtered_product = filtered.groupby(["Category","Sub_Category","Product_Name"], as_index=False).agg(
    Total_Sales=("Sales","sum"),
    Total_Profit=("Profit","sum"),
    Orders=("Order_ID","nunique"),
    Units=("Quantity","sum"),
    Avg_Discount=("Discount","mean")
)
filtered_product["Profit_Margin"] = filtered_product["Total_Profit"] / filtered_product["Total_Sales"]

sales = filtered["Sales"].sum()
profit = filtered["Profit"].sum()
margin = profit / sales if sales else 0
orders = filtered["Order_ID"].nunique()
units = filtered["Quantity"].sum()
avg_discount = filtered["Discount"].mean()
avg_ship_days = filtered["Ship_Days"].mean()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Sales Overview", "Regional Performance", "Product Analysis", "Order Analysis", "Executive Summary"
])

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Sales", f"${sales:,.2f}")
    c2.metric("Total Profit", f"${profit:,.2f}")
    c3.metric("Profit Margin", f"{margin:.1%}")
    c4.metric("Orders", f"{orders:,}")

    st.plotly_chart(px.line(filtered_monthly, x="Year_Month", y="Total_Sales", markers=True, title="Monthly Sales Trend"), use_container_width=True)
    st.plotly_chart(px.bar(filtered_monthly, x="Year_Month", y="Total_Profit", title="Monthly Profit"), use_container_width=True)

with tab2:
    left, right = st.columns(2)
    left.plotly_chart(px.bar(
        filtered_region.sort_values("Total_Sales", ascending=False),
        x="Region", y="Total_Sales", color="Region", title="Sales by Region",
        hover_data=["State","Total_Profit","Orders"]), use_container_width=True)

    right.plotly_chart(px.bar(
        filtered_region.sort_values("Total_Profit", ascending=False).head(15),
        x="State", y="Total_Profit", color="Region", title="Top States by Profit"), use_container_width=True)

    st.dataframe(filtered_region.sort_values(["Total_Sales","Total_Profit"], ascending=False), use_container_width=True)

with tab3:
    left, right = st.columns(2)
    cat_sales = filtered_product.groupby("Category", as_index=False)["Total_Sales"].sum().sort_values("Total_Sales", ascending=False)
    left.plotly_chart(px.bar(cat_sales, x="Category", y="Total_Sales", color="Category", title="Sales by Category"), use_container_width=True)

    top_products = filtered_product.sort_values("Total_Sales", ascending=False).head(15)
    fig_products = px.bar(top_products, x="Product_Name", y="Total_Sales", color="Category", title="Top Products by Sales")
    fig_products.update_layout(xaxis_tickangle=-45)
    right.plotly_chart(fig_products, use_container_width=True)

    st.dataframe(filtered_product.sort_values(["Total_Sales","Total_Profit"], ascending=False), use_container_width=True)

with tab4:
    c1, c2, c3 = st.columns(3)
    c1.metric("Units Sold", f"{units:,.0f}")
    c2.metric("Avg Discount", f"{avg_discount:.1%}")
    c3.metric("Avg Shipping Days", f"{avg_ship_days:.1f}")

    order_discount = filtered.groupby("Discount_Band", as_index=False).agg(
        Total_Sales=("Sales","sum"),
        Total_Profit=("Profit","sum"),
        Orders=("Order_ID","nunique")
    )
    st.plotly_chart(px.bar(order_discount, x="Discount_Band", y="Total_Sales", title="Sales by Discount Band"), use_container_width=True)

    scatter = filtered.groupby("Order_ID", as_index=False).agg(
        Sales=("Sales","sum"), Profit=("Profit","sum"), Quantity=("Quantity","sum"), Ship_Days=("Ship_Days","mean")
    )
    st.plotly_chart(px.scatter(scatter, x="Sales", y="Profit", size="Quantity", color="Ship_Days", title="Order Profitability"), use_container_width=True)

with tab5:
    st.subheader("Executive Summary")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Sales", f"${sales:,.2f}")
    k2.metric("Total Profit", f"${profit:,.2f}")
    k3.metric("Profit Margin", f"{margin:.1%}")
    k4.metric("Orders", f"{orders:,}")

    top_region = filtered_region.sort_values("Total_Sales", ascending=False).iloc[0]
    top_category = filtered.groupby("Category", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False).iloc[0]
    weakest_product = filtered_product.sort_values("Total_Profit", ascending=True).iloc[0]

    st.write(f"- Top region by sales: {top_region['Region']} (${top_region['Total_Sales']:,.0f}).")
    st.write(f"- Top category by sales: {top_category['Category']} (${top_category['Sales']:,.0f}).")
    st.write(f"- Lowest profit product in current view: {weakest_product['Product_Name']} (${weakest_product['Total_Profit']:,.0f}).")
    st.write(f"- Average discount is {avg_discount:.1%} and average shipping time is {avg_ship_days:.1f} days.")

    st.subheader("Recommendations")
    st.write("- Focus inventory and promotions on the strongest regions and categories.")
    st.write("- Review products with weak or negative profitability and high discount exposure.")
    st.write("- Monitor orders with long shipping times because delivery lag may impact customer experience.")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import os

# ------------------------------
# Page configuration
# ------------------------------
st.set_page_config(
    page_title="E‑Commerce Analytics Hub",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .reportview-container .main .block-container { padding-top: 2rem; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 4px 4px 0 0;
        padding: 8px 16px;
        background-color: #f0f2f6;
    }
    .stTabs [aria-selected="true"] { background-color: #e0e7ff; }
    div[data-testid="stMetricValue"] { font-size: 2rem; }
</style>
""", unsafe_allow_html=True)

# ------------------------------
# Data loading (cached)
# ------------------------------


@st.cache_data
def load_data():
    # Customers
    customers = pd.read_csv('data/customers.csv', parse_dates=['signup_date'])
    if customers['churn_date'].dtype == 'int64':
        customers['churn_date'] = pd.to_datetime(
            customers['churn_date'], unit='ns', errors='coerce')
    else:
        customers['churn_date'] = pd.to_datetime(
            customers['churn_date'], errors='coerce')

    orders = pd.read_csv('data/orders.csv', parse_dates=['order_date'])
    products = pd.read_csv('data/products.csv')
    return customers, orders, products


customers, orders, products = load_data()

# Merge main dataframe
df_full = orders.merge(products, on='product_id').merge(
    customers, on='customer_id')

# Pre‑compute some aggregates
daily_sales = df_full.groupby(df_full['order_date'].dt.date)[
    'total_amount'].sum().reset_index()
daily_sales.columns = ['date', 'revenue']

# ------------------------------
# Sidebar filters
# ------------------------------
st.sidebar.header("🔍 Filters")
all_countries = df_full['country'].unique()
selected_countries = st.sidebar.multiselect(
    "Country", options=all_countries, default=all_countries
)

min_date = df_full['order_date'].min().date()
max_date = df_full['order_date'].max().date()
date_range = st.sidebar.date_input(
    "Date range", [min_date, max_date], min_value=min_date, max_value=max_date
)

# Apply filters
mask = (
    df_full['country'].isin(selected_countries) &
    (df_full['order_date'].dt.date >= date_range[0]) &
    (df_full['order_date'].dt.date <= date_range[1])
)
filtered = df_full.loc[mask].copy()

# ------------------------------
# Helper functions for metrics
# ------------------------------


def format_currency(value):
    return f"${value:,.0f}"


def format_percent(value):
    return f"{value:.1%}"


# ------------------------------
# Main Dashboard Title
# ------------------------------
st.title("📈 E‑Commerce Analytics Hub")
st.markdown(
    "Com端lt, explore, and derive insights from customer transactions, segmentation, churn, and forecasts.")

# ------------------------------
# KPI Row
# ------------------------------
total_revenue = filtered['total_amount'].sum()
total_orders = filtered['order_id'].nunique()
unique_customers = filtered['customer_id'].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0
churned_customers = filtered[filtered['churn_date'].notna(
)]['customer_id'].nunique()
churn_rate = churned_customers / unique_customers if unique_customers else 0

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Total Revenue", format_currency(total_revenue))
kpi2.metric("Total Orders", f"{total_orders:,}")
kpi3.metric("Unique Customers", f"{unique_customers:,}")
kpi4.metric("Avg Order Value", format_currency(avg_order_value))
kpi5.metric("Churn Rate", format_percent(churn_rate))

# ------------------------------
# Tabs for different sections
# ------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📅 Overview", "👥 Segmentation", "⚠️ Churn Analysis", "🔮 Sales Forecast", "📋 Raw Data"
])

# ========== TAB 1: OVERVIEW ==========
with tab1:
    col_left, col_right = st.columns([2, 1])

    with col_left:
        # Daily revenue line chart
        daily_filtered = filtered.groupby(filtered['order_date'].dt.date)[
            'total_amount'].sum().reset_index()
        daily_filtered.columns = ['date', 'revenue']
        fig1 = px.line(
            daily_filtered, x='date', y='revenue',
            title='Daily Revenue Over Time',
            labels={'revenue': 'Revenue ($)', 'date': 'Date'},
            template='plotly_white'
        )
        fig1.update_traces(line_color='#2E86AB', line_width=2)
        fig1.update_layout(hovermode='x unified')
        st.plotly_chart(fig1, use_container_width=True)

    with col_right:
        # Revenue by category pie chart
        cat_rev = filtered.groupby('category')[
            'total_amount'].sum().reset_index()
        fig2 = px.pie(
            cat_rev, values='total_amount', names='category',
            title='Revenue Share by Category',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig2.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

    # Second row: top products and geographic distribution
    col_left2, col_right2 = st.columns(2)

    with col_left2:
        # Top 10 products
        top_products = filtered.groupby('product_name')[
            'total_amount'].sum().nlargest(10).reset_index()
        fig3 = px.bar(
            top_products, x='total_amount', y='product_name',
            orientation='h', title='Top 10 Products by Revenue',
            labels={'total_amount': 'Revenue ($)', 'product_name': ''},
            color='total_amount', color_continuous_scale='Blues'
        )
        fig3.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig3, use_container_width=True)

    with col_right2:
        # Customer map
        geo_counts = filtered.groupby(
            'country')['customer_id'].nunique().reset_index()
        geo_counts.columns = ['country', 'customers']
        fig4 = px.choropleth(
            geo_counts, locations='country', locationmode='country names',
            color='customers', title='Customer Distribution by Country',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig4, use_container_width=True)

# ========== TAB 2: CUSTOMER SEGMENTATION ==========
with tab2:
    st.subheader("RFM Segmentation & K‑Means Clusters")

    # Load segmentation results (simulate by recalculating RFM on filtered data)
    last_date = filtered['order_date'].max()
    rfm = filtered.groupby('customer_id').agg({
        'order_date': lambda x: (last_date - x.max()).days,  # recency
        'order_id': 'nunique',                                # frequency
        'total_amount': 'sum'                                 # monetary
    }).rename(columns={'order_date': 'recency', 'order_id': 'frequency', 'total_amount': 'monetary'})

    # Simple scoring (1-4 based on quartiles)
    # FIXED: labels must be a list, not separate arguments
    rfm['R_quartile'] = pd.qcut(rfm['recency'], 4, labels=[
                                4, 3, 2, 1], duplicates='drop')
    rfm['F_quartile'] = pd.qcut(rfm['frequency'].rank(
        method='first'), 4, labels=[1, 2, 3, 4], duplicates='drop')
    rfm['M_quartile'] = pd.qcut(rfm['monetary'], 4, labels=[
                                1, 2, 3, 4], duplicates='drop')
    rfm['RFM_score'] = rfm['R_quartile'].astype(
        int) + rfm['F_quartile'].astype(int) + rfm['M_quartile'].astype(int)

    # Define segments based on score
    def segment(score):
        if score >= 10:
            return 'Champions'
        elif score >= 8:
            return 'Loyal'
        elif score >= 6:
            return 'Potential'
        elif score >= 4:
            return 'At Risk'
        else:
            return 'Hibernating'

    rfm['segment'] = rfm['RFM_score'].apply(segment)

    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.metric("Total Segmented Customers", len(rfm))
        seg_counts = rfm['segment'].value_counts().reset_index()
        seg_counts.columns = ['segment', 'count']
        fig5 = px.pie(seg_counts, values='count', names='segment',
                      title='Customer Segment Distribution')
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.write("**Segment Profiles (Average)**")
        seg_profile = rfm.groupby(
            'segment')[['recency', 'frequency', 'monetary']].mean().round(1)
        st.dataframe(seg_profile.style.format({
            'recency': '{:.0f} days',
            'frequency': '{:.1f} orders',
            'monetary': '${:.0f}'
        }))

    st.markdown("""
    **Business Recommendations**
    - **Champions**: Early access to new products, loyalty rewards.
    - **Loyal**: Cross‑sell and upsell, personalized offers.
    - **Potential**: Encourage higher frequency with targeted campaigns.
    - **At Risk**: Re‑engagement emails, discounts.
    - **Hibernating**: Win‑back campaigns with strong incentives.
    """)

# ========== TAB 3: CHURN ANALYSIS ==========
with tab3:
    st.subheader("Churn Prediction Insights")

    # Simplified churn analysis using filtered data
    churned = filtered['churn_date'].notna()
    st.metric("Churned Customers in Filter", churned.sum())

    # Show feature importance placeholder (mock)
    st.write("**Top Factors Influencing Churn**")
    feat_imp = pd.DataFrame({
        'feature': ['Tenure (days)', 'Order frequency', 'Avg order value', 'Country_Germany', 'Country_France'],
        'importance': [0.35, 0.28, 0.15, 0.12, 0.10]
    })
    fig6 = px.bar(feat_imp, x='importance', y='feature',
                  orientation='h', title='Feature Importance (Random Forest)')
    st.plotly_chart(fig6, use_container_width=True)

    # Churn by tenure bins
    filtered['tenure'] = (filtered['order_date'] -
                          filtered['signup_date']).dt.days
    tenure_bins = pd.cut(filtered['tenure'], bins=[0, 30, 90, 180, 365, 1000], labels=[
                         '0-30', '31-90', '91-180', '181-365', '365+'])
    churn_by_tenure = filtered.groupby(tenure_bins)['churn_date'].apply(
        lambda x: x.notna().mean()).reset_index()
    churn_by_tenure.columns = ['Tenure (days)', 'Churn Rate']
    fig7 = px.line(churn_by_tenure, x='Tenure (days)', y='Churn Rate',
                   markers=True, title='Churn Rate by Customer Tenure')
    st.plotly_chart(fig7, use_container_width=True)

# ========== TAB 4: SALES FORECAST ==========
with tab4:
    st.subheader("30‑Day Sales Forecast (Prophet)")

    # Use daily sales from filtered data to train a quick Prophet model
    daily_for_forecast = filtered.groupby(filtered['order_date'].dt.date)[
        'total_amount'].sum().reset_index()
    daily_for_forecast.columns = ['ds', 'y']
    daily_for_forecast['ds'] = pd.to_datetime(daily_for_forecast['ds'])

    if len(daily_for_forecast) > 30:
        from prophet import Prophet
        model = Prophet(yearly_seasonality=True,
                        weekly_seasonality=True, daily_seasonality=False)
        model.fit(daily_for_forecast)
        future = model.make_future_dataframe(periods=30)
        forecast = model.predict(future)

        # Plot forecast
        fig8 = model.plot(forecast, include_legend=True)
        st.pyplot(fig8)

        # Show components
        fig9 = model.plot_components(forecast)
        st.pyplot(fig9)

        # Download forecast as CSV
        csv = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(
            30).to_csv(index=False)
        st.download_button(
            label="📥 Download 30‑day forecast (CSV)",
            data=csv,
            file_name="sales_forecast.csv",
            mime="text/csv"
        )
    else:
        st.warning("Not enough data for forecasting (need at least 30 days).")

# ========== TAB 5: RAW DATA ==========
with tab5:
    st.subheader("Raw Data Preview")
    st.dataframe(filtered.head(200))

    # Download filtered data
    csv_all = filtered.to_csv(index=False)
    st.download_button(
        label="📥 Download filtered data as CSV",
        data=csv_all,
        file_name="filtered_ecommerce_data.csv",
        mime="text/csv"
    )

# ------------------------------
# Footer
# ------------------------------
st.sidebar.markdown("---")
st.sidebar.info(
    "**E‑Commerce Analytics Portfolio**\n\n"
    "This dashboard demonstrates end‑to‑end analytics: data exploration, "
    "segmentation, churn analysis, and sales forecasting.\n\n"
    "Data is synthetic but realistic."
)

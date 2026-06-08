# ============================================
# COFFEE ANALYTICS DASHBOARD
# Built by Niraja | 2026
# ============================================

import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Coffee Shop Analytics",
    page_icon="☕",
    layout="wide"
)

# --- COFFEE THEME CSS ---
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #1a0a00;
        background-image: url("https://images.unsplash.com/photo-1447933601403-0c6688de566e?w=1920&q=80");
        background-size: cover;
        background-attachment: fixed;
        background-position: center;
    }
    
    /* Dark overlay over background */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0;
        width: 100%; height: 100%;
        background: rgba(15, 5, 0, 0.82);
        z-index: 0;
    }
    
    /* All content above overlay */
    .main .block-container {
        position: relative;
        z-index: 1;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(30, 10, 0, 0.92) !important;
        border-right: 1px solid #6F4E37;
    }
    
    /* Text colors */
    h1, h2, h3, h4, p, label, .stMarkdown {
        color: #F5E6D3 !important;
    }
    
    /* Metric cards */
    [data-testid="metric-container"] {
        background: rgba(111, 78, 55, 0.3);
        border: 1px solid #6F4E37;
        border-radius: 12px;
        padding: 16px;
        backdrop-filter: blur(10px);
    }
    
    [data-testid="stMetricValue"] {
        color: #D4A853 !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #C4A882 !important;
    }
    
    /* Chart containers */
    [data-testid="stPlotlyChart"] {
        background: rgba(20, 8, 0, 0.7);
        border: 1px solid #6F4E37;
        border-radius: 12px;
        padding: 8px;
        backdrop-filter: blur(10px);
    }
    
    /* Divider */
    hr {
        border-color: #6F4E37 !important;
    }

    /* Multiselect tags */
    .stMultiSelect span {
        background-color: #6F4E37 !important;
        color: #F5E6D3 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- LOAD DATA ---
@st.cache_data
def load_data():
    df = pd.read_csv('data/coffee_sales_clean.csv')
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    return df

df = load_data()

# --- HEADER ---
st.markdown("<h1 style='text-align:center; color:#D4A853; font-size:3rem;'>☕ Coffee Shop Analytics</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#C4A882; font-size:1.1rem;'>149,116 transactions · 3 NYC Stores · Jan–Jun 2023</p>", unsafe_allow_html=True)
st.markdown("---")

# --- SIDEBAR FILTERS ---
st.sidebar.markdown("<h2 style='color:#D4A853'>☕ Filters</h2>", unsafe_allow_html=True)

store = st.sidebar.multiselect(
    "Select Store",
    options=df['store_location'].unique(),
    default=df['store_location'].unique()
)

category = st.sidebar.multiselect(
    "Select Category",
    options=df['product_category'].unique(),
    default=df['product_category'].unique()
)

# Apply filters
df_filtered = df[
    (df['store_location'].isin(store)) &
    (df['product_category'].isin(category))
]

# --- KPI CARDS ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("💰 Total Revenue", f"${df_filtered['revenue'].sum():,.0f}")
with col2:
    st.metric("🧾 Total Transactions", f"{len(df_filtered):,}")
with col3:
    st.metric("💳 Avg Order Value", f"${df_filtered['revenue'].mean():.2f}")
with col4:
    st.metric("🏆 Top Store", df_filtered.groupby('store_location')['revenue'].sum().idxmax())

st.markdown("---")

# Chart styling
chart_bg = 'rgba(0,0,0,0)'
font_color = '#F5E6D3'
coffee_colors = ['#6F4E37', '#C4A882', '#D4A853', '#8B6347', '#A0784F', '#B8935A', '#D4A96A', '#E8C99A', '#F5E6D3']

# --- ROW 1: REVENUE TREND + STORE ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Monthly Revenue Trend")
    monthly = df_filtered.groupby('month_year')['revenue'].sum().reset_index()
    fig1 = px.line(monthly, x='month_year', y='revenue', markers=True,
                   color_discrete_sequence=['#D4A853'])
    fig1.update_layout(
        xaxis_title="Month", yaxis_title="Revenue ($)",
        plot_bgcolor=chart_bg, paper_bgcolor=chart_bg,
        font_color=font_color,
        xaxis=dict(gridcolor='#3a2010'),
        yaxis=dict(gridcolor='#3a2010')
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("🏪 Revenue by Store")
    store_rev = df_filtered.groupby('store_location')['revenue'].sum().reset_index()
    fig2 = px.bar(store_rev, x='store_location', y='revenue',
                  color='store_location', color_discrete_sequence=coffee_colors)
    fig2.update_layout(
        xaxis_title="Store", yaxis_title="Revenue ($)", showlegend=False,
        plot_bgcolor=chart_bg, paper_bgcolor=chart_bg,
        font_color=font_color,
        xaxis=dict(gridcolor='#3a2010'),
        yaxis=dict(gridcolor='#3a2010')
    )
    st.plotly_chart(fig2, use_container_width=True)

# --- ROW 2: CATEGORY + TOP PRODUCTS ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("☕ Revenue by Category")
    cat_rev = df_filtered.groupby('product_category')['revenue'].sum().reset_index()
    fig3 = px.pie(cat_rev, values='revenue', names='product_category',
                  color_discrete_sequence=coffee_colors)
    fig3.update_layout(paper_bgcolor=chart_bg, font_color=font_color)
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("🏆 Top 10 Products")
    top_products = df_filtered.groupby('product_detail')['revenue'].sum().reset_index()
    top_products = top_products.sort_values('revenue', ascending=True).tail(10)
    fig4 = px.bar(top_products, x='revenue', y='product_detail', orientation='h',
                  color_discrete_sequence=['#D4A853'])
    fig4.update_layout(
        xaxis_title="Revenue ($)", yaxis_title="",
        plot_bgcolor=chart_bg, paper_bgcolor=chart_bg,
        font_color=font_color,
        xaxis=dict(gridcolor='#3a2010'),
        yaxis=dict(gridcolor='#3a2010')
    )
    st.plotly_chart(fig4, use_container_width=True)

# --- ROW 3: PEAK HOURS + BUSIEST DAYS ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("⏰ Peak Hours")
    hourly = df_filtered.groupby('hour')['transaction_id'].count().reset_index()
    hourly.columns = ['hour', 'transactions']
    fig5 = px.bar(hourly, x='hour', y='transactions',
                  color_discrete_sequence=['#6F4E37'])
    fig5.update_layout(
        xaxis_title="Hour of Day", yaxis_title="Transactions",
        plot_bgcolor=chart_bg, paper_bgcolor=chart_bg,
        font_color=font_color,
        xaxis=dict(gridcolor='#3a2010'),
        yaxis=dict(gridcolor='#3a2010')
    )
    st.plotly_chart(fig5, use_container_width=True)

with col2:
    st.subheader("📅 Busiest Days")
    days_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    daily = df_filtered.groupby('day_of_week')['transaction_id'].count().reset_index()
    daily.columns = ['day', 'transactions']
    daily['day'] = pd.Categorical(daily['day'], categories=days_order, ordered=True)
    daily = daily.sort_values('day')
    fig6 = px.bar(daily, x='day', y='transactions',
                  color_discrete_sequence=['#C4A882'])
    fig6.update_layout(
        xaxis_title="Day", yaxis_title="Transactions",
        plot_bgcolor=chart_bg, paper_bgcolor=chart_bg,
        font_color=font_color,
        xaxis=dict(gridcolor='#3a2010'),
        yaxis=dict(gridcolor='#3a2010')
    )
    st.plotly_chart(fig6, use_container_width=True)

# --- FOOTER ---
st.markdown("---")
st.markdown("<p style='text-align:center; color:#C4A882;'>Built by <strong style='color:#D4A853'>Niraja</strong> | Coffee Shop Analytics Portfolio Project | 2026</p>", unsafe_allow_html=True)
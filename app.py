import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import time
from data_generator import BusinessEngine

# ==================================================
# STREAMLIT CONFIGURATION
# ==================================================
st.set_page_config(
    page_title="Corporate Financial Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# INDIA GEOGRAPHIC MASTER DATA
# ==================================================
OUTLETS = {
    "Mumbai": ("Maharashtra", 19.0760, 72.8777),
    "Pune": ("Maharashtra", 18.5204, 73.8567),
    "Delhi": ("Delhi", 28.6139, 77.2090),
    "Bengaluru": ("Karnataka", 12.9716, 77.5946),
    "Chennai": ("Tamil Nadu", 13.0827, 80.2707),
    "Hyderabad": ("Telangana", 17.3850, 78.4867),
    "Kolkata": ("West Bengal", 22.5726, 88.3639),
    "Ahmedabad": ("Gujarat", 23.0225, 72.5714),
    "Jaipur": ("Rajasthan", 26.9124, 75.7873),
    "Kochi": ("Kerala", 9.9312, 76.2673),
}

# ==================================================
# BUSINESS SIMULATION ENGINE
# ==================================================
class CorporateDataEngine:
    """
    Enterprise-grade financial data simulator
    Generates realistic revenue and expense transactions
    """
    
    def __init__(self):
        self.revenue_data = pd.DataFrame()
        self.expense_data = pd.DataFrame()
        self.budget_data = self._initialize_budgets()
        
    def _initialize_budgets(self):
        """Initialize departmental budgets"""
        budgets = []
        departments = ["Sales", "IT", "Operations", "Marketing"]
        
        for dept in departments:
            budgets.append({
                "department": dept,
                "revenue_budget": np.random.randint(80000, 1500000),
                "expense_budget": np.random.randint(40000, 800000)
            })
        
        return pd.DataFrame(budgets)
    
    def generate_transactions(self, num_months=12):
        """
        Generate realistic financial transactions spanning multiple months
        """
        base_date = datetime.now() - relativedelta(months=num_months)
        
        revenue_records = []
        expense_records = []
        
        departments = ["Sales", "IT", "Operations", "Marketing"]
        products = ["SaaS Platform", "Consulting Services", "Training", "Support"]
        expense_categories = ["Salaries", "Rent", "Software Tools", "Marketing", "Travel", "Utilities"]
        
        for month_offset in range(num_months):
            current_date = base_date + relativedelta(months=month_offset)
            
            # Revenue transactions (150-200 per month)
            num_rev_trans = np.random.randint(150, 200)
            for _ in range(num_rev_trans):
                revenue_records.append({
                    "time": current_date + timedelta(days=np.random.randint(0, 28)),
                    "department": np.random.choice(departments),
                    "product": np.random.choice(products),
                    "outlet": np.random.choice(list(OUTLETS.keys())),
                    "amount": float(np.random.randint(15000, 85000))
                })
            
            # Expense transactions (100-150 per month)
            num_exp_trans = np.random.randint(10, 150)
            for _ in range(num_exp_trans):
                expense_records.append({
                    "time": current_date + timedelta(days=np.random.randint(0, 28)),
                    "department": np.random.choice(departments),
                    "category": np.random.choice(expense_categories),
                    "outlet": np.random.choice(list(OUTLETS.keys())),
                    "amount": float(np.random.randint(800, 50000)),
                    "type": np.random.choice(["Fixed", "Variable"])
                })
        
        self.revenue_data = pd.DataFrame(revenue_records)
        self.expense_data = pd.DataFrame(expense_records)
        
        # Enrich with dimensional attributes
        self._enrich_dimensions()
    
    def _enrich_dimensions(self):
        """
        Add dimensional attributes for analytics
        """
        for df in [self.revenue_data, self.expense_data]:
            if not df.empty:
                df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
                df["state"] = df["outlet"].map(lambda x: OUTLETS.get(x, ("Unknown", 0, 0))[0])
                df["lat"] = df["outlet"].map(lambda x: OUTLETS.get(x, ("Unknown", 0, 0))[1])
                df["lon"] = df["outlet"].map(lambda x: OUTLETS.get(x, ("Unknown", 0, 0))[2])
                df["year"] = df["time"].dt.year
                df["quarter"] = df["time"].dt.quarter
                df["month"] = df["time"].dt.month
                df["year_month"] = df["time"].dt.to_period("M").astype(str)
                df["year_quarter"] = df["time"].dt.to_period("Q").astype(str)

# ==================================================
# ANALYTICS ENGINE
# ==================================================
class FinancialAnalytics:
    """
    Advanced financial analytics and KPI calculations
    """
    
    @staticmethod
    def calculate_kpis(revenue_df, expense_df):
        """Calculate executive KPIs"""
        total_revenue = float(revenue_df["amount"].sum()) if not revenue_df.empty else 0.0
        total_expense = float(expense_df["amount"].sum()) if not expense_df.empty else 0.0
        profit = total_revenue - total_expense
        margin = (profit / total_revenue * 100) if total_revenue > 0 else 0.0
        
        return {
            "revenue": total_revenue,
            "expense": total_expense,
            "profit": profit,
            "margin": margin
        }
    
    @staticmethod
    def calculate_growth(df, metric_col, time_col, period_type="M"):
        """
        Calculate period-over-period growth
        period_type: 'M' (month), 'Q' (quarter), 'Y' (year)
        """
        if df.empty:
            return pd.DataFrame()
        
        df = df.copy()
        df["period"] = df[time_col].dt.to_period(period_type).astype(str)
        
        period_metrics = df.groupby("period")[metric_col].sum().reset_index()
        period_metrics = period_metrics.sort_values("period")
        
        if len(period_metrics) > 1:
            period_metrics["growth_pct"] = period_metrics[metric_col].pct_change() * 100
        else:
            period_metrics["growth_pct"] = 0.0
        
        return period_metrics
    
    @staticmethod
    def detect_anomalies(series, threshold=2.0):
        """
        Detect anomalies using z-score method
        """
        if len(series) < 3:
            return pd.Series([False] * len(series), index=series.index)
        
        mean = series.mean()
        std = series.std()
        
        if std == 0:
            return pd.Series([False] * len(series), index=series.index)
        
        z_scores = np.abs((series - mean) / std)
        return z_scores > threshold
    
    @staticmethod
    def calculate_variance(actual, budget):
        """Calculate budget variance"""
        if budget == 0:
            return 0.0
        return ((actual - budget) / budget) * 100

# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================
# Force re-initialization if old engine structure exists or if it's not BusinessEngine
if "engine" not in st.session_state or not hasattr(st.session_state.engine, 'revenue_data') or not isinstance(st.session_state.engine, BusinessEngine):
    st.session_state.engine = BusinessEngine()
    st.session_state.filters_applied = False

engine = st.session_state.engine
analytics = FinancialAnalytics()

# ==================================================
# SIDEBAR FILTERS
# ==================================================
st.sidebar.title("🎯 Executive Filters")

# Get filter data
revenue_df = engine.revenue_data.copy()
expense_df = engine.expense_data.copy()

if not revenue_df.empty and not expense_df.empty:
    
    # Year filter
    available_years = sorted(revenue_df["year"].unique())
    selected_year = st.sidebar.multiselect(
        "Year",
        options=available_years,
        default=available_years
    )
    
    # Month filter
    available_months = sorted(revenue_df["month"].unique())
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    selected_months = st.sidebar.multiselect(
        "Month",
        options=available_months,
        format_func=lambda x: month_names[x-1],
        default=available_months
    )
    
    # Department filter
    all_departments = sorted(set(revenue_df["department"].unique()) | set(expense_df["department"].unique()))
    selected_departments = st.sidebar.multiselect(
        "Department",
        options=all_departments,
        default=all_departments
    )
    
    # Product filter
    available_products = sorted(revenue_df["product"].unique())
    selected_products = st.sidebar.multiselect(
        "Product",
        options=available_products,
        default=available_products
    )
    
    # State filter
    available_states = sorted(revenue_df["state"].unique())
    selected_states = st.sidebar.multiselect(
        "State",
        options=available_states,
        default=available_states
    )
    
    # Apply filters
    revenue_df = revenue_df[
        (revenue_df["year"].isin(selected_year)) &
        (revenue_df["month"].isin(selected_months)) &
        (revenue_df["department"].isin(selected_departments)) &
        (revenue_df["product"].isin(selected_products)) &
        (revenue_df["state"].isin(selected_states))
    ]
    
    expense_df = expense_df[
        (expense_df["year"].isin(selected_year)) &
        (expense_df["month"].isin(selected_months)) &
        (expense_df["department"].isin(selected_departments)) &
        (expense_df["state"].isin(selected_states))
    ]

# ==================================================
# HEADER
# ==================================================
st.title("📊 Corporate Financial Intelligence Dashboard")
st.markdown("**Executive Financial Performance & Analytics**")

st.divider()

# ==================================================
# EXECUTIVE KPI CARDS
# ==================================================
if not revenue_df.empty and not expense_df.empty:
    with st.spinner("Calculating KPIs..."):
        kpis = analytics.calculate_kpis(revenue_df, expense_df)

    # Calculate deltas based on historical comparison
    current_period = revenue_df["year_month"].max()
    prev_revenue = engine.revenue_data[
        engine.revenue_data["year_month"] < current_period
    ].tail(len(revenue_df) // 2)
    prev_expense = engine.expense_data[
        engine.expense_data["year_month"] < current_period
    ].tail(len(expense_df) // 2)

    prev_kpis = analytics.calculate_kpis(prev_revenue, prev_expense)

    delta_rev = kpis["revenue"] - prev_kpis["revenue"]
    delta_exp = kpis["expense"] - prev_kpis["expense"]
    delta_profit = kpis["profit"] - prev_kpis["profit"]
    delta_margin = kpis["margin"] - prev_kpis["margin"]

    delta_rev_pct = (delta_rev / prev_kpis["revenue"] * 100) if prev_kpis["revenue"] > 0 else 0
    delta_exp_pct = (delta_exp / prev_kpis["expense"] * 100) if prev_kpis["expense"] > 0 else 0
    delta_profit_pct = (delta_profit / abs(prev_kpis["profit"]) * 100) if prev_kpis["profit"] != 0 else 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "💰 Total Revenue",
            f"₹ {kpis['revenue']:,.0f}",
            f"{delta_rev_pct:+.1f}%",
            delta_color="normal"
        )

    with col2:
        st.metric(
            "💸 Total Expenses",
            f"₹ {kpis['expense']:,.0f}",
            f"{delta_exp_pct:+.1f}%",
            delta_color="inverse"
        )

    with col3:
        st.metric(
            "📈 Net Profit",
            f"₹ {kpis['profit']:,.0f}",
            f"{delta_profit_pct:+.1f}%",
            delta_color="normal"
        )

    with col4:
        st.metric(
            "📊 Profit Margin",
            f"{kpis['margin']:.2f}%",
            f"{delta_margin:+.2f}pp",
            delta_color="normal"
        )
    
    st.divider()
    
    # ==================================================
    # BUDGET VS ACTUAL ANALYSIS
    # ==================================================
    st.subheader("💼 Budget vs Actual Performance")

    with st.spinner("Analyzing budget performance..."):
        dept_revenue = revenue_df.groupby("department")["amount"].sum().reset_index()
        dept_expense = expense_df.groupby("department")["amount"].sum().reset_index()
    
    budget_comparison = engine.budget_data.merge(dept_revenue, on="department", how="left")
    budget_comparison = budget_comparison.merge(dept_expense, on="department", how="left", suffixes=("_rev", "_exp"))
    budget_comparison = budget_comparison.fillna(0)
    
    budget_comparison["revenue_variance"] = budget_comparison.apply(
        lambda row: analytics.calculate_variance(row["amount_rev"], row["revenue_budget"]), axis=1
    )
    budget_comparison["expense_variance"] = budget_comparison.apply(
        lambda row: analytics.calculate_variance(row["amount_exp"], row["expense_budget"]), axis=1
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_budget_rev = go.Figure()
        fig_budget_rev.add_trace(go.Bar(
            name="Budget",
            x=budget_comparison["department"],
            y=budget_comparison["revenue_budget"],
            marker_color="#90EE90"
        ))
        fig_budget_rev.add_trace(go.Bar(
            name="Actual",
            x=budget_comparison["department"],
            y=budget_comparison["amount_rev"],
            marker_color="#228B22"
        ))
        fig_budget_rev.update_layout(
            title="Revenue: Budget vs Actual",
            barmode="group",
            height=350,
            yaxis_title="Amount (₹)"
        )
        st.plotly_chart(fig_budget_rev, width='stretch')
    
    with col2:
        fig_budget_exp = go.Figure()
        fig_budget_exp.add_trace(go.Bar(
            name="Budget",
            x=budget_comparison["department"],
            y=budget_comparison["expense_budget"],
            marker_color="#FFB6C6"
        ))
        fig_budget_exp.add_trace(go.Bar(
            name="Actual",
            x=budget_comparison["department"],
            y=budget_comparison["amount_exp"],
            marker_color="#DC143C"
        ))
        fig_budget_exp.update_layout(
            title="Expenses: Budget vs Actual",
            barmode="group",
            height=350,
            yaxis_title="Amount (₹)"
        )
        st.plotly_chart(fig_budget_exp, width='stretch')
    
    # Variance summary
    st.markdown("#### 📋 Variance Summary")
    variance_display = budget_comparison[["department", "revenue_variance", "expense_variance"]].copy()
    variance_display["revenue_variance"] = variance_display["revenue_variance"].apply(lambda x: f"{x:+.1f}%")
    variance_display["expense_variance"] = variance_display["expense_variance"].apply(lambda x: f"{x:+.1f}%")
    variance_display.columns = ["Department", "Revenue Variance", "Expense Variance"]
    st.dataframe(variance_display, width='stretch', hide_index=True)
    
    st.divider()
    
    # ==================================================
    # TIME SERIES ANALYSIS
    # ==================================================
    st.subheader("📅 Financial Trends & Growth Analysis")

    time_granularity = st.radio(
        "Time Period",
        ["Monthly", "Quarterly"],
        horizontal=True
    )

    period_type = "M" if time_granularity == "Monthly" else "Q"
    time_col = "year_month" if time_granularity == "Monthly" else "year_quarter"

    with st.spinner("Analyzing time series trends..."):
        # Aggregate by time period
        revenue_trend = revenue_df.groupby(time_col)["amount"].sum().reset_index()
        expense_trend = expense_df.groupby(time_col)["amount"].sum().reset_index()

        revenue_trend = revenue_trend.sort_values(time_col)
        expense_trend = expense_trend.sort_values(time_col)

        # Calculate growth
        if len(revenue_trend) > 1:
            revenue_trend["growth_pct"] = revenue_trend["amount"].pct_change() * 100
        if len(expense_trend) > 1:
            expense_trend["growth_pct"] = expense_trend["amount"].pct_change() * 100

        # Detect anomalies
        if len(revenue_trend) >= 3:
            revenue_trend["is_anomaly"] = analytics.detect_anomalies(revenue_trend["amount"])
        else:
            revenue_trend["is_anomaly"] = False
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_rev_trend = go.Figure()
        
        # Main line
        fig_rev_trend.add_trace(go.Scatter(
            x=revenue_trend[time_col],
            y=revenue_trend["amount"],
            mode="lines+markers",
            name="Revenue",
            line=dict(color="#228B22", width=3),
            marker=dict(size=8)
        ))
        
        # Highlight anomalies
        if "is_anomaly" in revenue_trend.columns:
            anomalies = revenue_trend[revenue_trend["is_anomaly"]]
            if not anomalies.empty:
                fig_rev_trend.add_trace(go.Scatter(
                    x=anomalies[time_col],
                    y=anomalies["amount"],
                    mode="markers",
                    name="Anomaly",
                    marker=dict(size=14, color="orange", symbol="diamond")
                ))
        
        fig_rev_trend.update_layout(
            title=f"Revenue Trend ({time_granularity})",
            xaxis_title="Period",
            yaxis_title="Revenue (₹)",
            height=400,
            hovermode="x unified"
        )
        st.plotly_chart(fig_rev_trend, width='stretch')
    
    with col2:
        fig_exp_trend = go.Figure()
        fig_exp_trend.add_trace(go.Scatter(
            x=expense_trend[time_col],
            y=expense_trend["amount"],
            mode="lines+markers",
            name="Expenses",
            line=dict(color="#DC143C", width=3),
            marker=dict(size=8)
        ))
        fig_exp_trend.update_layout(
            title=f"Expense Trend ({time_granularity})",
            xaxis_title="Period",
            yaxis_title="Expenses (₹)",
            height=400,
            hovermode="x unified"
        )
        st.plotly_chart(fig_exp_trend, width='stretch')
    
    # Growth metrics
    col1, col2, col3 = st.columns(3)
    
    if len(revenue_trend) > 1:
        avg_revenue_growth = revenue_trend["growth_pct"].mean()
        col1.metric("Avg Revenue Growth", f"{avg_revenue_growth:.2f}%")
    
    if len(expense_trend) > 1:
        avg_expense_growth = expense_trend["growth_pct"].mean()
        col2.metric("Avg Expense Growth", f"{avg_expense_growth:.2f}%", delta_color="inverse")
    
    expense_to_revenue = (kpis["expense"] / kpis["revenue"] * 100) if kpis["revenue"] > 0 else 0
    col3.metric("Expense-to-Revenue Ratio", f"{expense_to_revenue:.2f}%")
    
    st.divider()
    
    # ==================================================
    # GEOGRAPHIC INTELLIGENCE
    # ==================================================
    st.subheader("🗺️ Geographic Performance Analysis")

    map_metric = st.radio(
        "Map Metric",
        ["Profit", "Revenue", "Expenses"],
        horizontal=True
    )

    with st.spinner("Analyzing geographic performance..."):
        # Aggregate by location
        geo_revenue = revenue_df.groupby(["outlet", "state", "lat", "lon"], as_index=False)["amount"].sum()
        geo_expense = expense_df.groupby(["outlet", "state", "lat", "lon"], as_index=False)["amount"].sum()
    
    geo_data = geo_revenue.merge(
        geo_expense,
        on=["outlet", "state", "lat", "lon"],
        how="outer",
        suffixes=("_rev", "_exp")
    ).fillna(0)
    
    geo_data["profit"] = geo_data["amount_rev"] - geo_data["amount_exp"]
    
    # Select metric for visualization
    if map_metric == "Profit":
        geo_data["metric"] = geo_data["profit"]
        color_scale = "RdYlGn"
    elif map_metric == "Revenue":
        geo_data["metric"] = geo_data["amount_rev"]
        color_scale = "Greens"
    else:
        geo_data["metric"] = geo_data["amount_exp"]
        color_scale = "Reds"
    
    geo_data["metric"] = pd.to_numeric(geo_data["metric"], errors="coerce")
    
    # Calculate bubble size
    if geo_data["metric"].abs().max() > 0:
        geo_data["size"] = (geo_data["metric"].abs() / geo_data["metric"].abs().max()) * 40 + 10
    else:
        geo_data["size"] = 10
    
    # Loss hotspot alerts
    loss_locations = geo_data[geo_data["profit"] < 0]
    if not loss_locations.empty:
        st.warning(f"⚠️ **{len(loss_locations)} Loss-Making Locations Detected:** {', '.join(loss_locations['outlet'].tolist())}")
    
    # Interactive map
    fig_map = px.scatter_map(
        geo_data,
        lat="lat",
        lon="lon",
        size="size",
        color="metric",
        hover_name="outlet",
        hover_data={
            "state": True,
            "amount_rev": ":,.0f",
            "amount_exp": ":,.0f",
            "profit": ":,.0f",
            "lat": False,
            "lon": False,
            "size": False,
            "metric": False
        },
        zoom=3.8,
        size_max=45,
        color_continuous_scale=color_scale,
        map_style="carto-darkmatter",
        title=f"India {map_metric} Heatmap"
    )
    
    fig_map.update_traces(cluster=dict(enabled=True))
    fig_map.update_layout(height=600)
    st.plotly_chart(fig_map, width='stretch')
    
    # State-level choropleth
    st.markdown("#### 🏛️ State-Level Performance Overview")
    
    state_metrics = geo_data.groupby("state", as_index=False).agg({
        "amount_rev": "sum",
        "amount_exp": "sum",
        "profit": "sum"
    })
    
    # India GeoJSON is complex, using bar chart for clarity
    fig_state = go.Figure()
    fig_state.add_trace(go.Bar(
        name="Revenue",
        x=state_metrics["state"],
        y=state_metrics["amount_rev"],
        marker_color="#228B22"
    ))
    fig_state.add_trace(go.Bar(
        name="Expenses",
        x=state_metrics["state"],
        y=state_metrics["amount_exp"],
        marker_color="#DC143C"
    ))
    fig_state.update_layout(
        title="State-wise Financial Performance",
        barmode="group",
        height=400,
        xaxis_title="State",
        yaxis_title="Amount (₹)"
    )
    st.plotly_chart(fig_state, width='stretch')
    
    st.divider()
    
    # ==================================================
    # DRILL-DOWN ANALYSIS
    # ==================================================
    st.subheader("🔍 Drill-Down Analysis")

    drill_level = st.selectbox(
        "Select Drill-Down Level",
        ["None", "State", "City", "Department"]
    )

    if drill_level != "None":
        if drill_level == "State":
            drill_options = sorted(geo_data["state"].unique())
            selected_drill = st.selectbox("Select State", drill_options)

            drill_rev = revenue_df[revenue_df["state"] == selected_drill]
            drill_exp = expense_df[expense_df["state"] == selected_drill]

        elif drill_level == "City":
            drill_options = sorted(geo_data["outlet"].unique())
            selected_drill = st.selectbox("Select City", drill_options)

            drill_rev = revenue_df[revenue_df["outlet"] == selected_drill]
            drill_exp = expense_df[expense_df["outlet"] == selected_drill]

        else:  # Department
            drill_options = sorted(revenue_df["department"].unique())
            selected_drill = st.selectbox("Select Department", drill_options)

            drill_rev = revenue_df[revenue_df["department"] == selected_drill]
            drill_exp = expense_df[expense_df["department"] == selected_drill]

        if not drill_rev.empty or not drill_exp.empty:
            st.markdown(f"#### 📍 {selected_drill} – Detailed Financial Breakdown")

            with st.spinner("Analyzing drill-down data..."):
                drill_kpis = analytics.calculate_kpis(drill_rev, drill_exp)

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Revenue", f"₹ {drill_kpis['revenue']:,.0f}")
            col2.metric("Expenses", f"₹ {drill_kpis['expense']:,.0f}")
            col3.metric("Profit", f"₹ {drill_kpis['profit']:,.0f}")
            col4.metric("Margin", f"{drill_kpis['margin']:.2f}%")

            # Drill-down trend
            drill_trend = drill_rev.groupby("year_month")["amount"].sum().reset_index()
            drill_trend = drill_trend.sort_values("year_month")

            fig_drill_trend = px.line(
                drill_trend,
                x="year_month",
                y="amount",
                title=f"{selected_drill} - Monthly Revenue Trend",
                markers=True
            )
            fig_drill_trend.update_traces(line_color="#228B22", line_width=3)
            fig_drill_trend.update_layout(
                xaxis_title="Month",
                yaxis_title="Revenue (₹)",
                height=350
            )
            st.plotly_chart(fig_drill_trend, width='stretch')

            # Breakdown by category
            col1, col2 = st.columns(2)

            with col1:
                if drill_level != "Department" and not drill_rev.empty:
                    dept_breakdown = drill_rev.groupby("department")["amount"].sum().reset_index()
                    fig_dept = px.pie(
                        dept_breakdown,
                        names="department",
                        values="amount",
                        title="Revenue by Department"
                    )
                    st.plotly_chart(fig_dept, width='stretch')

            with col2:
                if not drill_exp.empty:
                    cat_breakdown = drill_exp.groupby("category")["amount"].sum().reset_index()
                    fig_cat = px.pie(
                        cat_breakdown,
                        names="category",
                        values="amount",
                        title="Expenses by Category"
                    )
                    st.plotly_chart(fig_cat, width='stretch')
    
    st.divider()
    
    # ==================================================
    # DEPARTMENTAL PERFORMANCE
    # ==================================================
    st.subheader("🏢 Departmental Performance Matrix")

    with st.spinner("Analyzing departmental performance..."):
        dept_revenue = revenue_df.groupby("department")["amount"].sum().reset_index()
        dept_expense = expense_df.groupby("department")["amount"].sum().reset_index()
    
    dept_performance = dept_revenue.merge(dept_expense, on="department", how="outer", suffixes=("_rev", "_exp"))
    dept_performance = dept_performance.fillna(0)
    dept_performance["profit"] = dept_performance["amount_rev"] - dept_performance["amount_exp"]
    dept_performance["margin"] = (dept_performance["profit"] / dept_performance["amount_rev"] * 100).fillna(0)
    dept_performance["revenue_per_outlet"] = dept_performance["amount_rev"] / len(OUTLETS)
    
    # Display table
    display_df = dept_performance.copy()
    display_df["amount_rev"] = display_df["amount_rev"].apply(lambda x: f"₹ {x:,.0f}")
    display_df["amount_exp"] = display_df["amount_exp"].apply(lambda x: f"₹ {x:,.0f}")
    display_df["profit"] = display_df["profit"].apply(lambda x: f"₹ {x:,.0f}")
    display_df["margin"] = display_df["margin"].apply(lambda x: f"{x:.2f}%")
    display_df.columns = ["Department", "Revenue", "Expenses", "Profit", "Margin (%)", "Revenue/Outlet"]
    
    st.dataframe(
        display_df[["Department", "Revenue", "Expenses", "Profit", "Margin (%)"]],
        width='stretch',
        hide_index=True
    )
    
    # Department comparison chart
    fig_dept_compare = go.Figure()
    fig_dept_compare.add_trace(go.Bar(
        name="Revenue",
        x=dept_performance["department"],
        y=dept_performance["amount_rev"],
        marker_color="#228B22"
    ))
    fig_dept_compare.add_trace(go.Bar(
        name="Expenses",
        x=dept_performance["department"],
        y=dept_performance["amount_exp"],
        marker_color="#DC143C"
    ))
    fig_dept_compare.add_trace(go.Scatter(
        name="Profit",
        x=dept_performance["department"],
        y=dept_performance["profit"],
        mode="lines+markers",
        marker=dict(size=12, color="#1E90FF"),
        line=dict(width=3),
        yaxis="y2"
    ))
    fig_dept_compare.update_layout(
        title="Departmental Financial Performance",
        barmode="group",
        height=450,
        yaxis=dict(title="Revenue & Expenses (₹)"),
        yaxis2=dict(title="Profit (₹)", overlaying="y", side="right"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_dept_compare, width='stretch')
    
    st.divider()
    
    # ==================================================
    # PRODUCT & CATEGORY ANALYSIS
    # ==================================================
    st.subheader("📦 Product & Expense Category Analysis")

    with st.spinner("Analyzing product and category performance..."):
        col1, col2 = st.columns(2)

        with col1:
            product_revenue = revenue_df.groupby("product")["amount"].sum().reset_index()
            product_revenue = product_revenue.sort_values("amount", ascending=False)

            fig_product = px.bar(
                product_revenue,
                x="amount",
                y="product",
                orientation="h",
                title="Revenue by Product/Service",
                color="amount",
                color_continuous_scale="Greens"
            )
            fig_product.update_layout(
                xaxis_title="Revenue (₹)",
                yaxis_title="Product",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_product, width='stretch')

        with col2:
            expense_category = expense_df.groupby("category")["amount"].sum().reset_index()
            expense_category = expense_category.sort_values("amount", ascending=False)

            fig_category = px.bar(
                expense_category,
                x="amount",
                y="category",
                orientation="h",
                title="Expenses by Category",
                color="amount",
                color_continuous_scale="Reds"
            )
            fig_category.update_layout(
                xaxis_title="Expenses (₹)",
                yaxis_title="Category",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig_category, width='stretch')
    
    # Fixed vs Variable expenses
    if "type" in expense_df.columns:
        expense_type = expense_df.groupby("type")["amount"].sum().reset_index()
        
        fig_expense_type = px.pie(
            expense_type,
            names="type",
            values="amount",
            title="Fixed vs Variable Expenses",
            color_discrete_map={"Fixed": "#8B0000", "Variable": "#FFB6C6"}
        )
        fig_expense_type.update_layout(height=350)
        st.plotly_chart(fig_expense_type, width='stretch')
    
    st.divider()
    
    # ==================================================
    # EXECUTIVE INSIGHTS & ALERTS
    # ==================================================
    st.subheader("🎯 Executive Insights & Alerts")

    with st.spinner("Generating executive insights..."):
        insights = []

        # High-performing outlets
        top_outlets = geo_data.nlargest(3, "profit")
        if not top_outlets.empty:
            top_outlet_names = ", ".join(top_outlets["outlet"].tolist())
            insights.append(f"✅ **Top Performing Cities:** {top_outlet_names}")

        # Loss-making outlets
        if not loss_locations.empty:
            loss_outlet_names = ", ".join(loss_locations["outlet"].tolist())
            insights.append(f"⚠️ **Loss-Making Cities:** {loss_outlet_names} - Immediate action required")

        # High expense categories
        top_expense_cat = expense_category.nlargest(2, "amount")
        if not top_expense_cat.empty:
            top_cat_names = ", ".join(top_expense_cat["category"].tolist())
            insights.append(f"💸 **Highest Expense Categories:** {top_cat_names}")

        # Budget variance alerts
        high_variance_depts = budget_comparison[
            (abs(budget_comparison["revenue_variance"]) > 10) |
            (abs(budget_comparison["expense_variance"]) > 10)
        ]
        if not high_variance_depts.empty:
            variance_depts = ", ".join(high_variance_depts["department"].tolist())
            insights.append(f"📊 **High Budget Variance Departments:** {variance_depts} (>10%)")

        # Growth trends
        if len(revenue_trend) > 1:
            recent_growth = revenue_trend["growth_pct"].iloc[-1]
            if not pd.isna(recent_growth):
                if recent_growth > 5:
                    insights.append(f"📈 **Strong Revenue Growth:** {recent_growth:.1f}% in latest period")
                elif recent_growth < -5:
                    insights.append(f"📉 **Revenue Decline Alert:** {recent_growth:.1f}% in latest period")

        # Display insights
        for insight in insights:
            st.markdown(insight)

        if not insights:
            st.info("✅ All metrics within normal parameters")
    
    st.divider()
    
    # ==================================================
    # DATA QUALITY & SUMMARY STATISTICS
    # ==================================================
    with st.expander("📊 Data Summary & Statistics"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Revenue Data**")
            st.write(f"Total Transactions: {len(revenue_df):,}")
            st.write(f"Date Range: {revenue_df['time'].min().strftime('%Y-%m-%d')} to {revenue_df['time'].max().strftime('%Y-%m-%d')}")
            st.write(f"Avg Transaction Value: ₹ {revenue_df['amount'].mean():,.2f}")
            st.write(f"Median Transaction Value: ₹ {revenue_df['amount'].median():,.2f}")
        
        with col2:
            st.markdown("**Expense Data**")
            st.write(f"Total Transactions: {len(expense_df):,}")
            st.write(f"Date Range: {expense_df['time'].min().strftime('%Y-%m-%d')} to {expense_df['time'].max().strftime('%Y-%m-%d')}")
            st.write(f"Avg Transaction Value: ₹ {expense_df['amount'].mean():,.2f}")
            st.write(f"Median Transaction Value: ₹ {expense_df['amount'].median():,.2f}")
    
    # ==================================================
    # FOOTER
    # ==================================================
    st.divider()
    st.caption("Corporate Financial Intelligence Dashboard | Powered by Streamlit")
    st.caption("💡 Use sidebar filters to customize your view | 📊 All amounts in Indian Rupees (₹)")

else:
    st.warning("⚠️ No data available. Please adjust your filters or refresh the page.")
    st.info("💡 Try selecting different filter combinations to view financial data.")
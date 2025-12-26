import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

# --------------------------------------------------
# INDIA OUTLETS (REAL LOCATIONS)
# --------------------------------------------------
INDIA_OUTLETS = {
    "Mumbai":   {"state": "Maharashtra", "lat": 19.0760, "lon": 72.8777},
    "Delhi":    {"state": "Delhi", "lat": 28.6139, "lon": 77.2090},
    "Bengaluru":{"state": "Karnataka", "lat": 12.9716, "lon": 77.5946},
    "Chennai":  {"state": "Tamil Nadu", "lat": 13.0827, "lon": 80.2707},
    "Hyderabad":{"state": "Telangana", "lat": 17.3850, "lon": 78.4867},
    "Pune":     {"state": "Maharashtra", "lat": 18.5204, "lon": 73.8567},
    "Kolkata":  {"state": "West Bengal", "lat": 22.5726, "lon": 88.3639},
    "Ahmedabad":{"state": "Gujarat", "lat": 23.0225, "lon": 72.5714},
    "Jaipur":   {"state": "Rajasthan", "lat": 26.9124, "lon": 75.7873},
    "Kochi":    {"state": "Kerala", "lat": 9.9312,  "lon": 76.2673},
}

# --------------------------------------------------
# BUSINESS ENGINE
# --------------------------------------------------
class BusinessEngine:

    DEPARTMENTS = ["Sales", "IT", "Ops"]
    PRODUCTS = ["SaaS", "Consulting"]
    EXPENSE_CATEGORIES = ["Rent", "Salaries"]
    OUTLETS = list(INDIA_OUTLETS.keys())

    def __init__(self):
        self.revenue_data = pd.DataFrame(
            columns=["time", "department", "product", "outlet", "amount"]
        )
        self.expense_data = pd.DataFrame(
            columns=["time", "department", "category", "outlet", "amount"]
        )

        self.budget_data = self._initialize_budgets()
        self._last_revenue = 0
        self._last_expense = 0

        # Generate initial historical data
        self.generate_initial_data(num_months=6)

    def _initialize_budgets(self):
        """Initialize departmental budgets"""
        budgets = []
        departments = ["Sales", "IT", "Ops"]

        for dept in departments:
            budgets.append({
                "department": dept,
                "revenue_budget": np.random.randint(80000, 1500000),
                "expense_budget": np.random.randint(40000, 800000)
            })

        return pd.DataFrame(budgets)

    def generate_initial_data(self, num_months=12):
        """
        Generate realistic financial transactions spanning multiple months
        """
        base_date = datetime.now() - relativedelta(months=num_months)

        revenue_records = []
        expense_records = []

        for month_offset in range(num_months):
            current_date = base_date + relativedelta(months=month_offset)

            # Revenue transactions (150-200 per month)
            num_rev_trans = np.random.randint(150, 200)
            for _ in range(num_rev_trans):
                revenue_records.append({
                    "time": current_date + timedelta(days=np.random.randint(0, 28)),
                    "department": np.random.choice(self.DEPARTMENTS),
                    "product": np.random.choice(self.PRODUCTS),
                    "outlet": np.random.choice(self.OUTLETS),
                    "amount": float(np.random.randint(15000, 85000))
                })

            # Expense transactions (100-150 per month)
            num_exp_trans = np.random.randint(10, 150)
            for _ in range(num_exp_trans):
                expense_records.append({
                    "time": current_date + timedelta(days=np.random.randint(0, 28)),
                    "department": np.random.choice(self.DEPARTMENTS),
                    "category": np.random.choice(self.EXPENSE_CATEGORIES),
                    "outlet": np.random.choice(self.OUTLETS),
                    "amount": float(np.random.randint(800, 50000))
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
                df["state"] = df["outlet"].map(lambda x: INDIA_OUTLETS.get(x, {"state": "Unknown"})["state"])
                df["lat"] = df["outlet"].map(lambda x: INDIA_OUTLETS.get(x, {"lat": 0})["lat"])
                df["lon"] = df["outlet"].map(lambda x: INDIA_OUTLETS.get(x, {"lon": 0})["lon"])
                df["year"] = df["time"].dt.year
                df["quarter"] = df["time"].dt.quarter
                df["month"] = df["time"].dt.month
                df["year_month"] = df["time"].dt.to_period("M").astype(str)
                df["year_quarter"] = df["time"].dt.to_period("Q").astype(str)

    # ------------------------------
    # UPDATE ENGINE (VECTORISED)
    # ------------------------------
    def update(self):
        now = datetime.now()

        # Add more transactions with larger amounts for visible changes
        num_rev = np.random.randint(100, 200)  # More revenue transactions
        num_exp = np.random.randint(80, 150)   # More expense transactions

        # Add some negative amounts to create fluctuations (simulating adjustments/returns)
        rev_amounts = np.random.randint(100_000, 500_000, num_rev)
        # 40% chance of negative adjustment
        neg_indices = np.random.choice(num_rev, size=int(num_rev * 0.4), replace=False)
        rev_amounts[neg_indices] = -rev_amounts[neg_indices] * np.random.uniform(0.5, 1.5)

        exp_amounts = np.random.randint(50_000, 300_000, num_exp)
        # 35% chance of negative adjustment for expenses
        neg_exp_indices = np.random.choice(num_exp, size=int(num_exp * 0.35), replace=False)
        exp_amounts[neg_exp_indices] = -exp_amounts[neg_exp_indices] * np.random.uniform(0.5, 1.5)

        rev = pd.DataFrame({
            "time": [now] * num_rev,
            "department": np.random.choice(self.DEPARTMENTS, num_rev),
            "product": np.random.choice(self.PRODUCTS, num_rev),
            "outlet": np.random.choice(self.OUTLETS, num_rev),
            "amount": rev_amounts,
        })

        exp = pd.DataFrame({
            "time": [now] * num_exp,
            "department": np.random.choice(self.DEPARTMENTS, num_exp),
            "category": np.random.choice(self.EXPENSE_CATEGORIES, num_exp),
            "outlet": np.random.choice(self.OUTLETS, num_exp),
            "amount": exp_amounts,
        })

        self.revenue_data = pd.concat(
            [self.revenue_data, rev], ignore_index=True
        ).tail(500)  # Keep more data

        self.expense_data = pd.concat(
            [self.expense_data, exp], ignore_index=True
        ).tail(500)  # Keep more data

        # Enrich new data with dimensions
        self._enrich_dimensions()

    # ------------------------------
    # KPI HELPERS
    # ------------------------------
    def revenue_total(self):
        return int(self.revenue_data["amount"].sum())

    def expense_total(self):
        return int(self.expense_data["amount"].sum())

    def revenue_delta(self):
        current = self.revenue_total()
        delta = current - self._last_revenue
        self._last_revenue = current
        return delta

    def expense_delta(self):
        current = self.expense_total()
        delta = current - self._last_expense
        self._last_expense = current
        return delta

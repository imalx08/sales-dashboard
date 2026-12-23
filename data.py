import sqlite3
import numpy as np
import pandas as pd


def make_sample(n=5000, seed=42):
    """Synthetic retail orders, so the app runs without a download."""
    r = np.random.default_rng(seed)
    products = {"Laptop": ("Electronics", 55000), "Phone": ("Electronics", 22000),
                "Headphones": ("Electronics", 2500), "Desk": ("Furniture", 7000),
                "Chair": ("Furniture", 4500), "Notebook": ("Stationery", 80),
                "Pen set": ("Stationery", 250)}
    names = r.choice(list(products), n, p=[.07, .12, .2, .08, .13, .22, .18])
    qty = r.integers(1, 5, n)
    price = np.array([products[p][1] for p in names]) * r.uniform(.9, 1.1, n)
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(r.integers(0, 365, n), "D")
    return pd.DataFrame({
        "order_date": dates.strftime("%Y-%m-%d"),
        "customer": [f"C{i:03d}" for i in r.integers(1, 601, n)],
        "region": r.choice(["North", "South", "East", "West"], n),
        "product": names,
        "category": [products[p][0] for p in names],
        "quantity": qty,
        "revenue": (price * qty).round(2)})


def clean(df):
    need = {"order_date", "customer", "region", "product", "category", "quantity", "revenue"}
    missing = need - set(df.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    df = df[list(need)].copy()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    for c in ("quantity", "revenue"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.dropna().drop_duplicates()


def load_db(df):
    con = sqlite3.connect(":memory:")
    df.to_sql("orders", con, index=False)
    return con


def query(con, select, regions, group="", tail=""):
    marks = ",".join("?" * len(regions))
    sql = f"SELECT {select} FROM orders WHERE region IN ({marks}) {group} {tail}"
    return pd.read_sql(sql, con, params=regions)

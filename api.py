import io
import os
import sqlite3
from contextlib import closing
from datetime import date

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from data import make_sample, clean

DB = "sales.db"
app = FastAPI(title="Sales API")


class Order(BaseModel):
    order_date: date
    customer: str = Field(min_length=1)
    region: str = Field(min_length=1)
    product: str = Field(min_length=1)
    category: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    revenue: float = Field(gt=0)


def run(sql, params=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(sql, params)]


def save(df):
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("DROP TABLE IF EXISTS orders")
        con.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, order_date, customer, "
                    "region, product, category, quantity, revenue)")
        df.to_sql("orders", con, index=False, if_exists="append")


if not os.path.exists(DB):
    save(make_sample())


def where(region):
    return ("WHERE region = ?", (region,)) if region else ("", ())


def reports(region):
    w, p = where(region)
    def group(key, tail):
        return run(f"SELECT {key} AS name, ROUND(SUM(revenue)) AS revenue FROM orders {w} GROUP BY name {tail}", p)
    return {"monthly": group("substr(order_date,1,7)", "ORDER BY name"),
            "products": group("product", "ORDER BY revenue DESC LIMIT 5"),
            "customers": group("customer", "ORDER BY revenue DESC LIMIT 10")}


@app.get("/api/summary")
def summary(region: str = ""):
    w, p = where(region)
    kpi = run(f"SELECT COALESCE(SUM(revenue),0) revenue, COUNT(*) orders, COUNT(DISTINCT customer) customers FROM orders {w}", p)[0]
    regions = [r["region"] for r in run("SELECT DISTINCT region FROM orders ORDER BY region")]
    return {"kpi": kpi, "regions": regions, **reports(region)}


@app.get("/api/orders")
def orders():
    return run("SELECT * FROM orders ORDER BY id DESC LIMIT 10")


@app.post("/api/orders", status_code=201)
def add(o: Order):
    v = o.model_dump(mode="json")
    run(f"INSERT INTO orders({','.join(v)}) VALUES({','.join('?' * len(v))})", tuple(v.values()))
    return v


@app.put("/api/orders/{oid}")
def edit(oid: int, o: Order):
    v = o.model_dump(mode="json")
    sets = ",".join(f"{k}=?" for k in v)
    if not run(f"UPDATE orders SET {sets} WHERE id=? RETURNING id", (*v.values(), oid)):
        raise HTTPException(404, "Order not found")
    return v


@app.delete("/api/orders/{oid}", status_code=204)
def remove(oid: int):
    if not run("DELETE FROM orders WHERE id=? RETURNING id", (oid,)):
        raise HTTPException(404, "Order not found")


@app.post("/api/upload")
def upload(file: UploadFile):
    try:
        df = clean(pd.read_csv(file.file))
    except Exception as e:
        raise HTTPException(400, str(e))
    if df.empty:
        raise HTTPException(400, "No valid rows in the file")
    save(df)
    return {"rows": len(df)}


@app.get("/api/report")
def report(region: str = ""):
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as x:
        for name, rows in reports(region).items():
            pd.DataFrame(rows).to_excel(x, sheet_name=name, index=False)
    return Response(out.getvalue(),
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": "attachment; filename=sales_report.xlsx"})


if os.path.isdir("web/dist"):
    app.mount("/", StaticFiles(directory="web/dist", html=True))

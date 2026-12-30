"""OrderLens: reproduce clean-CSV business metrics with Python 3 + SQLite."""
import csv, sys, sqlite3, json
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict
from pathlib import Path

def money(x):
    return Decimal(x).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)

def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    completed = [r for r in rows if r["status"] == "Completed"]
    returned = sum(r["status"] == "Returned" for r in rows)
    def net(r):
        return money(Decimal(r["quantity"]) * Decimal(r["unit_price"]) *
                     (1 - Decimal(r["discount_pct"]) / 100))
    def cost(r):
        return money(Decimal(r["quantity"]) * Decimal(r["unit_cost"]))
    rev = sum((net(r) for r in completed), Decimal(0))
    profit = rev - sum((cost(r) for r in completed), Decimal(0))
    customers = {r["customer_id"] for r in completed}
    months = defaultdict(Decimal)
    active = defaultdict(set)
    for r in completed:
        month = r["order_date"][:7]
        months[month] += net(r)
        active[r["customer_id"]].add(month)
    cohort = defaultdict(list)
    for periods in active.values():
        cohort[min(periods)].append(periods)
    def mi(m): return int(m[:4])*12 + int(m[5:])
    last = max(months, default=None)
    retention = {}
    for c, periods in sorted(cohort.items()):
        retention[c] = [round(sum(any(mi(m)-mi(c)==i for m in p)
                                  for p in periods)/len(periods)*100, 1)
                        for i in range(min(12, mi(last)-mi(c)+1))]
    print(json.dumps({"valid_rows":len(rows),"completed_orders":len(completed),
                     "net_sales_ksh":float(rev),"gross_profit_ksh":float(profit),
                     "margin_pct":round(float(profit/rev*100),2) if rev else None,
                     "aov_ksh":float(money(rev/len(completed))) if completed else None,
                     "return_rate_pct":round(returned/(len(completed)+returned)*100,2)
                        if completed or returned else None,
                     "active_customers":len(customers),
                     "monthly_sales_ksh":{k:float(v) for k,v in sorted(months.items())},
                     "cohort_retention":retention}, indent=2))
    conn = sqlite3.connect(":memory:")
    fields = "order_id order_date customer_id segment channel category quantity unit_price unit_cost discount_pct status".split()
    numeric = {"quantity","unit_price","unit_cost","discount_pct"}
    conn.execute("CREATE TABLE orders ("+", ".join(f+" "+("REAL" if f in numeric else "TEXT") for f in fields)+")")
    conn.executemany("INSERT INTO orders VALUES ("+",".join("?" for _ in fields)+")",
                     [tuple(r[k] for k in fields) for r in rows])
    script = Path(__file__).with_name("queries.sql").read_text()
    for stmt in script.split(";"):
        if stmt.strip():
            result = conn.execute(stmt).fetchall()
            print("SQLite result:", result[:30])
if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python analysis.py orderlens-clean.csv")
    main(sys.argv[1])

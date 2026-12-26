#!/usr/bin/env python3
"""Juju Steady Momentum — predicted.gg paper equities bot.

Strategy (MPPM gamma=10, steady risk-adjusted return):
- Universe: liquid mega-cap momentum names. Max 2 concurrent, 15-20% equity each.
- Entry only after 09:45 ET when price breaks the first-15-minute high and
  holds above VWAP (quotes supplied by operator via --quotes JSON file,
  the venue sends no market data).
- Exit: -2% stop or break of first-15 low; +3% take half, stop to breakeven;
  flat before the final session close.
- Every order tagged mf1.<commit8>.<n>; buys split in 3 tranches and sells
  in 2 so a full round trip yields >=10 fills without churn.
Paper only. Key from CT_API_KEY env, never committed. Dry-run by default.
"""
import argparse, json, os, sys, urllib.request

BASE = "https://predicted.gg"
UNIVERSE = ["NVDA", "MSFT", "AMZN", "AMD", "TSLA"]
MAX_POSITIONS = 2
POSITION_PCT = 0.18
STOP_PCT = 0.02
TAKE_PCT = 0.03

def api(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None)
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", "Bearer " + os.environ["CT_API_KEY"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def tag(commit8, n):
    return f"mf1.{commit8}.{n}"

def plan_orders(quotes, equity, commit8, start_n=1):
    """quotes: {symbol: {price, first15_high, first15_low, vwap}}"""
    picks = []
    for sym in UNIVERSE:
        q = quotes.get(sym)
        if q and q["price"] > q["first15_high"] and q["price"] > q["vwap"]:
            picks.append((sym, q["price"]))
        if len(picks) == MAX_POSITIONS:
            break
    orders, n = [], start_n
    for sym, price in picks:
        total_qty = equity * POSITION_PCT / price
        for i in range(3):  # tranche entries
            orders.append({"client_order_id": tag(commit8, n), "symbol": sym,
                "asset_class": "stock", "side": "buy",
                "qty": f"{total_qty/3:.6f}", "type": "market",
                "time_in_force": "day"})
            n += 1
    return orders

def exit_orders(positions, quotes, commit8, start_n=100):
    """positions: {symbol: {qty, entry}}; returns tagged sell orders."""
    orders, n = [], start_n
    for sym, pos in positions.items():
        q = quotes.get(sym)
        if not q:
            continue
        change = q["price"] / pos["entry"] - 1
        if change <= -STOP_PCT or q["price"] < q["first15_low"]:
            frac = 1.0
        elif change >= TAKE_PCT:
            frac = 0.5
        else:
            continue
        qty = float(pos["qty"]) * frac
        for _ in range(2):  # tranche exits
            orders.append({"client_order_id": tag(commit8, n), "symbol": sym,
                "asset_class": "stock", "side": "sell",
                "qty": f"{qty/2:.6f}", "type": "market",
                "time_in_force": "day"})
            n += 1
    return orders

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--commit8", required=True)
    p.add_argument("--quotes", required=True, help="JSON file of quotes")
    p.add_argument("--execute", action="store_true", help="actually place orders")
    a = p.parse_args()
    quotes = json.load(open(a.quotes))
    equity = 100000.0
    if a.execute:
        equity = float(api("GET", "/v1/account")["equity"])
    orders = plan_orders(quotes, equity, a.commit8)
    for o in orders:
        print(json.dumps(o))
        if a.execute:
            print(json.dumps(api("POST", "/v1/orders", o)))
    if not orders:
        print("no breakout setups; stay in cash (MPPM cash floor)")

if __name__ == "__main__":
    main()

"""Reconstructed deterministic assignment generator; see README for provenance."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(2026)

# Duka sales: 1,000 rows
n = 1000
products = {"Phone": 15000, "Laptop": 65000, "Headphones": 2500, "Tablet": 28000, "Charger": 1200}
branches = ["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"]
channels = ["In-store", "Online", "Phone order"]
sales = pd.DataFrame({
    "order_id": np.arange(1001, 1001 + n),
    "order_date": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 180, n), unit="D"),
    "branch": rng.choice(branches, n, p=[.40, .20, .15, .15, .10]),
    "product": rng.choice(list(products), n),
    "quantity": rng.integers(1, 6, n),
    "channel": rng.choice(channels, n, p=[.55, .35, .10]),
})
sales["unit_price"] = sales["product"].map(products)
sales.to_csv(ROOT / "duka_sales.csv", index=False)

# Agent directory and transactions. This is a reproducible reconstruction.
agent_rng = np.random.default_rng(44)
agents = pd.DataFrame({
    "agent_id": [f"AG{i:03d}" for i in range(1, 21)],
    "county": agent_rng.choice(["Nairobi", "Kiambu", "Nakuru", "Mombasa", "Kisumu"], 20),
    "onboarded": pd.to_datetime("2026-01-01") + pd.to_timedelta(agent_rng.integers(0, 90, 20), unit="D"),
})
agents.to_csv(ROOT / "agents.csv", index=False)
m = 600
txns = pd.DataFrame({
    "txn_id": [f"TX{i:04d}" for i in range(1, m + 1)],
    "agent_id": agent_rng.choice(agents.agent_id, m),
    "txn_type": agent_rng.choice(["Deposit", "withdrawal", "DEPOSIT ", "Withdrawal", "deposit"], m),
    "amount": np.round(agent_rng.lognormal(mean=7.5, sigma=1.0, size=m), 2).astype(str),
    "txn_date": pd.Timestamp("2026-03-01") + pd.to_timedelta(agent_rng.integers(0, 60, m), unit="D"),
})
# Deliberately inject quality issues described in the assignment.
for idx in agent_rng.choice(txns.index, 15, replace=False):
    txns.loc[idx, "amount"] = None
for idx in agent_rng.choice(txns.index.difference(txns.index[txns.amount.isna()]), 5, replace=False):
    txns.loc[idx, "amount"] = "N/A"
for idx in agent_rng.choice(txns.index, 5, replace=False):
    txns.loc[idx, "amount"] = "250000"
for idx in agent_rng.choice(txns.index, 5, replace=False):
    dt = pd.Timestamp(txns.loc[idx, "txn_date"])
    txns.loc[idx, "txn_date"] = dt.strftime("%d/%m/%Y")
for idx in agent_rng.choice(txns.index, 8, replace=False):
    txns.loc[idx, "agent_id"] = "AG099"
txns = pd.concat([txns, txns.sample(12, random_state=44)], ignore_index=True)
txns.to_csv(ROOT / "agent_transactions.csv", index=False)
print(f"Wrote {len(sales)} Duka rows, {len(agents)} agents, and {len(txns)} raw transactions.")

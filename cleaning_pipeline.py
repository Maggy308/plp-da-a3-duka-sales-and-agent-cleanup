"""Reusable agent transaction cleaning pipeline."""
import pandas as pd

def clean_agent_data(txns: pd.DataFrame, agents: pd.DataFrame):
    """Return cleaned transactions and a concise audit log."""
    log = []
    df = txns.copy()
    start = len(df)
    df = df.drop_duplicates(subset="txn_id", keep="first").copy()
    log.append({"step": "deduplicate txn_id", "rows_before": start, "rows_after": len(df), "detail": f"Removed {start-len(df)} duplicate transaction IDs"})

    df["txn_type"] = df["txn_type"].astype("string").str.strip().str.lower().map({
        "deposit": "Deposit", "withdrawal": "Withdrawal"
    })
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["txn_date"] = pd.to_datetime(df["txn_date"], errors="coerce", dayfirst=True)
    invalid_amount = df["amount"].isna()
    median_amount = df["amount"].median()
    df["amount_imputed"] = invalid_amount
    df.loc[invalid_amount, "amount"] = median_amount
    log.append({"step": "amount imputation", "rows_before": len(df), "rows_after": len(df), "detail": f"Imputed {int(invalid_amount.sum())} missing/invalid amounts with median {median_amount:.2f}"})

    q1, q3 = df["amount"].quantile([.25, .75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["is_outlier"] = (df["amount"] < lower) | (df["amount"] > upper)

    directory = agents[["agent_id", "county"]].drop_duplicates("agent_id")
    df = df.merge(directory, on="agent_id", how="left", validate="many_to_one", indicator=True)
    df["unknown_agent"] = df["_merge"].eq("left_only")
    unknowns = int(df["unknown_agent"].sum())
    df = df.drop(columns="_merge")
    log.append({"step": "agent directory merge", "rows_before": len(df), "rows_after": len(df), "detail": f"{unknowns} transactions reference unknown agents"})
    df["txn_date"] = df["txn_date"].dt.strftime("%Y-%m-%d")
    return df, log

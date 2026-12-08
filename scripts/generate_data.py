"""Genere data/incoming/churn_good.csv (valide) et churn_bad.csv (anomalies)."""
import os
import numpy as np
import pandas as pd

def make(n=5000, seed=42):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "customer_id": np.arange(1, n + 1),
        "age": rng.integers(18, 80, n),
        "tenure_months": rng.integers(0, 72, n),
        "monthly_charges": rng.uniform(20, 120, n).round(2),
        "num_support_calls": rng.poisson(2, n),
        "contract_type": rng.choice(["monthly", "one_year", "two_year"], n, p=[.55, .25, .2]),
    })
    z = (-1 + 0.5 * df.num_support_calls - 0.04 * df.tenure_months
         + 0.01 * df.monthly_charges - 0.8 * (df.contract_type != "monthly"))
    df["churn"] = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return df

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "data", "incoming")
    os.makedirs(out, exist_ok=True)
    good = make()
    good.to_csv(os.path.join(out, "churn_good.csv"), index=False)

    bad = good.copy()
    bad.loc[bad.sample(frac=0.08, random_state=1).index, "monthly_charges"] = np.nan  # valeurs manquantes
    bad.loc[bad.sample(50, random_state=2).index, "age"] = -5                         # ages impossibles
    bad.loc[bad.sample(100, random_state=3).index, "contract_type"] = "unknown"       # categorie inconnue
    bad.loc[:20, "customer_id"] = 1                                                   # doublons
    bad.to_csv(os.path.join(out, "churn_bad.csv"), index=False)
    print("OK : churn_good.csv et churn_bad.csv generes")

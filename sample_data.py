"""Build a reproducible synthetic portfolio without any external data."""
import numpy as np
import pandas as pd


def demo_records(n=18000):
    rng = np.random.default_rng(831)
    locations = [
        ("Europe", "Western Europe", "France"),
        ("Europe", "Southern Europe", "Spain"),
        ("Europe", "Northern Europe", "Sweden"),
        ("LATAM", "South America", "Brazil"),
        ("LATAM", "Central America", "Costa Rica"),
        ("Pacific Asia", "South Asia", "India"),
        ("Pacific Asia", "Oceania", "Australia"),
        ("USCA", "West", "United States"),
        ("USCA", "North", "Canada"),
        ("Africa", "East Africa", "Kenya"),
    ]
    catalog = [
        ("Fishing", "Lake rod", 120),
        ("Cycling", "City bike", 370),
        ("Cycling", "Touring helmet", 50),
        ("Camping", "Two-person tent", 165),
        ("Camping", "Trail stove", 85),
        ("Fitness", "Yoga mat", 30),
        ("Fitness", "Balance board", 76),
        ("Running", "Road shoes", 110),
        ("Running", "Trail shoes", 145),
        ("Water sports", "Sea kayak", 820),
        ("Water sports", "Paddle", 110),
        ("Climbing", "Chalk bag", 20),
    ]
    customer = rng.integers(0, 2400, n)
    segment = rng.choice(["Consumer", "Corporate", "Home Office"], 2400,
                         p=[.53, .29, .18])[customer]
    loc = rng.integers(0, len(locations), n)
    item = rng.integers(0, len(catalog), n)
    df = pd.DataFrame([locations[i] for i in loc], columns=["market","region","country"])
    df["customer"] = 900000 + customer
    df["segment"] = segment
    df["category"] = [catalog[i][0] for i in item]
    df["product"] = [catalog[i][1] for i in item]
    df["units"] = rng.integers(1, 6, n)
    df["gross"] = np.array([catalog[i][2] for i in item]) * df.units * 1.0
    df["rate"] = rng.choice([0,.03,.05,.10,.12,.15,.18,.20,.25], n)
    df["discount"] = (df.gross * df.rate).round(2)
    df["net"] = (df.gross - df.discount).round(2)
    costs = (.74 + rng.normal(0, .105, 2400)[customer] + .18*(item==8)
             + .05*(loc==3) + rng.normal(0, .06, n))
    df["profit"] = (df.net - df.gross * costs).round(2)
    df["days"] = rng.integers(1, 8, n)
    df["status"] = rng.choice(["COMPLETE","PENDING","CANCELED","ON_HOLD"], n,
                              p=[.71,.16,.08,.05])
    return df

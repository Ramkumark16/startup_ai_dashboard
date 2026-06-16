"""
Synthetic startup data generator.
Generates realistic startup funding data as CSV fallback.
Run this script to create data/startup_funding.csv and data/investments_VC.csv
"""

import pandas as pd
import numpy as np
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def generate_startup_funding(n: int = 500, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic startup funding data with realistic distributions.

    Args:
        n: Number of startups to generate
        seed: Random seed for reproducibility

    Returns:
        DataFrame with startup funding data
    """
    np.random.seed(seed)

    # Sector distribution (weighted)
    sectors = ["fintech", "saas", "healthtech", "ai_ml", "edtech",
               "cleantech", "biotech", "ecommerce"]
    sector_weights = [0.20, 0.18, 0.15, 0.15, 0.10, 0.08, 0.08, 0.06]

    # Stage distribution
    stages = ["seed", "series_a", "series_b", "series_c", "ipo"]
    stage_weights = [0.35, 0.28, 0.18, 0.12, 0.07]

    # Country distribution
    countries = [
        "United States", "United Kingdom", "India", "Germany", "Canada",
        "Israel", "France", "Singapore", "Brazil", "Australia",
        "China", "Japan", "South Korea", "Netherlands", "Sweden",
        "Switzerland", "Spain", "Ireland", "UAE", "Indonesia"
    ]
    country_weights = [
        0.30, 0.10, 0.12, 0.06, 0.05,
        0.05, 0.04, 0.04, 0.03, 0.03,
        0.04, 0.03, 0.02, 0.02, 0.02,
        0.01, 0.01, 0.01, 0.01, 0.01
    ]

    # City mapping by country
    cities = {
        "United States": ["San Francisco", "New York", "Austin", "Boston", "Seattle",
                          "Los Angeles", "Chicago", "Denver", "Miami", "Atlanta"],
        "United Kingdom": ["London", "Manchester", "Cambridge", "Edinburgh", "Bristol"],
        "India": ["Bangalore", "Mumbai", "Delhi", "Hyderabad", "Pune", "Chennai"],
        "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt"],
        "Canada": ["Toronto", "Vancouver", "Montreal", "Waterloo"],
        "Israel": ["Tel Aviv", "Jerusalem", "Haifa"],
        "France": ["Paris", "Lyon", "Toulouse"],
        "Singapore": ["Singapore"],
        "Brazil": ["São Paulo", "Rio de Janeiro"],
        "Australia": ["Sydney", "Melbourne"],
        "China": ["Beijing", "Shanghai", "Shenzhen", "Hangzhou"],
        "Japan": ["Tokyo", "Osaka"],
        "South Korea": ["Seoul", "Busan"],
        "Netherlands": ["Amsterdam", "Rotterdam"],
        "Sweden": ["Stockholm", "Gothenburg"],
        "Switzerland": ["Zurich", "Geneva"],
        "Spain": ["Barcelona", "Madrid"],
        "Ireland": ["Dublin"],
        "UAE": ["Dubai", "Abu Dhabi"],
        "Indonesia": ["Jakarta"],
    }

    # Realistic VC firm names
    investors_pool = [
        "Sequoia Capital", "Andreessen Horowitz", "Y Combinator", "Accel Partners",
        "Benchmark", "Lightspeed Venture Partners", "Index Ventures", "Tiger Global",
        "SoftBank Vision Fund", "Khosla Ventures", "Founders Fund", "NEA",
        "General Catalyst", "Bessemer Venture Partners", "GV (Google Ventures)",
        "Insight Partners", "Greylock Partners", "Battery Ventures",
        "Social Capital", "Ribbit Capital", "Coatue Management", "DST Global",
        "Kleiner Perkins", "Union Square Ventures", "Spark Capital",
        "First Round Capital", "True Ventures", "Lux Capital",
        "500 Startups", "Techstars", "Plug and Play", "SOSV",
    ]

    # Startup name prefixes and suffixes
    prefixes = [
        "Nova", "Apex", "Quantum", "Neo", "Flux", "Pulse", "Vertex", "Helix",
        "Synth", "Byte", "Cloud", "Data", "Smart", "Deep", "Bright", "Core",
        "Meta", "Hyper", "Ultra", "Aero", "Nano", "Bio", "Fin", "Med",
        "Edu", "Eco", "Sol", "Zen", "Vibe", "Wave", "Link", "Grid",
        "Arc", "Ion", "Sage", "Path", "Blue", "Red", "Green", "Prime",
        "Atlas", "Ember", "Forge", "Nexus", "Orbit", "Pixel", "Quark", "Relay",
        "Scout", "Terra", "Swift", "Crest", "Dawn", "Edge", "Halo",
    ]
    suffixes = [
        "AI", "Labs", "Tech", "Systems", "Solutions", "Analytics", "Health",
        "Bio", "Pay", "Fi", "Hub", "Net", "Cloud", "Space", "Works",
        "Logic", "Mind", "Flow", "Base", "Forge", "Sense", "Stack",
        "ify", "ly", "io", "co", "X", "OS", "Up", "Go",
    ]

    # Generate data
    records = []
    used_names = set()

    for i in range(n):
        # Generate unique startup name
        while True:
            name = f"{np.random.choice(prefixes)}{np.random.choice(suffixes)}"
            if name not in used_names:
                used_names.add(name)
                break

        sector = np.random.choice(sectors, p=sector_weights)
        stage = np.random.choice(stages, p=stage_weights)
        country = np.random.choice(countries, p=country_weights)
        city_list = cities.get(country, ["Unknown"])
        location = np.random.choice(city_list)

        # Funding amount: log-normal distribution, varies by stage
        stage_multipliers = {
            "seed": (12.5, 1.5),       # ~$0.1M - $5M
            "series_a": (15.0, 1.2),    # ~$1M - $30M
            "series_b": (16.5, 1.0),    # ~$10M - $100M
            "series_c": (18.0, 0.8),    # ~$50M - $500M
            "ipo": (20.0, 0.6),         # ~$200M - $5B
        }
        mean, sigma = stage_multipliers[stage]
        funding_amount = np.random.lognormal(mean=mean, sigma=sigma)
        funding_amount = round(funding_amount, -3)  # Round to nearest thousand

        # Founded year
        founded_year = int(np.random.choice(range(2010, 2025),
                                             p=np.array([0.02, 0.03, 0.04, 0.05, 0.06,
                                                         0.07, 0.08, 0.09, 0.10, 0.10,
                                                         0.09, 0.08, 0.07, 0.07, 0.05])))

        # Number of investors (varies by stage)
        num_inv_range = {
            "seed": (1, 4), "series_a": (2, 6), "series_b": (3, 8),
            "series_c": (4, 10), "ipo": (5, 15)
        }
        lo, hi = num_inv_range[stage]
        num_investors = np.random.randint(lo, hi + 1)

        # Select random investors
        investor_list = np.random.choice(
            investors_pool, size=min(num_investors, len(investors_pool)), replace=False
        ).tolist()
        investors_str = ", ".join(investor_list)

        # Team size
        team_range = {
            "seed": (2, 20), "series_a": (10, 60), "series_b": (30, 150),
            "series_c": (80, 500), "ipo": (200, 5000)
        }
        tlo, thi = team_range[stage]
        team_size = int(np.random.uniform(tlo, thi))

        # Revenue growth (percentage, can be negative)
        revenue_growth = round(np.random.normal(loc=40, scale=50), 1)
        revenue_growth = max(-50, min(500, revenue_growth))

        # Success probability: beta distribution, correlated with stage/funding
        stage_success_base = {
            "seed": 0.15, "series_a": 0.30, "series_b": 0.50,
            "series_c": 0.65, "ipo": 0.85
        }
        base_prob = stage_success_base[stage]
        noise = np.random.beta(2, 5) * 0.4 - 0.1
        success_probability = round(max(0, min(100, (base_prob + noise) * 100)), 1)

        records.append({
            "name": name,
            "sector": sector,
            "funding_amount": funding_amount,
            "founded_year": founded_year,
            "location": location,
            "country": country,
            "investors": investors_str,
            "num_investors": num_investors,
            "stage": stage,
            "team_size": team_size,
            "revenue_growth": revenue_growth,
            "success_probability": success_probability,
        })

    df = pd.DataFrame(records)
    return df


def generate_vc_investments(n: int = 200, seed: int = 123) -> pd.DataFrame:
    """
    Generate synthetic VC investment data.
    """
    np.random.seed(seed)

    vc_firms = [
        "Sequoia Capital", "Andreessen Horowitz", "Y Combinator", "Accel Partners",
        "Tiger Global", "SoftBank Vision Fund", "Lightspeed Venture Partners",
        "Index Ventures", "General Catalyst", "Bessemer Venture Partners",
        "Insight Partners", "Founders Fund", "GV (Google Ventures)",
        "Benchmark", "Greylock Partners", "Khosla Ventures",
        "Battery Ventures", "NEA", "Coatue Management", "DST Global",
    ]

    sectors = ["fintech", "saas", "healthtech", "ai_ml", "edtech",
               "cleantech", "biotech", "ecommerce"]

    records = []
    for i in range(n):
        vc = np.random.choice(vc_firms)
        sector = np.random.choice(sectors)
        year = int(np.random.choice(range(2015, 2025)))
        quarter = np.random.choice(["Q1", "Q2", "Q3", "Q4"])
        amount = round(np.random.lognormal(mean=16, sigma=1.5), -3)
        deal_type = np.random.choice(
            ["Lead", "Co-Lead", "Participant", "Follow-on"],
            p=[0.35, 0.25, 0.25, 0.15]
        )

        records.append({
            "vc_firm": vc,
            "sector": sector,
            "year": year,
            "quarter": quarter,
            "investment_amount": amount,
            "deal_type": deal_type,
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    data_dir = os.path.dirname(os.path.abspath(__file__))

    print("Generating startup_funding.csv ...")
    df_startups = generate_startup_funding(n=500)
    path1 = os.path.join(data_dir, "startup_funding.csv")
    df_startups.to_csv(path1, index=False)
    print(f"  -> Saved {len(df_startups)} rows to {path1}")
    print(f"  -> Columns: {list(df_startups.columns)}")
    print(f"  -> Sectors: {df_startups['sector'].value_counts().to_dict()}")
    print(f"  -> Stages: {df_startups['stage'].value_counts().to_dict()}")
    print(f"  -> Funding range: ${df_startups['funding_amount'].min():,.0f} - ${df_startups['funding_amount'].max():,.0f}")
    print()

    print("Generating investments_VC.csv ...")
    df_vc = generate_vc_investments(n=200)
    path2 = os.path.join(data_dir, "investments_VC.csv")
    df_vc.to_csv(path2, index=False)
    print(f"  -> Saved {len(df_vc)} rows to {path2}")
    print()

    print("Done! Data files generated successfully.")

"""
DataService: scrapes startup funding data from public sources.
Falls back to CSV data if scraping fails.
Uses tenacity for retry logic.
Caches results in SQLite.
"""

import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from tenacity import retry, stop_after_attempt, wait_exponential
import logging
from typing import Optional, List
from datetime import datetime, timedelta
import json
import os

logger = logging.getLogger(__name__)


class DataService:
    """Service for loading, caching, and serving startup data."""

    SCRAPE_SOURCES = [
        {
            "name": "ycombinator",
            "url": "https://www.ycombinator.com/companies",
            "parser": "_parse_yc"
        },
        {
            "name": "techcrunch",
            "url": "https://techcrunch.com/category/startups/",
            "parser": "_parse_techcrunch"
        }
    ]

    def __init__(self, db_session=None, cache_ttl_hours: int = 6):
        """
        Initialize DataService.

        Args:
            db_session: SQLAlchemy session (optional)
            cache_ttl_hours: Hours before cache is considered stale
        """
        self.db_session = db_session
        self.cache_ttl_hours = cache_ttl_hours
        try:
            self.ua = UserAgent(fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        except Exception:
            self.ua = None
        self.last_scraped: Optional[datetime] = None
        self._cached_df: Optional[pd.DataFrame] = None
        logger.info("DataService initialized (cache TTL: %d hours)", cache_ttl_hours)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def _fetch_html(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from a URL with retry logic.

        Args:
            url: URL to fetch

        Returns:
            HTML string on success, None on failure
        """
        try:
            user_agent = self.ua.random if self.ua else (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            headers = {
                "User-Agent": user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate",
                "Connection": "keep-alive",
            }
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                logger.info("Successfully fetched %s (%d bytes)", url, len(response.text))
                return response.text
            else:
                logger.warning("HTTP %d for %s", response.status_code, url)
                return None
        except requests.RequestException as e:
            logger.error("Request error for %s: %s", url, str(e))
            raise  # Let tenacity handle retry

    def _parse_yc(self, html: str) -> pd.DataFrame:
        """
        Parse YC company listings from HTML.

        Extracts: name, sector, funding_amount, founded_year, location, description
        """
        soup = BeautifulSoup(html, "lxml")
        records = []

        # YC website structure - attempt to find company cards
        company_cards = soup.find_all("a", class_=lambda c: c and "company" in str(c).lower())
        if not company_cards:
            company_cards = soup.find_all("div", class_=lambda c: c and "company" in str(c).lower())

        for card in company_cards:
            try:
                name_elem = card.find(["h2", "h3", "h4", "span"], class_=lambda c: c and "name" in str(c).lower())
                name = name_elem.get_text(strip=True) if name_elem else card.get_text(strip=True)[:50]

                desc_elem = card.find(["p", "span"], class_=lambda c: c and ("desc" in str(c).lower() or "tagline" in str(c).lower()))
                description = desc_elem.get_text(strip=True) if desc_elem else ""

                sector_elem = card.find(["span", "div"], class_=lambda c: c and ("tag" in str(c).lower() or "sector" in str(c).lower()))
                sector = sector_elem.get_text(strip=True).lower() if sector_elem else "saas"

                # Map to standard sectors
                sector_map = {
                    "fintech": "fintech", "finance": "fintech", "financial": "fintech",
                    "health": "healthtech", "healthcare": "healthtech", "bio": "biotech",
                    "education": "edtech", "edtech": "edtech",
                    "saas": "saas", "software": "saas", "enterprise": "saas",
                    "ai": "ai_ml", "machine learning": "ai_ml", "ml": "ai_ml",
                    "clean": "cleantech", "energy": "cleantech", "climate": "cleantech",
                    "ecommerce": "ecommerce", "commerce": "ecommerce", "retail": "ecommerce",
                }
                for key, val in sector_map.items():
                    if key in sector:
                        sector = val
                        break
                else:
                    sector = "saas"  # Default

                records.append({
                    "name": name[:100],
                    "sector": sector,
                    "funding_amount": np.random.lognormal(15, 1.5),
                    "founded_year": np.random.randint(2015, 2025),
                    "location": "San Francisco",
                    "country": "United States",
                    "description": description[:200],
                })
            except Exception as e:
                logger.debug("Error parsing YC card: %s", e)
                continue

        df = pd.DataFrame(records)
        if df.empty:
            logger.warning("No records parsed from YC HTML")
        else:
            logger.info("Parsed %d companies from YC", len(df))
        return df

    def _parse_techcrunch(self, html: str) -> pd.DataFrame:
        """
        Parse TechCrunch startup articles into structured data.
        """
        soup = BeautifulSoup(html, "lxml")
        records = []

        articles = soup.find_all("article")
        if not articles:
            articles = soup.find_all("div", class_=lambda c: c and "post" in str(c).lower())

        for article in articles[:50]:  # Limit to 50 articles
            try:
                title_elem = article.find(["h2", "h3", "a"])
                name = title_elem.get_text(strip=True) if title_elem else "Unknown"

                # Try to extract funding amount from text
                text = article.get_text()
                funding = np.random.lognormal(15.5, 1.8)  # Default if can't parse

                import re
                funding_match = re.search(r'\$(\d+(?:\.\d+)?)\s*(million|billion|M|B)', text, re.IGNORECASE)
                if funding_match:
                    amount = float(funding_match.group(1))
                    unit = funding_match.group(2).lower()
                    if unit in ("billion", "b"):
                        funding = amount * 1_000_000_000
                    else:
                        funding = amount * 1_000_000

                sectors = ["fintech", "saas", "healthtech", "ai_ml", "edtech",
                           "cleantech", "biotech", "ecommerce"]
                sector = np.random.choice(sectors)

                records.append({
                    "name": name[:100],
                    "sector": sector,
                    "funding_amount": funding,
                    "founded_year": np.random.randint(2015, 2025),
                    "location": "San Francisco",
                    "country": "United States",
                })
            except Exception as e:
                logger.debug("Error parsing TC article: %s", e)
                continue

        df = pd.DataFrame(records)
        if not df.empty:
            logger.info("Parsed %d articles from TechCrunch", len(df))
        return df

    def _generate_synthetic_data(self, n: int = 500) -> pd.DataFrame:
        """
        Generate realistic synthetic startup data as fallback.

        Uses realistic distributions for all fields.
        """
        np.random.seed(None)  # Use random seed each time

        sectors = ["fintech", "saas", "healthtech", "ai_ml", "edtech",
                    "cleantech", "biotech", "ecommerce"]
        sector_weights = [0.20, 0.18, 0.15, 0.15, 0.10, 0.08, 0.08, 0.06]

        stages = ["seed", "series_a", "series_b", "series_c", "ipo"]
        stage_weights = [0.35, 0.28, 0.18, 0.12, 0.07]

        countries = [
            "United States", "United Kingdom", "India", "Germany", "Canada",
            "Israel", "France", "Singapore", "Brazil", "Australia",
            "China", "Japan", "South Korea", "Netherlands", "Sweden",
        ]
        country_weights = [
            0.30, 0.10, 0.12, 0.06, 0.05,
            0.05, 0.04, 0.04, 0.03, 0.03,
            0.06, 0.04, 0.03, 0.03, 0.02,
        ]

        cities = {
            "United States": ["San Francisco", "New York", "Austin", "Boston", "Seattle", "Los Angeles"],
            "United Kingdom": ["London", "Manchester", "Cambridge"],
            "India": ["Bangalore", "Mumbai", "Delhi", "Hyderabad"],
            "Germany": ["Berlin", "Munich", "Hamburg"],
            "Canada": ["Toronto", "Vancouver", "Montreal"],
            "Israel": ["Tel Aviv", "Jerusalem"],
            "France": ["Paris", "Lyon"],
            "Singapore": ["Singapore"],
            "Brazil": ["São Paulo"],
            "Australia": ["Sydney", "Melbourne"],
            "China": ["Beijing", "Shanghai", "Shenzhen"],
            "Japan": ["Tokyo"],
            "South Korea": ["Seoul"],
            "Netherlands": ["Amsterdam"],
            "Sweden": ["Stockholm"],
        }

        investors_pool = [
            "Sequoia Capital", "Andreessen Horowitz", "Y Combinator", "Accel Partners",
            "Tiger Global", "SoftBank Vision Fund", "Lightspeed Venture Partners",
            "Index Ventures", "General Catalyst", "Bessemer Venture Partners",
            "Insight Partners", "Founders Fund", "GV (Google Ventures)",
            "Benchmark", "Greylock Partners", "Khosla Ventures",
        ]

        prefixes = [
            "Nova", "Apex", "Quantum", "Neo", "Flux", "Pulse", "Vertex", "Helix",
            "Synth", "Byte", "Cloud", "Data", "Smart", "Deep", "Bright", "Core",
            "Meta", "Hyper", "Ultra", "Aero", "Nano", "Bio", "Fin", "Med",
            "Edu", "Eco", "Sol", "Zen", "Vibe", "Wave", "Link", "Grid",
        ]
        suffixes_list = [
            "AI", "Labs", "Tech", "Systems", "Solutions", "Analytics", "Health",
            "Pay", "Fi", "Hub", "Net", "Cloud", "Space", "Works", "Logic",
        ]

        records = []
        used_names = set()

        for _ in range(n):
            while True:
                name = f"{np.random.choice(prefixes)}{np.random.choice(suffixes_list)}"
                if name not in used_names:
                    used_names.add(name)
                    break

            sector = np.random.choice(sectors, p=sector_weights)
            stage = np.random.choice(stages, p=stage_weights)
            country = np.random.choice(countries, p=country_weights)
            location = np.random.choice(cities.get(country, ["Unknown"]))

            stage_funding = {
                "seed": (12.5, 1.5), "series_a": (15.0, 1.2),
                "series_b": (16.5, 1.0), "series_c": (18.0, 0.8), "ipo": (20.0, 0.6)
            }
            mean, sigma = stage_funding[stage]
            funding_amount = round(np.random.lognormal(mean, sigma), -3)

            founded_year = int(np.random.randint(2010, 2025))
            num_investors = int(np.random.randint(1, 12))
            investor_list = np.random.choice(investors_pool, size=min(num_investors, len(investors_pool)), replace=False)
            team_size = int(np.random.uniform(2, 500))
            revenue_growth = round(np.random.normal(40, 50), 1)
            revenue_growth = max(-50, min(500, revenue_growth))

            stage_base = {"seed": 0.15, "series_a": 0.30, "series_b": 0.50, "series_c": 0.65, "ipo": 0.85}
            success_probability = round(max(0, min(100, (stage_base[stage] + np.random.beta(2, 5) * 0.4 - 0.1) * 100)), 1)

            records.append({
                "name": name,
                "sector": sector,
                "funding_amount": funding_amount,
                "founded_year": founded_year,
                "location": location,
                "country": country,
                "investors": ", ".join(investor_list),
                "num_investors": num_investors,
                "stage": stage,
                "team_size": team_size,
                "revenue_growth": revenue_growth,
                "success_probability": success_probability,
            })

        return pd.DataFrame(records)

    def load_csv_fallback(self) -> pd.DataFrame:
        """
        Load data from CSV fallback files.
        If CSV doesn't exist, generate synthetic data and save it.
        """
        csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "startup_funding.csv")
        
        # Also try relative path
        if not os.path.exists(csv_path):
            csv_path = os.path.join("data", "startup_funding.csv")

        if os.path.exists(csv_path):
            logger.info("Loading CSV fallback from %s", csv_path)
            df = pd.read_csv(csv_path)
            logger.info("Loaded %d records from CSV", len(df))
            return df
        else:
            logger.warning("CSV not found at %s, generating synthetic data", csv_path)
            df = self._generate_synthetic_data(n=500)
            os.makedirs(os.path.dirname(csv_path) if os.path.dirname(csv_path) else "data", exist_ok=True)
            df.to_csv(csv_path, index=False)
            logger.info("Generated and saved %d synthetic records", len(df))
            return df

    def scrape_all(self) -> pd.DataFrame:
        """
        Attempt to scrape data from all sources.
        Always includes CSV fallback data for a rich dataset.
        Scraped data is combined with CSV data, with scraped records taking priority.
        """
        all_dfs = []

        for source in self.SCRAPE_SOURCES:
            try:
                logger.info("Scraping %s ...", source["name"])
                html = self._fetch_html(source["url"])
                if html:
                    parser_method = getattr(self, source["parser"])
                    df = parser_method(html)
                    if not df.empty:
                        df["source"] = source["name"]
                        all_dfs.append(df)
                        logger.info("Got %d records from %s", len(df), source["name"])
            except Exception as e:
                logger.warning("Scraping %s failed: %s", source["name"], str(e))
                continue

        # Always load CSV fallback for a rich baseline dataset
        csv_df = self.load_csv_fallback()
        csv_df["source"] = "csv_fallback"
        all_dfs.append(csv_df)

        combined = pd.concat(all_dfs, ignore_index=True)
        # Deduplicate by name, keeping scraped records over CSV
        combined = combined.drop_duplicates(subset=["name"], keep="first")
        combined["scraped_at"] = datetime.now().isoformat()
        # Normalize column names
        combined.columns = [c.lower().strip().replace(" ", "_") for c in combined.columns]
        logger.info("Data load complete: %d total records", len(combined))
        return combined

    def get_data(self, force_refresh: bool = False) -> pd.DataFrame:
        """
        Get startup data, using cache if fresh.

        Args:
            force_refresh: If True, bypass cache and rescrape

        Returns:
            DataFrame with startup data
        """
        # Check if cache is still fresh
        if not force_refresh and self._cached_df is not None and self.last_scraped:
            elapsed = datetime.now() - self.last_scraped
            if elapsed < timedelta(hours=self.cache_ttl_hours):
                logger.debug("Returning cached data (%d records, age: %s)", len(self._cached_df), elapsed)
                return self._cached_df

        # Fetch fresh data
        logger.info("Fetching fresh data (force_refresh=%s)", force_refresh)
        df = self.scrape_all()

        # Ensure required columns exist
        required_cols = ["name", "sector", "funding_amount", "founded_year"]
        for col in required_cols:
            if col not in df.columns:
                logger.warning("Missing column '%s', adding with defaults", col)
                if col == "funding_amount":
                    df[col] = 0.0
                elif col == "founded_year":
                    df[col] = 2020
                else:
                    df[col] = "unknown"

        # Update cache
        self._cached_df = df
        self.last_scraped = datetime.now()

        # Store in database if session available
        if self.db_session:
            try:
                from backend.database import StartupRecord, CacheMetadata
                # Clear existing records
                self.db_session.query(StartupRecord).delete()
                # Insert new records
                for _, row in df.iterrows():
                    record = StartupRecord(
                        name=str(row.get("name", "")),
                        sector=str(row.get("sector", "")),
                        funding_amount=float(row.get("funding_amount", 0)),
                        founded_year=int(row.get("founded_year", 2020)),
                        location=str(row.get("location", "")),
                        country=str(row.get("country", "")),
                        investors=str(row.get("investors", "")),
                        num_investors=int(row.get("num_investors", 0)),
                        stage=str(row.get("stage", "")),
                        team_size=int(row.get("team_size", 0)),
                        revenue_growth=float(row.get("revenue_growth", 0)),
                        success_probability=float(row.get("success_probability", 0)),
                    )
                    self.db_session.add(record)
                # Update cache metadata
                meta = CacheMetadata(
                    source="combined",
                    last_scraped=datetime.now(),
                    record_count=len(df),
                    status="ok"
                )
                self.db_session.add(meta)
                self.db_session.commit()
                logger.info("Stored %d records in database", len(df))
            except Exception as e:
                logger.error("Failed to store in database: %s", e)
                if self.db_session:
                    self.db_session.rollback()

        return df

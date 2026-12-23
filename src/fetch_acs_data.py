import os
from pathlib import Path

import requests
import pandas as pd
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

API_KEY = os.getenv("CENSUS_API_KEY")

if not API_KEY:
    raise ValueError("Census API key not found in .env file.")


# Census API configuration
YEAR = 2024

BASE_URL = (
    f"https://api.census.gov/data/{YEAR}/acs/acs5"
)

VARIABLES = [
    # Total population
    "B01003_001E",
    "B01003_001M",

    # Renter-occupied housing units
    "B25003_003E",
    "B25003_003M",
    "B25003_001E",  # Total occupied housing units
    "B25003_001M",  # Margin of error

    # Median household income
    "B19013_001E",
    "B19013_001M",

    # Poverty status
    "B17001_001E",
    "B17001_001M",
    "B17001_002E",
    "B17001_002M",

    # Gross rent as a percentage of household income
    "B25070_001E",
    "B25070_001M",
    "B25070_007E",
    "B25070_007M",
    "B25070_008E",
    "B25070_008M",
    "B25070_009E",
    "B25070_009M",
    "B25070_010E",
    "B25070_010M",
    "B25070_011E",
    "B25070_011M",
]


def fetch_massachusetts_tracts():
    """Retrieve ACS estimates for Massachusetts census tracts."""

    params = {
        "get": ",".join(VARIABLES),
        "for": "tract:*",
        "in": "state:25",
        "key": API_KEY
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    # Convert API response into a DataFrame
    df = pd.DataFrame(
        data[1:],
        columns=data[0]
    )

    # Construct the 11-digit census tract GEOID
    df["GEOID20"] = (
        df["state"] +
        df["county"] +
        df["tract"]
    )

    return df


if __name__ == "__main__":

    print("Requesting ACS data from Census Bureau...")

    acs_data = fetch_massachusetts_tracts()

    print("\nDATASET OVERVIEW")
    print("=" * 40)

    print(f"Number of records: {len(acs_data)}")
    print(f"Number of columns: {len(acs_data.columns)}")

    print("\nFirst five records:")
    print(acs_data.head())

    # Save raw API response
    output_directory = Path("data/raw")
    output_directory.mkdir(parents=True, exist_ok=True)

    output_path = (
        output_directory / "acs_2024_5yr_tracts.csv"
    )

    acs_data.to_csv(output_path, index=False)

    print(f"\nSaved ACS data to: {output_path}")

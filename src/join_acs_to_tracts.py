
import geopandas as gpd
import pandas as pd
from pathlib import Path

# Load geographic and demographic datasets
tracts = gpd.read_file(
    "data/processed/census_tracts_2020.gpkg"
)

acs = pd.read_csv(
    "data/raw/acs_2024_5yr_tracts.csv",
    dtype={"GEOID20": str}
)

# Ensure GEOID columns use the same data type
tracts["GEOID20"] = tracts["GEOID20"].astype(str)

# Remove geographic identifier columns that are redundant
# because GEOID20 already identifies each tract
acs = acs.drop(
    columns=["state", "county", "tract"]
)

# Join ACS data onto the MassGIS geographic dataset
merged = tracts.merge(
    acs,
    on="GEOID20",
    how="left",
    validate="one_to_one",
    indicator=True
)

# Validate the result
print("\nINTEGRATED DATASET VALIDATION")
print("=" * 40)

print(f"MassGIS input records: {len(tracts)}")
print(f"ACS input records: {len(acs)}")
print(f"Merged records: {len(merged)}")

print("\nJoin results:")
print(merged["_merge"].value_counts())

# Confirm that no MassGIS tracts were lost
assert len(merged) == len(tracts)

# Confirm that every MassGIS tract received ACS data
assert (merged["_merge"] == "both").all()

# Remove the temporary merge indicator
merged = merged.drop(columns=["_merge"])

# Save the integrated geographic dataset
output_directory = Path("data/processed")
output_directory.mkdir(parents=True, exist_ok=True)

output_path = (
    output_directory / "ma_tracts_2020_acs2024.gpkg"
)

merged.to_file(output_path, driver="GPKG")

print(f"\nSaved integrated dataset to: {output_path}")

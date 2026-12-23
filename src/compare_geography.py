
import geopandas as gpd
import pandas as pd

# Load geographic boundaries
tracts = gpd.read_file(
    "data/processed/census_tracts_2020.gpkg"
)

# Load ACS data
acs = pd.read_csv(
    "data/raw/acs_2024_5yr_tracts.csv",
    dtype={"GEOID20": str}
)

# Make sure both identifiers are strings
tracts["GEOID20"] = tracts["GEOID20"].astype(str)

# Create sets of unique geographic identifiers
gis_geoids = set(tracts["GEOID20"])
acs_geoids = set(acs["GEOID20"])

# Compare the datasets
matching_geoids = gis_geoids & acs_geoids
gis_only = gis_geoids - acs_geoids
acs_only = acs_geoids - gis_geoids

print("\nGEOGRAPHIC COMPARISON")
print("=" * 40)

print(f"MassGIS records: {len(tracts)}")
print(f"ACS records: {len(acs)}")

print(f"\nMatching GEOIDs: {len(matching_geoids)}")
print(f"Only in MassGIS: {len(gis_only)}")
print(f"Only in ACS: {len(acs_only)}")

print("\nGEOIDs only in MassGIS:")
for geoid in sorted(gis_only):
    print(geoid)

print("\nGEOIDs only in ACS:")
for geoid in sorted(acs_only):
    print(geoid)

print("\nDUPLICATE CHECK")
print("=" * 40)

print(
    "Duplicate MassGIS GEOIDs:",
    tracts["GEOID20"].duplicated().sum()
)

print(
    "Duplicate ACS GEOIDs:",
    acs["GEOID20"].duplicated().sum()
)

print("\nUNMATCHED ACS RECORD DETAILS")
print("=" * 40)

unmatched_acs = acs[
    acs["GEOID20"].isin(acs_only)
].copy()

print(
    unmatched_acs[
        ["GEOID20", "county", "tract"]
    ].to_string(index=False)
)
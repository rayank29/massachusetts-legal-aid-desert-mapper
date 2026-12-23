import geopandas as gpd

tract_path = (
    "data/geographic/census_2020/"
    "extracted_files/CENSUS2020_BLK_BG_TRCT/"
    "CENSUS2020TRACTS_POLY.shp"
)

tracts = gpd.read_file(tract_path)

print("\nDATASET OVERVIEW")
print("=" * 40)

print(f"\nNumber of census tracts: {len(tracts)}")

print("\nCoordinate reference system:")
print(tracts.crs)

print("\nColumns:")
print(tracts.columns.tolist())

print("\nFirst five records:")
print(tracts.head())

print("\nGEOGRAPHIC DATA VALIDATION")
print("=" * 40)

# Check for duplicate census tract identifiers
print(
    "Duplicate GEOIDs:",
    tracts["GEOID20"].duplicated().sum()
)

# Check for missing identifiers
print(
    "Missing GEOIDs:",
    tracts["GEOID20"].isna().sum()
)

# Check state codes
print(
    "State codes:",
    tracts["STATEFP20"].unique()
)

# Check for invalid geometries
print(
    "Invalid geometries:",
    (~tracts.geometry.is_valid).sum()
)

# Check for empty geometries
print(
    "Empty geometries:",
    tracts.geometry.is_empty.sum()
)

# Check for missing population values
print(
    "Missing population values:",
    tracts["POP20"].isna().sum()
)

from shapely.validation import explain_validity

# Find invalid geometries
invalid_tracts = tracts[~tracts.geometry.is_valid]

print("\nINVALID GEOMETRY DETAILS")
print("=" * 40)

for index, row in invalid_tracts.iterrows():

    print(f"\nRow index: {index}")
    print(f"GEOID: {row['GEOID20']}")
    print(f"Tract name: {row['NAMELSAD20']}")
    print(f"Problem: {explain_validity(row.geometry)}")

# Repair invalid geometries
print("\nGEOMETRY REPAIR")
print("=" * 40)

tracts_fixed = tracts.copy()

invalid_mask = ~tracts_fixed.geometry.is_valid

tracts_fixed.loc[invalid_mask, "geometry"] = (
    tracts_fixed.loc[invalid_mask].geometry.make_valid()
)

print("Invalid geometries before repair:", invalid_mask.sum())

print(
    "Invalid geometries after repair:",
    (~tracts_fixed.geometry.is_valid).sum()
)

print("\nRepaired geometry type:")

print(
    tracts_fixed.loc[invalid_mask, "geometry"].geom_type
)

from pathlib import Path

# Create processed data directory if necessary
output_directory = Path("data/processed")
output_directory.mkdir(parents=True, exist_ok=True)

# Save repaired geographic dataset
output_path = output_directory / "census_tracts_2020.gpkg"

tracts_fixed.to_file(
    output_path,
    driver="GPKG"
)

print(f"\nSaved cleaned geography to: {output_path}")
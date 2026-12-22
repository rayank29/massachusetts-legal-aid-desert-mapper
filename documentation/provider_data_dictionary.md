# Provider Data Dictionary

## Organizations

| Field | Description |
|---|---|
| organization_id | Unique identifier assigned by our project |
| organization_name | Official organization name |
| organization_type | Nonprofit, private firm, government, referral service, etc. |
| website | Official organization website |
| directory_url | URL of the directory listing |
| primary_address | Address listed in the directory |
| address_verified | Whether the address has been independently verified |
| source | Original source of the information |
| last_verified | Date the information was last checked |

## Services

| Field | Description |
|---|---|
| service_id | Unique identifier for the service record |
| organization_id | Organization providing the service |
| practice_area | Housing, immigration, employment, family, etc. |
| service_type | Representation, advice, information |
| eligibility | Eligibility requirements |
| languages | Languages offered |
| additional_details | Relevant information from the original listing |

## Locations

| Field | Description |
|---|---|
| location_id | Unique identifier for the location |
| organization_id | Organization associated with the location |
| address | Physical office address |
| city | Municipality |
| state | State |
| zip_code | ZIP code |
| latitude | Geographic latitude |
| longitude | Geographic longitude |
| location_source | Source used to establish the address |
| verification_status | Verified, unverified, or incomplete |

## Data Principles

1. Never assume an organization's primary address represents all its offices.
2. Preserve original source information.
3. Do not infer missing practice areas, languages, or eligibility requirements.
4. Distinguish between representation, advice, and information.
5. Record the source and verification status of geographic information.
6. Keep organizations, services, and physical locations as separate entities.
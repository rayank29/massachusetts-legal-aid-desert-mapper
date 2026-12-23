# Massachusetts Legal Aid Desert Mapper — Data Dictionary

## Organizations

| Field             | Description                                     |
| ----------------- | ----------------------------------------------- |
| organization_id   | Unique identifier assigned to each organization |
| organization_name | Official organization name                      |
| description       | Organization's description from MassLRF         |
| website           | External organization website                   |
| email             | Public contact email                            |
| phone             | Public contact phone number                     |
| listing_url       | Original MassLRF listing URL                    |

## Locations

| Field           | Description                               |
| --------------- | ----------------------------------------- |
| location_id     | Unique identifier for a physical location |
| organization_id | Associated organization                   |
| street_address  | Street address                            |
| city            | City or municipality                      |
| state           | State                                     |
| zip_code        | ZIP code                                  |
| latitude        | Geographic latitude                       |
| longitude       | Geographic longitude                      |

## Services

| Field           | Description                            |
| --------------- | -------------------------------------- |
| service_id      | Unique identifier for a service record |
| organization_id | Associated organization                |
| service_type    | Information, Advice, or Representation |
| legal_issue     | Legal issue addressed                  |
| service_area    | Geographic area served                 |
| income_limits   | Eligibility or income restrictions     |

## Data principles

- Preserve original source information wherever possible.
- Missing information should remain missing, not be inferred.
- Organizations may offer multiple service types and address multiple legal issues.
- Organizations may serve multiple geographic areas.
- A missing physical address does not mean an organization is inaccessible.
- Geographic service coverage does not necessarily indicate physical office presence.
- Provider counts do not measure legal service capacity.

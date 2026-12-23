
import re
import csv
import json
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin

def discover_listing_urls(page):
    """Find organization listing URLs in the MassLRF directory."""

    directory_url = "https://masslrf.org/en/programs/all"

    page.goto(
        directory_url,
        wait_until="networkidle",
        timeout=60000
    )

    links = page.locator(
        'a[href*="/en/programs/view/"]'
    )

    urls = []

    for link in links.all():
        href = link.get_attribute("href")

        if href:
            full_url = urljoin(directory_url, href)

            if full_url not in urls:
                urls.append(full_url)

    return urls

def clean_text(text):
    """Normalize whitespace in extracted text."""
    return re.sub(r"\s+", " ", text).strip()


def extract_label_values(content, label_source):
    """
    Extract values associated with a specific MassLRF label.

    Examples:
    service-types
    legal-issues-addressed
    service-areas
    income-limits
    """

    label = content.locator(
        f'app-label[src="{label_source}"]'
    )

    if label.count() == 0:
        return []

    # Find the container holding the label and its values.
    section = label.first.locator("xpath=../../..")

    values = section.locator(
        "span.ng-star-inserted"
    ).all_inner_texts()

    label_text = clean_text(label.first.inner_text())

    # Remove the label itself, empty elements, and separators.
    cleaned_values = [
        clean_text(value)
        for value in values
        if clean_text(value)
        and clean_text(value) != label_text
        and clean_text(value) != ","
    ]

    return cleaned_values



def extract_listing(page, url):
    """Extract structured information from one organization listing."""

    page.goto(
        url,
        wait_until="networkidle",
        timeout=60000
    )

    main = page.locator("main")
    content = main.first if main.count() > 0 else page.locator("body")

    # Organization name
    heading = content.locator("h1.no-margin")

    organization_name = (
        clean_text(heading.first.inner_text())
        if heading.count() > 0
        else ""
    )

    # Email
    email_links = content.locator('a[href^="mailto:"]')

    email = (
        email_links.first.get_attribute("href").replace("mailto:", "")
        if email_links.count() > 0
        else ""
    )

    # Website
    website = ""

    website_links = content.locator('a[href^="http"]')

    for link in website_links.all():
        href = link.get_attribute("href")

        if href and "masslrf.org" not in href:
            website = href
            break

    # Primary office address
    primary_address = ""

    office_label = content.locator(
        'app-label[src="office-locations"]'
    )

    if office_label.count() > 0:

        office_section = office_label.first.locator(
            "xpath=../../.."
        )

        office_block = office_section.locator(
            "div.mb-6"
        ).first

        if office_block.count() > 0:

            address_parts = (
                office_block.locator(":scope > div")
                .all_inner_texts()
            )

            # First three elements contain street, optional
            # additional address line, and city/state/ZIP.
            address_parts = [
                clean_text(part)
                for part in address_parts[:3]
                if clean_text(part)
            ]

            primary_address = ", ".join(address_parts)

    # Service information
    service_types = extract_label_values(
        content, "service-types"
    )

    legal_issues = extract_label_values(
        content, "legal-issues-addressed"
    )

    service_areas = extract_label_values(
        content, "service-areas"
    )

    income_limits = extract_label_values(
        content, "income-limits"
    )

    # Description
    paragraphs = content.locator("p")

    description = (
        clean_text(paragraphs.first.inner_text())
        if paragraphs.count() > 0
        else ""
    )

    return {
        "organization_name": organization_name,
        "email": email,
        "website": website,
        "primary_address": primary_address,
        "description": description,
        "service_types": service_types,
        "legal_issues": legal_issues,
        "service_areas": service_areas,
        "income_limits": income_limits,
        "listing_url": url,
    }

def export_listings(urls, output_path):
    """Extract multiple organizations and save them to a CSV file."""

    records = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            for i, url in enumerate(urls, start=1):

                print(f"Scraping organization {i}/{len(urls)}")

                record = extract_listing(page, url)
                records.append(record)

        finally:
            browser.close()

    # Convert list-valued fields into JSON strings
    for record in records:
        for field, value in record.items():
            if isinstance(value, list):
                record[field] = json.dumps(value)

    # Save records to CSV
    with open(output_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"\nSuccessfully exported {len(records)} organizations.")
    print(f"Saved to: {output_path}")


def inspect_listing(url):
    """Open a listing and print its extracted information."""

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            print("\nRUNNING UPDATED SCRAPER")
            record = extract_listing(page, url)

            print("\nEXTRACTED ORGANIZATION")
            print("=" * 40)

            for field, value in record.items():
                print(f"\n{field}: {value}")

        finally:
            browser.close()

def save_listing_urls(urls, output_path):
    """Save discovered organization URLs to a text file."""

    with open(output_path, "w", encoding="utf-8") as file:
        for url in urls:
            file.write(url + "\n")

    print(f"Saved {len(urls)} URLs to {output_path}")

def validate_export(csv_path):
    """Check an exported organization dataset for basic data quality."""

    required_fields = [
        "organization_name",
        "website",
        "listing_url"
    ]

    list_fields = [
        "service_types",
        "legal_issues",
        "service_areas",
        "income_limits"
    ]

    with open(csv_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        records = list(reader)

    print("\nDATA VALIDATION")
    print("=" * 40)

    # Check whether the dataset contains records
    print(f"Total organizations: {len(records)}")

    # Check required fields
    for field in required_fields:
        missing = sum(
            1 for record in records
            if not record[field].strip()
        )

        print(f"Missing {field}: {missing}")

    # Check duplicate organization names
    names = [
        record["organization_name"].strip().lower()
        for record in records
    ]

    duplicates = len(names) - len(set(names))

    print(f"Duplicate organization names: {duplicates}")

    # Check whether list fields contain valid JSON
    for field in list_fields:
        invalid = 0

        for record in records:
            try:
                json.loads(record[field])
            except (json.JSONDecodeError, TypeError):
                invalid += 1

        print(f"Invalid {field}: {invalid}")
        
if __name__ == "__main__":

    # Load previously discovered organization URLs
    urls_path = "data/raw/masslrf_urls.txt"
    output_path = "data/raw/masslrf_organizations.csv"

    with open(urls_path, "r", encoding="utf-8") as file:
        urls = [
            line.strip()
            for line in file
            if line.strip()
        ]

    print(f"Found {len(urls)} organization URLs.")

    # Extract all organization listings
    export_listings(urls, output_path)

    # Validate the exported dataset
    validate_export(output_path)

import csv
import json
import re
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright


INPUT_PATH = "data/raw/masslrf_organizations.csv"
OUTPUT_PATH = "data/processed/website_address_candidates.csv"

# Search these types of pages on each organization's website.
CONTACT_KEYWORDS = [
    "contact",
    "locations",
    "office",
    "about",
    "visit",
]

# Basic Massachusetts street-address pattern.
ADDRESS_PATTERN = re.compile(
    r"\b(\d{1,6}\s+[A-Za-z0-9.'#\- ]+?"
    r"(?:Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|"
    r"Boulevard|Blvd\.?|Drive|Dr\.?|Lane|Ln\.?|"
    r"Way|Court|Ct\.?|Place|Pl\.?|Highway|Hwy\.?))"
    r"\s*,?\s*"
    r"(?:Suite|Ste\.?|Floor|Fl\.?)?\s*[\w\-]*\s*,?\s*"
    r"([A-Za-z .'-]+),\s*MA\s+(\d{5}(?:-\d{4})?)",
    re.IGNORECASE,
)


def clean_text(value):
    return re.sub(r"\s+", " ", str(value)).strip()


def collect_json_addresses(data):
    """Recursively find Massachusetts PostalAddress objects."""

    results = []

    if isinstance(data, dict):

        address = data.get("address")

        if isinstance(address, dict):
            if address.get("addressRegion", "").upper() == "MA":

                street = address.get("streetAddress", "")
                city = address.get("addressLocality", "")
                zipcode = address.get("postalCode", "")

                if street and city:
                    results.append(
                        f"{street}, {city}, MA {zipcode}".strip()
                    )

        for value in data.values():
            results.extend(collect_json_addresses(value))

    elif isinstance(data, list):
        for item in data:
            results.extend(collect_json_addresses(item))

    return results


def extract_addresses(page):
    """Extract address candidates from a webpage."""

    candidates = []

    # First look for structured address information.
    scripts = page.locator(
        'script[type="application/ld+json"]'
    ).all_inner_texts()

    for script in scripts:
        try:
            data = json.loads(script)
            candidates.extend(collect_json_addresses(data))
        except (json.JSONDecodeError, TypeError):
            continue

    # Then search visible webpage text.
    try:
        body_text = page.locator("body").inner_text(timeout=10000)
        body_text = clean_text(body_text)

        for match in ADDRESS_PATTERN.finditer(body_text):
            street, city, zipcode = match.groups()

            candidates.append(
                f"{street}, {city}, MA {zipcode}"
            )

    except Exception:
        pass

    return candidates


def find_contact_pages(page, homepage):
    """Find relevant internal contact/location pages."""

    homepage_domain = urlparse(homepage).netloc

    links = page.locator("a").evaluate_all(
        """links => links.map(link => ({
            href: link.href,
            text: link.innerText || ""
        }))"""
    )

    results = []

    for link in links:

        url = link["href"]
        text = link["text"].lower()

        if not url.startswith("http"):
            continue

        if urlparse(url).netloc != homepage_domain:
            continue

        searchable = url.lower() + " " + text.lower()

        if any(word in searchable for word in CONTACT_KEYWORDS):
            if url != homepage and url not in results:
                results.append(url)

    return results[:5]


def inspect_website(page, website):
    """Search an organization's website for its primary office."""

    if not website:
        return [], ""

    if not website.startswith(("http://", "https://")):
        website = "https://" + website

    candidates = []
    source_urls = []

    try:
        page.goto(
            website,
            wait_until="domcontentloaded",
            timeout=30000
        )

        homepage = page.url

        # Search homepage.
        candidates.extend(extract_addresses(page))
        source_urls.append(homepage)

        # Search relevant internal pages.
        contact_pages = find_contact_pages(page, homepage)

        for url in contact_pages:

            try:
                page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=20000
                )

                candidates.extend(extract_addresses(page))
                source_urls.append(page.url)

            except Exception:
                continue

    except Exception as error:
        print(f"Website error: {error}")

    # Remove duplicate addresses.
    unique_candidates = list(dict.fromkeys(
        clean_text(address) for address in candidates
    ))

    return unique_candidates, "; ".join(source_urls)


def main():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        organizations = list(csv.DictReader(file))

    # Only process organizations without an existing address.
    missing = [
        org for org in organizations
        if not org["primary_address"].strip()
    ]

    print(f"Organizations to investigate: {len(missing)}")

    results = []

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()

        try:

            for i, organization in enumerate(missing, start=1):

                name = organization["organization_name"]
                website = organization["website"]

                print(
                    f"\nSearching {i}/{len(missing)}: {name}"
                )

                candidates, source_urls = inspect_website(
                    page, website
                )

                if len(candidates) == 1:
                    status = "one_candidate"
                    address = candidates[0]

                elif len(candidates) > 1:
                    status = "multiple_candidates_review"
                    address = ""

                else:
                    status = "no_address_found"
                    address = ""

                results.append({
                    "organization_name": name,
                    "website": website,
                    "candidate_primary_address": address,
                    "other_candidates": json.dumps(candidates),
                    "source_urls": source_urls,
                    "review_status": status,
                    "listing_url": organization["listing_url"],
                })

                print(f"Status: {status}")

        finally:
            browser.close()

    with open(
        OUTPUT_PATH,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = results[0].keys()

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 45)
    print("WEBSITE ADDRESS SEARCH COMPLETE")
    print("=" * 45)

    print(f"Organizations investigated: {len(results)}")
    print(
        "One candidate:",
        sum(r["review_status"] == "one_candidate" for r in results)
    )
    print(
        "Multiple candidates:",
        sum(
            r["review_status"] == "multiple_candidates_review"
            for r in results
        )
    )
    print(
        "No address found:",
        sum(r["review_status"] == "no_address_found" for r in results)
    )

    print(f"\nSaved results to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

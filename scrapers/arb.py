from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlencode
from utils.common import polite_get, robots_allows, sleep_delay

BASE = "https://www.architects-register.org.uk"
SEARCH_PATH = "/search"

def build_search_url(query, page=1):
    qs = {"q": query, "page": page}
    return f"{BASE}{SEARCH_PATH}?{urlencode(qs)}"

def parse_result_card(card, base_url):
    name_el = card.select_one("h3, h2, .result__name, .card-title, .name")
    reg_el = card.select_one(".reg, .registration, .meta, .details")
    employer_el = card.select_one(".employer, .practice, .result__employer")
    loc_el = card.select_one(".location, .result__location, .address")
    profile_el = card.select_one("a[href]")

    name = name_el.get_text(strip=True) if name_el else ""
    reg = reg_el.get_text(strip=True) if reg_el else ""
    employer = employer_el.get_text(strip=True) if employer_el else ""
    location = loc_el.get_text(strip=True) if loc_el else ""
    profile_url = urljoin(base_url, profile_el.get("href")) if profile_el else ""
    return {
        "name": name,
        "registration": reg,
        "employer": employer,
        "location": location,
        "profile_url": profile_url
    }

def scrape_arb_register(query="London", max_pages=3, delay=1.5):
    rows = []
    for page in range(1, int(max_pages) + 1):
        url = build_search_url(query, page=page)
        if not robots_allows(url):
            break
        resp = polite_get(url)
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select(".result, .search-result, .card, li")
        if not cards:
            break
        for c in cards:
            item = parse_result_card(c, BASE)
            if not item.get("name"):
                continue
            rows.append({
                "source": "ARB",
                "person_name": item["name"],
                "person_title": "Registered Architect",
                "registration": item.get("registration", ""),
                "practice_name": item.get("employer", ""),
                "location": item.get("location", ""),
                "profile_url": item.get("profile_url", ""),
                "website": "",
            })
            sleep_delay(delay)
        sleep_delay(delay)
    return rows

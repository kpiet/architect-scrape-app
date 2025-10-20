from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlencode
from utils.common import polite_get, robots_allows, sleep_delay
import re

BASE = "https://www.architecture.com"
SEARCH_PATH = "/find-an-architect/practices"

def build_search_url(query, page=1):
    qs = {"q": query, "page": page}
    return f"{BASE}{SEARCH_PATH}?{urlencode(qs)}"

def parse_listing_card(card, base_url):
    name_el = card.select_one("h3, h2, .practice-card__title, .card__title")
    link_el = card.select_one("a[href]")
    loc_el = card.select_one(".practice-card__location, .location, .address")
    name = name_el.get_text(strip=True) if name_el else ""
    href = urljoin(base_url, link_el.get("href")) if link_el else ""
    location = loc_el.get_text(strip=True) if loc_el else ""
    return {"practice_name": name, "profile_url": href, "location": location}

def parse_practice_profile(html):
    soup = BeautifulSoup(html, "lxml")
    website = ""
    # Try common 'Website' link variants
    site_el = soup.find(lambda tag: tag.name == "a" and tag.get("href", "").startswith("http") and ("Website" in tag.get_text(strip=True) or "website" in tag.get_text(strip=True).lower()))
    if site_el and site_el.get("href"):
        website = site_el.get("href").strip()
    # Collect people with leadership titles
    people = []
    for el in soup.select(".team-member, .people, .person, .profile-person, .key-people li, .team-list li, .profile__people li"):
        text = el.get_text(" ", strip=True)
        if not text:
            continue
        if re.search(r"director|principal|partner|founder|managing|owner|partner", text, re.I):
            cleaned = re.sub(r"\s+", " ", text)
            # naive split on '-' or '–'
            parts = re.split(r"\s[–-]\s", cleaned, maxsplit=1)
            if len(parts) == 2:
                people.append({"person_name": parts[0], "person_title": parts[1]})
            else:
                people.append({"person_name": cleaned, "person_title": ""})
    return website, people

def scrape_riba_practices(query="London", max_pages=3, delay=1.5):
    rows = []
    for page in range(1, int(max_pages) + 1):
        url = build_search_url(query, page=page)
        if not robots_allows(url):
            break
        resp = polite_get(url)
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select(".practice-card, .search-results .card, article")
        if not cards:
            break
        for c in cards:
            item = parse_listing_card(c, BASE)
            if item.get("profile_url"):
                if robots_allows(item["profile_url"]):
                    prof = polite_get(item["profile_url"])
                    website, leaders = parse_practice_profile(prof.text)
                else:
                    website, leaders = "", []
                if leaders:
                    for lead in leaders:
                        rows.append({
                            "source": "RIBA",
                            "practice_name": item["practice_name"],
                            "person_name": lead.get("person_name", ""),
                            "person_title": lead.get("person_title", ""),
                            "website": website,
                            "location": item.get("location", ""),
                            "profile_url": item.get("profile_url", ""),
                        })
                else:
                    rows.append({
                        "source": "RIBA",
                        "practice_name": item["practice_name"],
                        "person_name": "",
                        "person_title": "",
                        "website": website,
                        "location": item.get("location", ""),
                        "profile_url": item.get("profile_url", ""),
                    })
                sleep_delay(delay)
        sleep_delay(delay)
    return rows

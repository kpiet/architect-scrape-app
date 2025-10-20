import time
import requests
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

DEFAULT_HEADERS = {
    "User-Agent": "HolcmanArchitectsScraper/1.0 (+https://example.com/contact)"
}

def polite_get(url, headers=None, timeout=25):
    h = DEFAULT_HEADERS.copy()
    if headers:
        h.update(headers)
    resp = requests.get(url, headers=h, timeout=timeout)
    resp.raise_for_status()
    return resp

def robots_allows(url, user_agent=DEFAULT_HEADERS["User-Agent"]):
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        r = requests.get(robots_url, timeout=10)
        if r.status_code != 200:
            return True
        rp = RobotFileParser()
        rp.parse(r.text.splitlines())
        return rp.can_fetch(user_agent, url)
    except Exception:
        return True

def sleep_delay(seconds):
    if seconds and seconds > 0:
        time.sleep(seconds)

import time
import requests

API = "https://api.example.com/orders"


def fetch_page(page):
    """Download one page of orders."""
    response = requests.get(API, params={"page": page}, timeout=10)
    response.raise_for_status()
    return response.json()["orders"]


def fetch_with_retry(page, attempts=4):
    """Try again when the server is busy, waiting longer each time."""
    for attempt in range(attempts):
        try:
            return fetch_page(page)
        except requests.HTTPError as error:
            if error.response.status_code != 429:
                raise
            wait = 2 ** attempt
            print(f"busy, waiting {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"page {page} failed {attempts} times")


def fetch_all():
    orders = []
    page = 1
    while batch := fetch_with_retry(page):
        orders.extend(batch)
        page += 1
    return orders

import logging
import time
from urllib.parse import quote, urljoin, urlsplit

import requests

from config.config import (
    API_BACKOFF_FACTOR, API_BASE_URL, API_RETRIES, API_TIMEOUT, NWS_USER_AGENT, SERVICE,
)

logger = logging.getLogger(SERVICE)


def _get_json(url):
    for attempt in range(API_RETRIES):
        try:
            response = requests.get(
                url, timeout=API_TIMEOUT,
                headers={"User-Agent": NWS_USER_AGENT, "Accept": "application/geo+json"},
            )
            if response.status_code == 429 or response.status_code >= 500:
                response.raise_for_status()
            break
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError):
            if attempt == API_RETRIES - 1:
                raise
            logger.warning("Retrying weather API request (%s/%s)", attempt + 1, API_RETRIES)
            time.sleep(API_BACKOFF_FACTOR ** attempt)
    response.raise_for_status()
    result = response.json()
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object from the weather API")
    return result


def get_station_data(station_id):
    return _get_json(f"{API_BASE_URL}/stations/{quote(station_id, safe='')}")


def get_observations(station_id):
    url = f"{API_BASE_URL}/stations/{quote(station_id, safe='')}/observations"
    origin = urlsplit(API_BASE_URL)[:2]
    seen = set()
    observations = []
    while url:
        if url in seen or urlsplit(url)[:2] != origin:
            raise ValueError("Unexpected weather API pagination URL")
        seen.add(url)
        data = _get_json(url)
        features = data.get("features")
        if not isinstance(features, list):
            raise ValueError("Missing or invalid weather API observations")
        observations.extend(features)
        next_url = (data.get("pagination") or {}).get("next")
        url = urljoin(url, next_url) if next_url else None
    return observations


def extract_data(station_id):
    if not isinstance(station_id, str) or not station_id.strip():
        raise ValueError("A non-empty NWS station ID is required")
    station_id = station_id.strip().upper()
    return get_station_data(station_id), get_observations(station_id)

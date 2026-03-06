"""
ebird_nearby.py
---------------
Fetches recent nearby bird observations from the eBird API and prints
a formatted list of sightings.

eBird API endpoint:
  GET https://api.ebird.org/v2/data/obs/geo/recent

Required environment variable:
  EBIRD_API_KEY  — your eBird API key (get one at https://ebird.org/api/keygen)

Usage:
  python ebird_nearby.py
"""

import os
import requests
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()


# ---------------------------------------------------------------------------
# Configuration — edit these defaults or pass them as input at runtime
# ---------------------------------------------------------------------------

LAT = 40.75545       # Latitude  (default: 27th & Old Cheney, Lincoln, NE)
LNG = -96.68253     # Longitude (default: 27th & Old Cheney, Lincoln, NE)
BACK = 7            # How many days back to look (1–30, default 14)
DIST = 25           # Search radius in km (0–50, default 25)


# ---------------------------------------------------------------------------
# API call
# ---------------------------------------------------------------------------

def fetch_nearby_observations(lat: float, lng: float, back: int, dist: int) -> list:
    """
    Query the eBird API for recent nearby observations.

    Parameters
    ----------
    lat   : Latitude of the search centre
    lng   : Longitude of the search centre
    back  : Number of days back to include (max 30)
    dist  : Search radius in kilometres (max 50)

    Returns
    -------
    List of observation dicts returned by the API.
    """
    api_key = os.environ.get("EBIRD_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "EBIRD_API_KEY environment variable is not set.\n"
            "Get a key at https://ebird.org/api/keygen and add it to your .env file."
        )

    url = "https://api.ebird.org/v2/data/obs/geo/recent"
    headers = {"X-eBirdApiToken": api_key}
    params = {
        "lat": lat,
        "lng": lng,
        "back": back,
        "dist": dist,
        "fmt": "json",
    }

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()   # Raises an error for 4xx / 5xx responses
    return response.json()


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

def display_observations(observations: list, lat: float, lng: float,
                         back: int, dist: int) -> None:
    """Print a readable summary of nearby bird observations."""
    print("\n" + "=" * 60)
    print("  🐦  What's Flying Today — eBird Nearby Observations")
    print("=" * 60)
    print(f"  Location : {lat}, {lng}")
    print(f"  Radius   : {dist} km")
    print(f"  Last     : {back} day(s)")
    print(f"  Found    : {len(observations)} observation(s)")
    print("=" * 60 + "\n")

    if not observations:
        print("No observations found. Try increasing 'back' or 'dist'.")
        return

    for obs in observations:
        common_name   = obs.get("comName", "Unknown")
        sci_name      = obs.get("sciName", "")
        location_name = obs.get("locName", "Unknown location")
        obs_date      = obs.get("obsDt", "")
        how_many      = obs.get("howMany", "?")

        # Reformat date string if present (e.g. "2024-05-10 07:32" → "10 May 2024 07:32")
        try:
            dt = datetime.strptime(obs_date, "%Y-%m-%d %H:%M")
            obs_date = dt.strftime("%d %b %Y %H:%M")
        except ValueError:
            pass  # Keep original string if format differs

        print(f"  🐦 {common_name}  ({sci_name})")
        print(f"     📍 {location_name}")
        print(f"     📅 {obs_date}   Count: {how_many}")
        print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print(f"Searching for birds near ({LAT}, {LNG})...")

    observations = fetch_nearby_observations(
        lat=LAT,
        lng=LNG,
        back=BACK,
        dist=DIST,
    )

    display_observations(observations, LAT, LNG, BACK, DIST)


if __name__ == "__main__":
    main()
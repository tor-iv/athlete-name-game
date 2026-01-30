#!/usr/bin/env python3
"""
Sports Reference Scraper

Scrapes historical player data from Sports-Reference sites.
Use responsibly - includes rate limiting to avoid overloading servers.

Sites:
- basketball-reference.com
- pro-football-reference.com
- baseball-reference.com
- hockey-reference.com

Usage:
    python scrape_sports_reference.py [--sport nba|nfl|mlb|nhl|all]
"""

import json
import time
import re
import urllib.request
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from typing import List, Dict, Optional
import argparse

# Be respectful - 2 second delay between requests
REQUEST_DELAY = 2.0

class PlayerTableParser(HTMLParser):
    """Parse player tables from Sports Reference sites."""

    def __init__(self):
        super().__init__()
        self.players = []
        self.in_table = False
        self.in_row = False
        self.in_player_cell = False
        self.current_player = None
        self.current_data = ""

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)

        if tag == "table" and "players" in attrs_dict.get("id", ""):
            self.in_table = True
        elif tag == "tr" and self.in_table:
            self.in_row = True
        elif tag == "td" and self.in_row:
            data_stat = attrs_dict.get("data-stat", "")
            if data_stat == "player":
                self.in_player_cell = True
        elif tag == "a" and self.in_player_cell:
            href = attrs_dict.get("href", "")
            if "/players/" in href:
                self.current_player = {"href": href}

    def handle_endtag(self, tag):
        if tag == "table":
            self.in_table = False
        elif tag == "tr":
            self.in_row = False
            if self.current_player and self.current_data:
                self.current_player["name"] = self.current_data.strip()
                self.players.append(self.current_player)
            self.current_player = None
            self.current_data = ""
        elif tag == "td":
            self.in_player_cell = False

    def handle_data(self, data):
        if self.in_player_cell and self.current_player is not None:
            self.current_data += data

def normalize_for_search(name: str) -> str:
    """Normalize a name for search matching."""
    normalized = unicodedata.normalize('NFD', name)
    normalized = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    normalized = normalized.lower().strip()
    normalized = re.sub(r"[''`]", "", normalized)
    normalized = re.sub(r"[^a-z0-9\s-]", "", normalized)
    return normalized

def fetch_page(url: str) -> Optional[str]:
    """Fetch a page with proper headers and rate limiting."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (educational project - athlete name game)',
            'Accept': 'text/html,application/xhtml+xml',
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"  Error fetching {url}: {e}")
        return None

def scrape_basketball_reference() -> List[Dict]:
    """Scrape NBA players from basketball-reference.com"""
    print("Scraping Basketball Reference...")
    players = []

    # Players are organized by first letter of last name
    for letter in "abcdefghijklmnopqrstuvwxyz":
        url = f"https://www.basketball-reference.com/players/{letter}/"
        print(f"  Fetching players starting with '{letter.upper()}'...")

        html = fetch_page(url)
        if not html:
            continue

        parser = PlayerTableParser()
        parser.feed(html)

        for p in parser.players:
            name = p.get("name", "")
            if name:
                search_terms = [normalize_for_search(name)]
                # Add first and last name
                parts = name.split()
                if len(parts) > 1:
                    if len(parts[0]) > 3:
                        search_terms.append(normalize_for_search(parts[0]))
                    if len(parts[-1]) > 3:
                        search_terms.append(normalize_for_search(parts[-1]))

                players.append({
                    "id": normalize_for_search(name).replace(" ", "-"),
                    "name": name,
                    "searchTerms": list(set(search_terms)),
                    "sport": "basketball",
                    "league": "NBA"
                })

        print(f"    Found {len(parser.players)} players")
        time.sleep(REQUEST_DELAY)

    return players

def scrape_profootball_reference() -> List[Dict]:
    """Scrape NFL players from pro-football-reference.com"""
    print("Scraping Pro Football Reference...")
    players = []

    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        url = f"https://www.pro-football-reference.com/players/{letter}/"
        print(f"  Fetching players starting with '{letter}'...")

        html = fetch_page(url)
        if not html:
            continue

        # Parse player links from the page
        # Looking for pattern: <a href="/players/X/XxxxYy00.htm">Name</a>
        pattern = r'<a href="/players/[A-Z]/[^"]+\.htm">([^<]+)</a>'
        matches = re.findall(pattern, html)

        for name in matches:
            name = name.strip()
            if name and len(name) > 2:
                search_terms = [normalize_for_search(name)]
                parts = name.split()
                if len(parts) > 1:
                    if len(parts[0]) > 3:
                        search_terms.append(normalize_for_search(parts[0]))
                    if len(parts[-1]) > 3:
                        search_terms.append(normalize_for_search(parts[-1]))

                players.append({
                    "id": normalize_for_search(name).replace(" ", "-"),
                    "name": name,
                    "searchTerms": list(set(search_terms)),
                    "sport": "football",
                    "league": "NFL"
                })

        print(f"    Found {len(matches)} players")
        time.sleep(REQUEST_DELAY)

    return players

def scrape_baseball_reference() -> List[Dict]:
    """Scrape MLB players from baseball-reference.com"""
    print("Scraping Baseball Reference...")
    players = []

    for letter in "abcdefghijklmnopqrstuvwxyz":
        url = f"https://www.baseball-reference.com/players/{letter}/"
        print(f"  Fetching players starting with '{letter.upper()}'...")

        html = fetch_page(url)
        if not html:
            continue

        # Parse player links
        pattern = r'<a href="/players/[a-z]/[^"]+\.shtml">([^<]+)</a>'
        matches = re.findall(pattern, html)

        for name in matches:
            name = name.strip()
            if name and len(name) > 2:
                search_terms = [normalize_for_search(name)]
                parts = name.split()
                if len(parts) > 1:
                    if len(parts[0]) > 3:
                        search_terms.append(normalize_for_search(parts[0]))
                    if len(parts[-1]) > 3:
                        search_terms.append(normalize_for_search(parts[-1]))

                players.append({
                    "id": normalize_for_search(name).replace(" ", "-"),
                    "name": name,
                    "searchTerms": list(set(search_terms)),
                    "sport": "baseball",
                    "league": "MLB"
                })

        print(f"    Found {len(matches)} players")
        time.sleep(REQUEST_DELAY)

    return players

def scrape_hockey_reference() -> List[Dict]:
    """Scrape NHL players from hockey-reference.com"""
    print("Scraping Hockey Reference...")
    players = []

    for letter in "abcdefghijklmnopqrstuvwxyz":
        url = f"https://www.hockey-reference.com/players/{letter}/"
        print(f"  Fetching players starting with '{letter.upper()}'...")

        html = fetch_page(url)
        if not html:
            continue

        # Parse player links
        pattern = r'<a href="/players/[a-z]/[^"]+\.html">([^<]+)</a>'
        matches = re.findall(pattern, html)

        for name in matches:
            name = name.strip()
            if name and len(name) > 2 and not name.startswith("Player"):
                search_terms = [normalize_for_search(name)]
                parts = name.split()
                if len(parts) > 1:
                    if len(parts[0]) > 3:
                        search_terms.append(normalize_for_search(parts[0]))
                    if len(parts[-1]) > 3:
                        search_terms.append(normalize_for_search(parts[-1]))

                players.append({
                    "id": normalize_for_search(name).replace(" ", "-"),
                    "name": name,
                    "searchTerms": list(set(search_terms)),
                    "sport": "hockey",
                    "league": "NHL"
                })

        print(f"    Found {len(matches)} players")
        time.sleep(REQUEST_DELAY)

    return players

def deduplicate(players: List[Dict]) -> List[Dict]:
    """Remove duplicates, keeping entry with most search terms."""
    seen = {}
    for p in players:
        pid = p["id"]
        if pid not in seen or len(p["searchTerms"]) > len(seen[pid]["searchTerms"]):
            seen[pid] = p
    return list(seen.values())

def main():
    parser = argparse.ArgumentParser(description="Scrape Sports Reference sites")
    parser.add_argument("--sport", choices=["nba", "nfl", "mlb", "nhl", "all"],
                       default="all", help="Which sport to scrape")
    parser.add_argument("--output", type=str, default=None,
                       help="Output JSON file path")
    args = parser.parse_args()

    print("=" * 60)
    print("Sports Reference Scraper")
    print("=" * 60)
    print("\nNOTE: This scraper respects rate limits (2s between requests).")
    print("Full scrape of all sports takes approximately 4-5 minutes.\n")

    all_players = []

    if args.sport in ["nba", "all"]:
        all_players.extend(scrape_basketball_reference())

    if args.sport in ["nfl", "all"]:
        all_players.extend(scrape_profootball_reference())

    if args.sport in ["mlb", "all"]:
        all_players.extend(scrape_baseball_reference())

    if args.sport in ["nhl", "all"]:
        all_players.extend(scrape_hockey_reference())

    print("\n--- Processing ---")
    print(f"Total players found: {len(all_players)}")

    all_players = deduplicate(all_players)
    print(f"After deduplication: {len(all_players)}")

    # Count by league
    counts = {}
    for p in all_players:
        league = p["league"]
        counts[league] = counts.get(league, 0) + 1

    print("\nBy league:")
    for league, count in sorted(counts.items()):
        print(f"  {league}: {count}")

    # Save
    output_path = args.output
    if not output_path:
        output_path = Path(__file__).parent / f"sports_reference_{args.sport}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"athletes": all_players}, f, indent=2, ensure_ascii=False)

    print(f"\nSaved to: {output_path}")
    print("=" * 60)

if __name__ == "__main__":
    main()

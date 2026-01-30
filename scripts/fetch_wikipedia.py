#!/usr/bin/env python3
"""
Wikipedia Athlete Fetcher

Fetches athlete names from Wikipedia lists using the MediaWiki API.
No authentication required.

Usage:
    python fetch_wikipedia.py --output athletes_wiki.json
"""

import json
import re
import time
import urllib.request
import urllib.parse
import unicodedata
from typing import List, Dict, Set
import argparse

REQUEST_DELAY = 0.5  # Be nice to Wikipedia

def normalize_for_search(name: str) -> str:
    """Normalize a name for search matching."""
    normalized = unicodedata.normalize('NFD', name)
    normalized = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    normalized = normalized.lower().strip()
    normalized = re.sub(r"[''`]", "", normalized)
    normalized = re.sub(r"[^a-z0-9\s-]", "", normalized)
    return normalized

def make_id(name: str) -> str:
    """Generate a unique ID for an athlete."""
    return normalize_for_search(name).replace(" ", "-")

def generate_search_terms(name: str) -> List[str]:
    """Generate search terms from a full name."""
    terms = [normalize_for_search(name)]
    parts = name.split()
    if len(parts) > 0 and len(parts[0]) > 3:
        terms.append(normalize_for_search(parts[0]))
    if len(parts) > 1 and len(parts[-1]) > 3:
        terms.append(normalize_for_search(parts[-1]))
    return list(set(terms))

def fetch_wikipedia_api(title: str) -> dict:
    """Fetch page content from Wikipedia API."""
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "titles": title,
        "prop": "revisions",
        "rvprop": "content",
        "format": "json",
        "rvslots": "main"
    }
    full_url = f"{url}?{urllib.parse.urlencode(params)}"

    try:
        req = urllib.request.Request(full_url, headers={
            'User-Agent': 'AthleteNameGame/1.0 (Educational project)'
        })
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"  Error fetching {title}: {e}")
        return {}

def extract_names_from_wikitext(content: str) -> List[str]:
    """Extract athlete names from Wikipedia list page content."""
    names = []

    # Pattern 1: [[Name]] or [[Name|Display Name]]
    wiki_links = re.findall(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]', content)

    for link in wiki_links:
        # Skip non-name links (categories, files, etc.)
        if ':' in link or link.startswith('File') or link.startswith('Image'):
            continue
        # Skip section links
        if '#' in link:
            link = link.split('#')[0]
        # Skip lists and other meta pages
        if 'List of' in link or 'Category:' in link:
            continue

        name = link.strip()
        # Basic validation: names usually have 2-4 words
        words = name.split()
        if 1 < len(words) <= 5 and len(name) > 3:
            # Check if it looks like a name (capitalized words)
            if all(w[0].isupper() or w in ['de', 'van', 'von', 'la', 'el', 'al'] for w in words if w):
                names.append(name)

    return list(set(names))

def fetch_category_members(category: str, limit: int = 500) -> List[str]:
    """Fetch all pages in a Wikipedia category."""
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": f"Category:{category}",
        "cmlimit": str(limit),
        "cmtype": "page",
        "format": "json"
    }
    full_url = f"{url}?{urllib.parse.urlencode(params)}"

    try:
        req = urllib.request.Request(full_url, headers={
            'User-Agent': 'AthleteNameGame/1.0 (Educational project)'
        })
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode())
            members = data.get('query', {}).get('categorymembers', [])
            return [m['title'] for m in members if not m['title'].startswith('List of')]
    except Exception as e:
        print(f"  Error fetching category {category}: {e}")
        return []

def fetch_nba_players() -> List[Dict]:
    """Fetch NBA players from Wikipedia."""
    print("Fetching NBA players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    # Fetch from categories
    categories = [
        "National Basketball Association players",
        "NBA All-Stars",
        "Basketball Hall of Fame inductees"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'basketball',
                'league': 'NBA'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_nfl_players() -> List[Dict]:
    """Fetch NFL players from Wikipedia."""
    print("Fetching NFL players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "National Football League players",
        "Pro Football Hall of Fame inductees",
        "NFL Pro Bowl players"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'football',
                'league': 'NFL'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_mlb_players() -> List[Dict]:
    """Fetch MLB players from Wikipedia."""
    print("Fetching MLB players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "Major League Baseball players",
        "National Baseball Hall of Fame inductees",
        "Major League Baseball All-Stars"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'baseball',
                'league': 'MLB'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_nhl_players() -> List[Dict]:
    """Fetch NHL players from Wikipedia."""
    print("Fetching NHL players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "National Hockey League players",
        "Hockey Hall of Fame inductees",
        "NHL All-Stars"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'hockey',
                'league': 'NHL'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_soccer_players() -> List[Dict]:
    """Fetch soccer players from Wikipedia."""
    print("Fetching Soccer players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "Premier League players",
        "La Liga players",
        "Serie A players",
        "Bundesliga players",
        "FIFA World Cup-winning players",
        "Ballon d'Or winners"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'soccer',
                'league': 'Soccer'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_tennis_players() -> List[Dict]:
    """Fetch tennis players from Wikipedia."""
    print("Fetching Tennis players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "Grand Slam (tennis) champions",
        "World number 1 ranked male tennis players",
        "World number 1 ranked female tennis players"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'tennis',
                'league': 'Tennis'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_golf_players() -> List[Dict]:
    """Fetch golf players from Wikipedia."""
    print("Fetching Golf players from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "PGA Tour golfers",
        "World Golf Hall of Fame inductees",
        "Major golf championship winners"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'golf',
                'league': 'Golf'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_olympic_athletes() -> List[Dict]:
    """Fetch Olympic athletes from Wikipedia."""
    print("Fetching Olympic athletes from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "Olympic gold medalists in athletics (track and field)",
        "Olympic gold medalists in swimming",
        "Olympic gold medalists in gymnastics"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'olympics',
                'league': 'Olympics'
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def fetch_boxing_mma() -> List[Dict]:
    """Fetch boxing and MMA athletes from Wikipedia."""
    print("Fetching Boxing/MMA athletes from Wikipedia...")
    athletes = []
    seen: Set[str] = set()

    categories = [
        "World boxing champions",
        "International Boxing Hall of Fame inductees",
        "Ultimate Fighting Championship champions"
    ]

    for category in categories:
        print(f"  Category: {category}")
        names = fetch_category_members(category, limit=500)
        print(f"    Found {len(names)} entries")

        league = "MMA" if "Ultimate" in category else "Boxing"

        for name in names:
            if name in seen:
                continue
            seen.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'combat',
                'league': league
            })

        time.sleep(REQUEST_DELAY)

    return athletes

def main():
    parser = argparse.ArgumentParser(description='Fetch athletes from Wikipedia')
    parser.add_argument('--output', '-o', default='athletes_wiki.json', help='Output file')
    parser.add_argument('--merge', help='Existing athletes.json to merge with')
    parser.add_argument('--sports', nargs='+',
                       choices=['nba', 'nfl', 'mlb', 'nhl', 'soccer', 'tennis', 'golf', 'olympics', 'combat', 'all'],
                       default=['all'], help='Sports to fetch')
    args = parser.parse_args()

    print("=" * 60)
    print("Wikipedia Athlete Fetcher")
    print("=" * 60)

    all_athletes = []
    sports = args.sports if 'all' not in args.sports else ['nba', 'nfl', 'mlb', 'nhl', 'soccer', 'tennis', 'golf', 'olympics', 'combat']

    if 'nba' in sports:
        all_athletes.extend(fetch_nba_players())
    if 'nfl' in sports:
        all_athletes.extend(fetch_nfl_players())
    if 'mlb' in sports:
        all_athletes.extend(fetch_mlb_players())
    if 'nhl' in sports:
        all_athletes.extend(fetch_nhl_players())
    if 'soccer' in sports:
        all_athletes.extend(fetch_soccer_players())
    if 'tennis' in sports:
        all_athletes.extend(fetch_tennis_players())
    if 'golf' in sports:
        all_athletes.extend(fetch_golf_players())
    if 'olympics' in sports:
        all_athletes.extend(fetch_olympic_athletes())
    if 'combat' in sports:
        all_athletes.extend(fetch_boxing_mma())

    print(f"\nTotal athletes fetched: {len(all_athletes)}")

    # Merge with existing if specified
    if args.merge:
        print(f"Merging with: {args.merge}")
        with open(args.merge, 'r', encoding='utf-8') as f:
            existing = json.load(f).get('athletes', [])
        existing_by_id = {a['id']: a for a in existing}

        for athlete in all_athletes:
            if athlete['id'] not in existing_by_id:
                existing_by_id[athlete['id']] = athlete
            else:
                # Merge search terms
                existing_terms = set(existing_by_id[athlete['id']]['searchTerms'])
                new_terms = set(athlete['searchTerms'])
                existing_by_id[athlete['id']]['searchTerms'] = list(existing_terms | new_terms)

        all_athletes = sorted(existing_by_id.values(), key=lambda x: x['name'])

    print(f"Final count: {len(all_athletes)}")

    # Count by league
    counts = {}
    for a in all_athletes:
        league = a.get('league', 'Other')
        counts[league] = counts.get(league, 0) + 1

    print("\nBy league:")
    for league, count in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {league}: {count}")

    # Save
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump({'athletes': all_athletes}, f, indent=2, ensure_ascii=False)

    print(f"\nSaved to: {args.output}")
    print("=" * 60)

if __name__ == '__main__':
    main()

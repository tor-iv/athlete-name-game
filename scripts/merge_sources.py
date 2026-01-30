#!/usr/bin/env python3
"""
Merge Athlete Data Sources

Combines data from multiple JSON files into a single athletes.json.
Handles deduplication and nickname merging.

Usage:
    python merge_sources.py source1.json source2.json ... --output athletes.json
"""

import json
import argparse
import unicodedata
import re
from pathlib import Path
from typing import List, Dict

# Load the nickname mappings from fetch_athletes.py
NICKNAME_MAPPINGS = {
    # NBA
    "lebron james": ["lebron", "king james", "lbj", "the king", "bron"],
    "michael jordan": ["jordan", "mj", "air jordan", "his airness"],
    "shaquille o'neal": ["shaq", "diesel", "the big aristotle", "shaquille oneal"],
    "kobe bryant": ["kobe", "black mamba", "mamba", "kb24"],
    "stephen curry": ["steph curry", "steph", "chef curry"],
    "kevin durant": ["kd", "durant", "slim reaper"],
    "giannis antetokounmpo": ["giannis", "greek freak"],
    "luka doncic": ["luka", "luka magic"],
    "nikola jokic": ["jokic", "joker", "big honey"],

    # NFL
    "tom brady": ["brady", "tb12", "the goat"],
    "patrick mahomes": ["mahomes", "showtime"],
    "aaron rodgers": ["rodgers", "a-rod"],
    "peyton manning": ["peyton", "the sheriff"],

    # MLB
    "babe ruth": ["the babe", "bambino", "sultan of swat", "ruth"],
    "mike trout": ["trout", "millville meteor"],
    "shohei ohtani": ["ohtani", "shotime"],

    # NHL
    "wayne gretzky": ["gretzky", "the great one"],
    "sidney crosby": ["sid", "sid the kid", "crosby"],
    "alex ovechkin": ["ovi", "ovechkin"],

    # Soccer
    "lionel messi": ["messi", "leo", "la pulga"],
    "cristiano ronaldo": ["ronaldo", "cr7"],
    "kylian mbappe": ["mbappe", "mbappé"],

    # Tennis
    "roger federer": ["federer", "fed"],
    "serena williams": ["serena"],
    "novak djokovic": ["djokovic", "nole"],

    # Golf
    "tiger woods": ["tiger", "tw"],

    # Boxing/MMA
    "muhammad ali": ["ali", "cassius clay", "the greatest"],
    "mike tyson": ["tyson", "iron mike"],
    "conor mcgregor": ["mcgregor", "notorious"],

    # Olympics
    "usain bolt": ["bolt", "lightning bolt"],
    "michael phelps": ["phelps"],
    "simone biles": ["biles", "simone"],
}

def normalize_for_search(name: str) -> str:
    """Normalize a name for search matching."""
    normalized = unicodedata.normalize('NFD', name)
    normalized = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    normalized = normalized.lower().strip()
    normalized = re.sub(r"[''`]", "", normalized)
    normalized = re.sub(r"[^a-z0-9\s-]", "", normalized)
    return normalized

def load_athletes(filepath: str) -> List[Dict]:
    """Load athletes from a JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('athletes', data) if isinstance(data, dict) else data

def merge_athlete(existing: Dict, new: Dict) -> Dict:
    """Merge two athlete entries, combining search terms."""
    existing['searchTerms'] = list(set(existing['searchTerms'] + new['searchTerms']))
    return existing

def add_nicknames(athletes: List[Dict]) -> List[Dict]:
    """Add nickname mappings to athletes."""
    name_to_athlete = {}
    for athlete in athletes:
        normalized = normalize_for_search(athlete['name'])
        name_to_athlete[normalized] = athlete

    for full_name, nicknames in NICKNAME_MAPPINGS.items():
        normalized_full = normalize_for_search(full_name)
        if normalized_full in name_to_athlete:
            athlete = name_to_athlete[normalized_full]
            existing = set(athlete['searchTerms'])
            for nickname in nicknames:
                existing.add(normalize_for_search(nickname))
            athlete['searchTerms'] = list(existing)

    return athletes

def main():
    parser = argparse.ArgumentParser(description="Merge athlete data sources")
    parser.add_argument("sources", nargs="+", help="Source JSON files")
    parser.add_argument("--output", "-o", default="athletes_merged.json",
                       help="Output file path")
    parser.add_argument("--add-nicknames", action="store_true",
                       help="Add nickname mappings")
    args = parser.parse_args()

    print("=" * 60)
    print("Athlete Data Merger")
    print("=" * 60)

    all_athletes = {}

    for source in args.sources:
        print(f"\nLoading: {source}")
        try:
            athletes = load_athletes(source)
            print(f"  Found {len(athletes)} athletes")

            for athlete in athletes:
                aid = athlete['id']
                if aid in all_athletes:
                    all_athletes[aid] = merge_athlete(all_athletes[aid], athlete)
                else:
                    all_athletes[aid] = athlete
        except Exception as e:
            print(f"  Error: {e}")

    athletes_list = list(all_athletes.values())

    if args.add_nicknames:
        print("\nAdding nickname mappings...")
        athletes_list = add_nicknames(athletes_list)

    # Sort by name
    athletes_list.sort(key=lambda x: x['name'])

    print(f"\nTotal unique athletes: {len(athletes_list)}")

    # Count by league
    counts = {}
    for a in athletes_list:
        league = a.get('league', 'Other')
        counts[league] = counts.get(league, 0) + 1

    print("\nBy league:")
    for league, count in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {league}: {count}")

    # Save
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump({"athletes": athletes_list}, f, indent=2, ensure_ascii=False)

    print(f"\nSaved to: {args.output}")
    print("=" * 60)

if __name__ == "__main__":
    main()

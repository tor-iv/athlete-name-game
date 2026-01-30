#!/usr/bin/env python3
"""
Kaggle Dataset Converter

Converts various Kaggle sports datasets to our athlete JSON format.
Supports: NBA, NFL, MLB, Soccer datasets.

Usage:
    python convert_kaggle.py --nba path/to/nba.csv --nfl path/to/nfl.csv --output athletes.json

    # Or convert individual datasets:
    python convert_kaggle.py --nba Players.csv --output nba_athletes.json
"""

import argparse
import csv
import json
import unicodedata
import re
from pathlib import Path
from typing import List, Dict, Set

def normalize_for_search(name: str) -> str:
    """Normalize a name for search matching."""
    normalized = unicodedata.normalize('NFD', name)
    normalized = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    normalized = normalized.lower().strip()
    normalized = re.sub(r"[''`]", "", normalized)
    normalized = re.sub(r"[^a-z0-9\s-]", "", normalized)
    return normalized

def make_id(name: str, birth_year: str = None) -> str:
    """Generate a unique ID for an athlete."""
    base = normalize_for_search(name).replace(" ", "-")
    if birth_year:
        return f"{base}-{birth_year}"
    return base

def generate_search_terms(name: str) -> List[str]:
    """Generate search terms from a full name."""
    terms = [normalize_for_search(name)]
    parts = name.split()

    # Add first name if >3 chars
    if len(parts) > 0 and len(parts[0]) > 3:
        terms.append(normalize_for_search(parts[0]))

    # Add last name if >3 chars and different from first
    if len(parts) > 1 and len(parts[-1]) > 3:
        terms.append(normalize_for_search(parts[-1]))

    # Handle suffixes (Jr., III, etc.)
    if len(parts) > 2:
        # Full name without suffix
        if parts[-1] in ['Jr.', 'Jr', 'Sr.', 'Sr', 'II', 'III', 'IV']:
            terms.append(normalize_for_search(' '.join(parts[:-1])))

    return list(set(terms))

def convert_nba_dataset(filepath: str) -> List[Dict]:
    """
    Convert NBA players dataset.
    Expected columns: Player, birth_year (or similar)
    Works with: drgilermo/nba-players-stats
    """
    athletes = []
    seen_names: Set[str] = set()

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        # Find the name column (varies by dataset)
        name_col = None
        year_col = None
        for col in reader.fieldnames:
            col_lower = col.lower()
            if col_lower in ['player', 'name', 'player_name', 'playername']:
                name_col = col
            if col_lower in ['birth_year', 'birthyear', 'year_start', 'draft_year']:
                year_col = col

        if not name_col:
            print(f"Warning: Could not find name column. Columns: {reader.fieldnames}")
            return athletes

        for row in reader:
            name = row.get(name_col, '').strip()
            if not name or name in seen_names:
                continue
            seen_names.add(name)

            # Clean up name (remove asterisks, etc.)
            name = re.sub(r'\*', '', name).strip()

            birth_year = row.get(year_col, '') if year_col else ''

            athletes.append({
                'id': make_id(name, birth_year),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'basketball',
                'league': 'NBA'
            })

    return athletes

def convert_nfl_dataset(filepath: str) -> List[Dict]:
    """
    Convert NFL players dataset.
    Works with: kendallgillies/nflstatistics
    """
    athletes = []
    seen_names: Set[str] = set()

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        name_col = None
        for col in reader.fieldnames:
            col_lower = col.lower()
            if col_lower in ['player', 'name', 'player_name', 'playername', 'full_name']:
                name_col = col

        if not name_col:
            print(f"Warning: Could not find name column. Columns: {reader.fieldnames}")
            return athletes

        for row in reader:
            name = row.get(name_col, '').strip()
            if not name or name in seen_names:
                continue
            seen_names.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'football',
                'league': 'NFL'
            })

    return athletes

def convert_mlb_dataset(filepath: str) -> List[Dict]:
    """
    Convert MLB players dataset.
    Works with: open-source-sports/baseball-databank (People.csv)
    """
    athletes = []
    seen_names: Set[str] = set()

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        # Baseball Databank uses nameFirst, nameLast
        if 'nameFirst' in reader.fieldnames and 'nameLast' in reader.fieldnames:
            for row in reader:
                first = row.get('nameFirst', '').strip()
                last = row.get('nameLast', '').strip()
                birth_year = row.get('birthYear', '')

                if not first or not last:
                    continue

                name = f"{first} {last}"
                if name in seen_names:
                    continue
                seen_names.add(name)

                athletes.append({
                    'id': make_id(name, birth_year),
                    'name': name,
                    'searchTerms': generate_search_terms(name),
                    'sport': 'baseball',
                    'league': 'MLB'
                })
        else:
            # Generic format
            name_col = None
            for col in reader.fieldnames:
                col_lower = col.lower()
                if col_lower in ['player', 'name', 'player_name']:
                    name_col = col

            if name_col:
                for row in reader:
                    name = row.get(name_col, '').strip()
                    if not name or name in seen_names:
                        continue
                    seen_names.add(name)

                    athletes.append({
                        'id': make_id(name),
                        'name': name,
                        'searchTerms': generate_search_terms(name),
                        'sport': 'baseball',
                        'league': 'MLB'
                    })

    return athletes

def convert_nhl_dataset(filepath: str) -> List[Dict]:
    """Convert NHL players dataset."""
    athletes = []
    seen_names: Set[str] = set()

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        name_col = None
        for col in reader.fieldnames:
            col_lower = col.lower()
            if col_lower in ['player', 'name', 'player_name', 'playername']:
                name_col = col

        if not name_col:
            print(f"Warning: Could not find name column. Columns: {reader.fieldnames}")
            return athletes

        for row in reader:
            name = row.get(name_col, '').strip()
            if not name or name in seen_names:
                continue
            seen_names.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'hockey',
                'league': 'NHL'
            })

    return athletes

def convert_soccer_dataset(filepath: str) -> List[Dict]:
    """
    Convert soccer players dataset.
    Works with: davidcariboo/player-scores
    """
    athletes = []
    seen_names: Set[str] = set()

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        name_col = None
        for col in reader.fieldnames:
            col_lower = col.lower()
            if col_lower in ['player', 'name', 'player_name', 'pretty_name', 'full_name']:
                name_col = col

        if not name_col:
            print(f"Warning: Could not find name column. Columns: {reader.fieldnames}")
            return athletes

        for row in reader:
            name = row.get(name_col, '').strip()
            if not name or name in seen_names:
                continue
            seen_names.add(name)

            athletes.append({
                'id': make_id(name),
                'name': name,
                'searchTerms': generate_search_terms(name),
                'sport': 'soccer',
                'league': 'Soccer'
            })

    return athletes

def merge_with_existing(new_athletes: List[Dict], existing_path: str) -> List[Dict]:
    """Merge new athletes with existing, preserving curated data."""
    existing = []
    if Path(existing_path).exists():
        with open(existing_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            existing = data.get('athletes', [])

    # Index existing by ID
    existing_by_id = {a['id']: a for a in existing}

    # Add new athletes, but prefer existing entries (they have curated nicknames)
    for athlete in new_athletes:
        if athlete['id'] not in existing_by_id:
            existing_by_id[athlete['id']] = athlete
        else:
            # Merge search terms
            existing_terms = set(existing_by_id[athlete['id']]['searchTerms'])
            new_terms = set(athlete['searchTerms'])
            existing_by_id[athlete['id']]['searchTerms'] = list(existing_terms | new_terms)

    return sorted(existing_by_id.values(), key=lambda x: x['name'])

def main():
    parser = argparse.ArgumentParser(description='Convert Kaggle datasets to athlete JSON')
    parser.add_argument('--nba', help='Path to NBA CSV file')
    parser.add_argument('--nfl', help='Path to NFL CSV file')
    parser.add_argument('--mlb', help='Path to MLB CSV file')
    parser.add_argument('--nhl', help='Path to NHL CSV file')
    parser.add_argument('--soccer', help='Path to Soccer CSV file')
    parser.add_argument('--output', '-o', required=True, help='Output JSON file')
    parser.add_argument('--merge', help='Path to existing athletes.json to merge with')
    args = parser.parse_args()

    print("=" * 60)
    print("Kaggle Dataset Converter")
    print("=" * 60)

    all_athletes = []

    if args.nba:
        print(f"\nProcessing NBA: {args.nba}")
        nba = convert_nba_dataset(args.nba)
        print(f"  Found {len(nba)} players")
        all_athletes.extend(nba)

    if args.nfl:
        print(f"\nProcessing NFL: {args.nfl}")
        nfl = convert_nfl_dataset(args.nfl)
        print(f"  Found {len(nfl)} players")
        all_athletes.extend(nfl)

    if args.mlb:
        print(f"\nProcessing MLB: {args.mlb}")
        mlb = convert_mlb_dataset(args.mlb)
        print(f"  Found {len(mlb)} players")
        all_athletes.extend(mlb)

    if args.nhl:
        print(f"\nProcessing NHL: {args.nhl}")
        nhl = convert_nhl_dataset(args.nhl)
        print(f"  Found {len(nhl)} players")
        all_athletes.extend(nhl)

    if args.soccer:
        print(f"\nProcessing Soccer: {args.soccer}")
        soccer = convert_soccer_dataset(args.soccer)
        print(f"  Found {len(soccer)} players")
        all_athletes.extend(soccer)

    print(f"\nTotal athletes loaded: {len(all_athletes)}")

    if args.merge:
        print(f"\nMerging with existing: {args.merge}")
        all_athletes = merge_with_existing(all_athletes, args.merge)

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

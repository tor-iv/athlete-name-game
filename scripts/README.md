# Athlete Data Pipeline

Scripts for building and maintaining the athlete database.

## Quick Start

```bash
# Option 1: Use TheSportsDB API (faster, ~5-10 min)
python fetch_athletes.py

# Option 2: Scrape Sports Reference (slower but more complete, ~20-30 min)
python scrape_sports_reference.py --sport all

# Option 3: Merge multiple sources
python merge_sources.py source1.json source2.json -o athletes.json --add-nicknames
```

## Scripts

### `fetch_athletes.py`

Fetches current players from TheSportsDB API. Good for:
- Current rosters for all major leagues
- Fast execution (~500 requests, ~5 min with rate limiting)
- No authentication required

### `scrape_sports_reference.py`

Scrapes historical player data from Sports-Reference sites:
- basketball-reference.com (NBA)
- pro-football-reference.com (NFL)
- baseball-reference.com (MLB)
- hockey-reference.com (NHL)

Good for:
- Complete historical data (all players ever)
- 10,000+ players per league

**Note:** Respects rate limits (2s between requests). Full scrape takes ~20-30 min.

### `merge_sources.py`

Combines multiple JSON files and adds nickname mappings.

```bash
python merge_sources.py thesportsdb.json sports_reference.json -o final.json --add-nicknames
```

## Data Schema

```json
{
  "athletes": [
    {
      "id": "lebron-james-1984",
      "name": "LeBron James",
      "searchTerms": ["lebron james", "lebron", "king james", "lbj"],
      "sport": "basketball",
      "league": "NBA"
    }
  ]
}
```

## Adding New Sources

1. Create a script that outputs the same JSON schema
2. Use `merge_sources.py` to combine with existing data
3. Add nickname mappings to `NICKNAME_MAPPINGS` dict

## Nickname Mappings

Famous nicknames are maintained in `fetch_athletes.py` in the `NICKNAME_MAPPINGS` dict. To add new nicknames:

```python
NICKNAME_MAPPINGS = {
    "full name lowercase": ["nickname1", "nickname2"],
}
```

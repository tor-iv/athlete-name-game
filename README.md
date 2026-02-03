# Athlete Name Game

How many athletes can you name?

A fast-paced web game that tests your sports knowledge. No prompts, no hints - just a text box and your brain.

## Game Modes

- **1 Minute** - Speed round, pure recall
- **5 Minutes** - Standard mode, dig deep
- **Unlimited** - No pressure, find your ceiling

## Features

- Real-time name validation against 3,200+ athletes
- Supports nicknames (Shaq, LeBron, A-Rod, etc.)
- Case insensitive matching
- Sport breakdown stats (NBA, NFL, MLB, NHL, Soccer, etc.)
- Share your results

## Development

```bash
bun install
bun run dev
```

## Build

```bash
bun run build
```

## Tech Stack

- Bun
- React 19 + Vite
- Client-side JSON athlete database
- O(1) lookup using Map-based matching

## Data Pipeline

Scripts in `/scripts` for expanding the athlete database:

```bash
# Fetch from Wikipedia (no auth required)
python scripts/fetch_wikipedia.py --sports nba nfl mlb --merge src/data/athletes.json -o src/data/athletes.json

# Convert Kaggle CSVs
python scripts/convert_kaggle.py --nba data.csv -o athletes.json
```

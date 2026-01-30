#!/usr/bin/env python3
"""
Athlete Data Pipeline
Fetches athlete data from multiple free sources and normalizes into a single JSON file.

Sources:
1. TheSportsDB API (free, no key required for basic access)
2. Wikipedia API (for supplementary data)
3. Manual curated lists for nicknames

Usage:
    python fetch_athletes.py
"""

import json
import time
import re
import urllib.request
import urllib.parse
from pathlib import Path
from typing import Optional
import unicodedata

# Rate limiting
REQUEST_DELAY = 0.5  # seconds between requests

def normalize_for_search(name: str) -> str:
    """Normalize a name for search matching."""
    # Remove accents
    normalized = unicodedata.normalize('NFD', name)
    normalized = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    # Lowercase and strip
    normalized = normalized.lower().strip()
    # Remove special characters except spaces and hyphens
    normalized = re.sub(r"[''`]", "", normalized)
    normalized = re.sub(r"[^a-z0-9\s-]", "", normalized)
    return normalized

def make_id(name: str, birth_year: Optional[str] = None) -> str:
    """Generate a unique ID for an athlete."""
    base = normalize_for_search(name).replace(" ", "-")
    if birth_year:
        return f"{base}-{birth_year}"
    return base

def fetch_json(url: str) -> Optional[dict]:
    """Fetch JSON from a URL with error handling."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'AthleteNameGame/1.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"  Error fetching {url}: {e}")
        return None

def fetch_thesportsdb_league(league_id: str, league_name: str, sport: str) -> list:
    """Fetch all players from a TheSportsDB league."""
    print(f"Fetching {league_name}...")
    athletes = []

    # TheSportsDB free API endpoint for all players in a league
    url = f"https://www.thesportsdb.com/api/v1/json/3/search_all_players.php?l={urllib.parse.quote(league_name)}"

    data = fetch_json(url)
    if not data or not data.get('player'):
        print(f"  No data for {league_name}")
        return athletes

    for player in data['player']:
        name = player.get('strPlayer', '')
        if not name:
            continue

        # Build search terms
        search_terms = [normalize_for_search(name)]

        # Add first name only if distinctive enough (>3 chars)
        first_name = name.split()[0] if name else ''
        if len(first_name) > 3:
            search_terms.append(normalize_for_search(first_name))

        # Add last name
        name_parts = name.split()
        if len(name_parts) > 1:
            last_name = name_parts[-1]
            if len(last_name) > 3:
                search_terms.append(normalize_for_search(last_name))

        # Get birth year from DOB if available
        birth_year = None
        dob = player.get('dateBorn', '')
        if dob and len(dob) >= 4:
            birth_year = dob[:4]

        athlete = {
            'id': make_id(name, birth_year),
            'name': name,
            'searchTerms': list(set(search_terms)),  # dedupe
            'sport': sport,
            'league': league_name.replace(' ', '').upper() if 'NBA' in league_name or 'NFL' in league_name or 'MLB' in league_name or 'NHL' in league_name else league_name,
        }
        athletes.append(athlete)

    print(f"  Found {len(athletes)} players")
    time.sleep(REQUEST_DELAY)
    return athletes

def fetch_thesportsdb_team_players(team_name: str, sport: str, league: str) -> list:
    """Fetch players from a specific team."""
    athletes = []
    url = f"https://www.thesportsdb.com/api/v1/json/3/searchplayers.php?t={urllib.parse.quote(team_name)}"

    data = fetch_json(url)
    if not data or not data.get('player'):
        return athletes

    for player in data['player']:
        name = player.get('strPlayer', '')
        if not name:
            continue

        search_terms = [normalize_for_search(name)]
        first_name = name.split()[0] if name else ''
        if len(first_name) > 3:
            search_terms.append(normalize_for_search(first_name))

        name_parts = name.split()
        if len(name_parts) > 1:
            last_name = name_parts[-1]
            if len(last_name) > 3:
                search_terms.append(normalize_for_search(last_name))

        birth_year = None
        dob = player.get('dateBorn', '')
        if dob and len(dob) >= 4:
            birth_year = dob[:4]

        athlete = {
            'id': make_id(name, birth_year),
            'name': name,
            'searchTerms': list(set(search_terms)),
            'sport': sport,
            'league': league,
        }
        athletes.append(athlete)

    time.sleep(REQUEST_DELAY)
    return athletes

# Famous nicknames mapping (manual curation for accuracy)
NICKNAME_MAPPINGS = {
    # NBA
    "lebron james": ["lebron", "king james", "lbj", "the king", "bron"],
    "michael jordan": ["jordan", "mj", "air jordan", "his airness"],
    "shaquille o'neal": ["shaq", "diesel", "the big aristotle", "shaquille oneal"],
    "kobe bryant": ["kobe", "black mamba", "mamba", "kb24"],
    "stephen curry": ["steph curry", "steph", "chef curry", "the baby faced assassin"],
    "kevin durant": ["kd", "durant", "slim reaper", "easy money sniper"],
    "dwyane wade": ["d-wade", "wade", "flash"],
    "allen iverson": ["ai", "the answer", "iverson"],
    "charles barkley": ["sir charles", "chuck", "the round mound of rebound"],
    "hakeem olajuwon": ["the dream", "hakeem"],
    "karl malone": ["the mailman", "malone"],
    "john stockton": ["stockton", "stock"],
    "scottie pippen": ["pippen", "pip"],
    "dennis rodman": ["the worm", "rodman"],
    "isiah thomas": ["zeke", "isiah"],
    "patrick ewing": ["ewing"],
    "david robinson": ["the admiral", "robinson"],
    "dominique wilkins": ["the human highlight film", "nique"],
    "chris paul": ["cp3", "the point god"],
    "russell westbrook": ["russ", "brodie", "westbrook"],
    "james harden": ["the beard", "harden"],
    "kawhi leonard": ["kawhi", "the claw", "the klaw", "board man"],
    "giannis antetokounmpo": ["giannis", "greek freak", "antetokounmpo"],
    "luka doncic": ["luka", "luka magic", "doncic"],
    "nikola jokic": ["jokic", "joker", "big honey"],
    "joel embiid": ["embiid", "the process", "do a 180"],
    "anthony davis": ["ad", "the brow", "street clothes"],
    "damian lillard": ["dame", "dame time", "lillard", "dame dolla"],
    "kyrie irving": ["kyrie", "uncle drew"],
    "paul george": ["pg", "pg13", "playoff p"],
    "jimmy butler": ["jimmy buckets", "jimmy", "butler"],
    "devin booker": ["book", "booker", "d-book"],
    "jayson tatum": ["tatum", "jt"],
    "ja morant": ["ja", "morant"],
    "trae young": ["trae", "ice trae", "young"],
    "zion williamson": ["zion"],
    "anthony edwards": ["ant", "ant-man", "edwards"],
    "victor wembanyama": ["wemby", "wembanyama", "victor"],

    # NFL
    "tom brady": ["brady", "tb12", "the goat"],
    "patrick mahomes": ["mahomes", "showtime"],
    "aaron rodgers": ["rodgers", "a-rod"],
    "peyton manning": ["peyton", "the sheriff"],
    "brett favre": ["favre", "the gunslinger"],
    "joe montana": ["montana", "joe cool"],
    "john elway": ["elway"],
    "dan marino": ["marino"],
    "drew brees": ["brees"],
    "jerry rice": ["rice"],
    "randy moss": ["moss", "straight cash homie"],
    "terrell owens": ["to", "owens"],
    "calvin johnson": ["megatron", "calvin"],
    "larry fitzgerald": ["fitz", "fitzgerald"],
    "rob gronkowski": ["gronk", "gronkowski"],
    "travis kelce": ["kelce"],
    "barry sanders": ["sanders"],
    "emmitt smith": ["emmitt"],
    "walter payton": ["sweetness", "payton"],
    "jim brown": ["brown"],
    "adrian peterson": ["ap", "ad", "all day", "peterson"],
    "derrick henry": ["king henry", "henry"],
    "marshawn lynch": ["beast mode", "lynch"],
    "ladainian tomlinson": ["lt", "tomlinson"],
    "lawrence taylor": ["lt", "taylor"],
    "ray lewis": ["ray", "lewis"],
    "deion sanders": ["prime time", "neon deion", "deion"],
    "reggie white": ["minister of defense", "reggie"],
    "jj watt": ["watt", "j.j. watt"],
    "aaron donald": ["donald", "ad99"],
    "josh allen": ["allen"],
    "joe burrow": ["burrow", "joey b", "joe brrr", "joe shiesty"],
    "lamar jackson": ["lamar", "jackson", "action jackson"],
    "justin jefferson": ["jj", "jefferson", "jets"],
    "tyreek hill": ["cheetah", "hill", "tyreek"],
    "davante adams": ["davante", "adams", "tae"],
    "ceedee lamb": ["ceedee", "lamb", "cd"],
    "jamarr chase": ["chase", "jamarr"],
    "micah parsons": ["parsons", "micah", "the lion"],
    "nick bosa": ["bosa"],
    "myles garrett": ["garrett", "myles"],
    "tj watt": ["watt", "t.j. watt"],

    # MLB
    "babe ruth": ["the babe", "bambino", "sultan of swat", "ruth"],
    "hank aaron": ["hammerin hank", "hammer", "aaron"],
    "willie mays": ["the say hey kid", "mays"],
    "mickey mantle": ["the mick", "mantle"],
    "ted williams": ["teddy ballgame", "the splendid splinter", "williams"],
    "jackie robinson": ["jackie", "robinson"],
    "lou gehrig": ["the iron horse", "gehrig"],
    "joe dimaggio": ["joltin joe", "the yankee clipper", "dimaggio"],
    "derek jeter": ["jeter", "the captain", "dj"],
    "alex rodriguez": ["a-rod", "arod", "rodriguez"],
    "mike trout": ["trout", "millville meteor", "kiiiiike"],
    "shohei ohtani": ["ohtani", "shotime", "sho"],
    "mookie betts": ["mookie", "betts"],
    "bryce harper": ["harper", "bryce"],
    "aaron judge": ["judge", "all rise"],
    "juan soto": ["soto", "childish bambino"],
    "ronald acuna jr": ["acuna", "ronald", "el abusador"],
    "manny machado": ["machado", "manny"],
    "tatis jr": ["tatis", "el nino", "fernando"],
    "freddie freeman": ["freddie", "freeman"],
    "corey seager": ["seager", "corey"],
    "nolan arenado": ["arenado", "nolan"],
    "jose altuve": ["altuve", "jose"],
    "marcus semien": ["semien"],
    "pete alonso": ["polar bear", "alonso", "pete", "big meat pete"],
    "vladimir guerrero jr": ["vladdy", "vlad jr", "guerrero"],
    "bo bichette": ["bo", "bichette"],
    "julio rodriguez": ["julio", "j-rod"],
    "corbin burnes": ["burnes", "corbin"],
    "gerrit cole": ["cole", "gerrit"],
    "jacob degrom": ["degrom", "jacob"],
    "max scherzer": ["mad max", "scherzer"],
    "justin verlander": ["verlander", "jv"],
    "clayton kershaw": ["kershaw", "clayton"],
    "mariano rivera": ["mo", "sandman", "rivera"],
    "greg maddux": ["maddux", "the professor", "mad dog"],
    "randy johnson": ["the big unit", "johnson"],
    "pedro martinez": ["pedro"],
    "ken griffey jr": ["griffey", "junior", "the kid"],
    "albert pujols": ["pujols", "the machine"],
    "ichiro suzuki": ["ichiro"],
    "david ortiz": ["big papi", "ortiz", "papi"],

    # NHL
    "wayne gretzky": ["gretzky", "the great one"],
    "mario lemieux": ["lemieux", "super mario", "le magnifique"],
    "sidney crosby": ["sid", "sid the kid", "crosby"],
    "alex ovechkin": ["ovi", "ovechkin", "the great 8", "ov"],
    "connor mcdavid": ["mcdavid", "connor"],
    "auston matthews": ["matthews", "auston", "papi"],
    "nathan mackinnon": ["mackinnon", "nate"],
    "leon draisaitl": ["draisaitl", "leon"],
    "nikita kucherov": ["kucherov", "kuch"],
    "david pastrnak": ["pasta", "pastrnak"],
    "cale makar": ["makar", "cale"],
    "gordie howe": ["mr hockey", "howe", "gordie"],
    "bobby orr": ["orr", "bobby"],
    "mark messier": ["messier", "the moose"],
    "jaromir jagr": ["jagr"],
    "patrick roy": ["roy", "saint patrick"],
    "martin brodeur": ["brodeur", "marty"],
    "dominik hasek": ["the dominator", "hasek"],
    "henrik lundqvist": ["the king", "lundqvist", "hank"],
    "carey price": ["price", "carey"],

    # Soccer
    "lionel messi": ["messi", "leo", "la pulga", "the goat", "leo messi"],
    "cristiano ronaldo": ["ronaldo", "cr7", "cristiano"],
    "neymar jr": ["neymar", "ney"],
    "kylian mbappe": ["mbappe", "kylian", "mbappé"],
    "erling haaland": ["haaland", "erling", "the terminator"],
    "pele": ["pelé", "the king", "o rei"],
    "diego maradona": ["maradona", "el pibe de oro", "diego"],
    "zinedine zidane": ["zidane", "zizou"],
    "ronaldinho": ["dinho", "ronaldinho gaucho"],
    "ronaldo nazario": ["r9", "ronaldo nazário", "el fenomeno", "fat ronaldo", "brazilian ronaldo", "o fenomeno"],
    "david beckham": ["beckham", "becks", "golden balls"],
    "thierry henry": ["henry", "thierry", "titi"],
    "andres iniesta": ["iniesta", "andrés iniesta", "el ilusionista"],
    "xavi hernandez": ["xavi", "xavi hernández"],
    "carles puyol": ["puyol"],
    "sergio ramos": ["ramos", "sergio"],
    "luka modric": ["modric", "luka"],
    "toni kroos": ["kroos", "toni"],
    "karim benzema": ["benzema", "karim", "benz"],
    "robert lewandowski": ["lewandowski", "lewy"],
    "kevin de bruyne": ["de bruyne", "kdb"],
    "mohamed salah": ["salah", "mo salah", "egyptian king"],
    "virgil van dijk": ["van dijk", "vvd", "virgil"],
    "sadio mane": ["mane", "sadio"],
    "harry kane": ["kane", "harry"],
    "marcus rashford": ["rashford", "marcus", "rashy"],
    "jadon sancho": ["sancho", "jadon"],
    "phil foden": ["foden", "phil", "the stockport iniesta"],
    "jude bellingham": ["bellingham", "jude"],
    "bukayo saka": ["saka", "bukayo", "starboy"],
    "vinicius jr": ["vini", "vinicius", "vini jr"],
    "pedri": ["pedri gonzalez"],
    "gavi": ["pablo gavi"],

    # Tennis
    "roger federer": ["federer", "fed", "the maestro"],
    "rafael nadal": ["nadal", "rafa", "the king of clay"],
    "novak djokovic": ["djokovic", "nole", "djoker"],
    "serena williams": ["serena"],
    "venus williams": ["venus"],
    "naomi osaka": ["osaka", "naomi"],
    "carlos alcaraz": ["alcaraz", "carlitos"],
    "jannik sinner": ["sinner", "jannik"],
    "coco gauff": ["coco", "gauff"],
    "iga swiatek": ["swiatek", "iga"],
    "andy murray": ["murray", "andy"],
    "pete sampras": ["sampras", "pistol pete"],
    "andre agassi": ["agassi", "andre"],
    "john mcenroe": ["mcenroe"],
    "bjorn borg": ["borg"],

    # Golf
    "tiger woods": ["tiger", "eldrick", "tw"],
    "jack nicklaus": ["nicklaus", "the golden bear"],
    "arnold palmer": ["arnie", "the king", "palmer"],
    "phil mickelson": ["phil", "lefty", "mickelson"],
    "rory mcilroy": ["rory", "mcilroy"],
    "brooks koepka": ["koepka", "brooks"],
    "scottie scheffler": ["scheffler", "scottie"],
    "jon rahm": ["rahm", "jon", "rahmbo"],
    "dustin johnson": ["dj", "johnson", "dustin"],
    "jordan spieth": ["spieth", "jordan"],
    "justin thomas": ["jt", "thomas", "justin"],
    "xander schauffele": ["xander", "schauffele"],
    "collin morikawa": ["morikawa", "collin"],
    "viktor hovland": ["hovland", "viktor"],

    # Boxing/MMA
    "muhammad ali": ["ali", "cassius clay", "the greatest"],
    "mike tyson": ["tyson", "iron mike", "kid dynamite"],
    "floyd mayweather": ["mayweather", "money", "floyd", "tbe", "pretty boy"],
    "manny pacquiao": ["pacquiao", "pacman", "manny"],
    "canelo alvarez": ["canelo", "alvarez"],
    "tyson fury": ["fury", "the gypsy king"],
    "anthony joshua": ["aj", "joshua"],
    "deontay wilder": ["wilder", "the bronze bomber"],
    "conor mcgregor": ["mcgregor", "notorious", "conor"],
    "khabib nurmagomedov": ["khabib", "the eagle"],
    "jon jones": ["bones", "jones"],
    "amanda nunes": ["nunes", "the lioness"],
    "israel adesanya": ["adesanya", "izzy", "stylebender"],
    "alex pereira": ["pereira", "poatan"],
    "islam makhachev": ["islam", "makhachev"],
    "sean o'malley": ["suga", "omalley", "o'malley"],
    "dustin poirier": ["poirier", "the diamond"],
    "max holloway": ["holloway", "blessed"],
    "charles oliveira": ["oliveira", "do bronx", "charles"],

    # Olympics/Track
    "usain bolt": ["bolt", "lightning bolt", "usain"],
    "michael phelps": ["phelps"],
    "simone biles": ["biles", "simone"],
    "katie ledecky": ["ledecky", "katie"],
    "carl lewis": ["lewis", "carl"],
    "jesse owens": ["owens", "jesse"],
    "florence griffith joyner": ["flo-jo", "florence"],
    "jackie joyner-kersee": ["jackie joyner kersee"],
    "shaun white": ["shaun", "the flying tomato"],
    "lindsey vonn": ["vonn", "lindsey"],
    "chloe kim": ["chloe", "kim"],
    "noah lyles": ["lyles", "noah"],
    "sha'carri richardson": ["shacarri", "sha'carri"],
}

def add_nicknames(athletes: list) -> list:
    """Add nickname mappings to athletes."""
    # Build a lookup by normalized name
    name_to_athlete = {}
    for athlete in athletes:
        normalized = normalize_for_search(athlete['name'])
        name_to_athlete[normalized] = athlete

    # Add nicknames from our mapping
    for full_name, nicknames in NICKNAME_MAPPINGS.items():
        normalized_full = normalize_for_search(full_name)
        if normalized_full in name_to_athlete:
            athlete = name_to_athlete[normalized_full]
            existing = set(athlete['searchTerms'])
            for nickname in nicknames:
                existing.add(normalize_for_search(nickname))
            athlete['searchTerms'] = list(existing)

    return athletes

def deduplicate_athletes(athletes: list) -> list:
    """Remove duplicate athletes, keeping the one with more search terms."""
    seen = {}
    for athlete in athletes:
        aid = athlete['id']
        if aid not in seen:
            seen[aid] = athlete
        else:
            # Keep the one with more search terms
            if len(athlete['searchTerms']) > len(seen[aid]['searchTerms']):
                seen[aid] = athlete
    return list(seen.values())

def main():
    print("=" * 60)
    print("Athlete Data Pipeline")
    print("=" * 60)

    all_athletes = []

    # NBA Teams to fetch (current + historic greats)
    nba_teams = [
        "Los Angeles Lakers", "Boston Celtics", "Chicago Bulls", "Miami Heat",
        "Golden State Warriors", "San Antonio Spurs", "Philadelphia 76ers",
        "Brooklyn Nets", "Dallas Mavericks", "Phoenix Suns", "Milwaukee Bucks",
        "Denver Nuggets", "Cleveland Cavaliers", "Houston Rockets", "Detroit Pistons",
        "New York Knicks", "Toronto Raptors", "Portland Trail Blazers",
        "Oklahoma City Thunder", "Utah Jazz", "Memphis Grizzlies", "New Orleans Pelicans",
        "Minnesota Timberwolves", "Sacramento Kings", "Los Angeles Clippers",
        "Atlanta Hawks", "Charlotte Hornets", "Indiana Pacers", "Orlando Magic", "Washington Wizards"
    ]

    print("\n--- Fetching NBA Players ---")
    for team in nba_teams:
        athletes = fetch_thesportsdb_team_players(team, "basketball", "NBA")
        all_athletes.extend(athletes)
        print(f"  {team}: {len(athletes)} players")

    # NFL Teams
    nfl_teams = [
        "Kansas City Chiefs", "Philadelphia Eagles", "San Francisco 49ers",
        "Dallas Cowboys", "Buffalo Bills", "Cincinnati Bengals", "Miami Dolphins",
        "New England Patriots", "Baltimore Ravens", "Green Bay Packers",
        "Detroit Lions", "Jacksonville Jaguars", "Los Angeles Chargers",
        "Minnesota Vikings", "New York Giants", "Seattle Seahawks",
        "Pittsburgh Steelers", "Cleveland Browns", "Denver Broncos",
        "Las Vegas Raiders", "Tampa Bay Buccaneers", "New Orleans Saints",
        "Atlanta Falcons", "Carolina Panthers", "Chicago Bears", "Arizona Cardinals",
        "Indianapolis Colts", "Houston Texans", "Tennessee Titans", "Los Angeles Rams",
        "New York Jets", "Washington Commanders"
    ]

    print("\n--- Fetching NFL Players ---")
    for team in nfl_teams:
        athletes = fetch_thesportsdb_team_players(team, "football", "NFL")
        all_athletes.extend(athletes)
        print(f"  {team}: {len(athletes)} players")

    # MLB Teams
    mlb_teams = [
        "New York Yankees", "Los Angeles Dodgers", "Boston Red Sox", "Chicago Cubs",
        "Atlanta Braves", "Houston Astros", "Philadelphia Phillies", "San Diego Padres",
        "New York Mets", "St. Louis Cardinals", "San Francisco Giants", "Toronto Blue Jays",
        "Seattle Mariners", "Texas Rangers", "Cleveland Guardians", "Tampa Bay Rays",
        "Minnesota Twins", "Baltimore Orioles", "Milwaukee Brewers", "Arizona Diamondbacks",
        "Chicago White Sox", "Detroit Tigers", "Los Angeles Angels", "Cincinnati Reds",
        "Colorado Rockies", "Pittsburgh Pirates", "Kansas City Royals", "Miami Marlins",
        "Washington Nationals", "Oakland Athletics"
    ]

    print("\n--- Fetching MLB Players ---")
    for team in mlb_teams:
        athletes = fetch_thesportsdb_team_players(team, "baseball", "MLB")
        all_athletes.extend(athletes)
        print(f"  {team}: {len(athletes)} players")

    # NHL Teams
    nhl_teams = [
        "Boston Bruins", "Toronto Maple Leafs", "Tampa Bay Lightning", "Colorado Avalanche",
        "Edmonton Oilers", "Carolina Hurricanes", "New Jersey Devils", "New York Rangers",
        "Dallas Stars", "Seattle Kraken", "Los Angeles Kings", "Minnesota Wild",
        "Vegas Golden Knights", "Winnipeg Jets", "Calgary Flames", "Florida Panthers",
        "Nashville Predators", "Pittsburgh Penguins", "Washington Capitals", "New York Islanders",
        "Detroit Red Wings", "Ottawa Senators", "Buffalo Sabres", "St. Louis Blues",
        "Montreal Canadiens", "Philadelphia Flyers", "Vancouver Canucks", "Chicago Blackhawks",
        "Columbus Blue Jackets", "Arizona Coyotes", "Anaheim Ducks", "San Jose Sharks"
    ]

    print("\n--- Fetching NHL Players ---")
    for team in nhl_teams:
        athletes = fetch_thesportsdb_team_players(team, "hockey", "NHL")
        all_athletes.extend(athletes)
        print(f"  {team}: {len(athletes)} players")

    # Soccer - Top clubs
    soccer_teams = [
        # Premier League
        "Manchester City", "Arsenal", "Liverpool", "Manchester United", "Chelsea",
        "Tottenham Hotspur", "Newcastle United", "Brighton",
        # La Liga
        "Real Madrid", "Barcelona", "Atletico Madrid",
        # Serie A
        "AC Milan", "Inter Milan", "Juventus", "Napoli",
        # Bundesliga
        "Bayern Munich", "Borussia Dortmund",
        # Ligue 1
        "Paris Saint-Germain",
        # MLS
        "LA Galaxy", "Inter Miami", "LAFC", "Atlanta United"
    ]

    print("\n--- Fetching Soccer Players ---")
    for team in soccer_teams:
        athletes = fetch_thesportsdb_team_players(team, "soccer", "Soccer")
        all_athletes.extend(athletes)
        print(f"  {team}: {len(athletes)} players")

    print("\n--- Processing Data ---")

    # Add nicknames
    print("Adding nickname mappings...")
    all_athletes = add_nicknames(all_athletes)

    # Deduplicate
    print("Removing duplicates...")
    all_athletes = deduplicate_athletes(all_athletes)

    # Sort by name
    all_athletes.sort(key=lambda x: x['name'])

    print(f"\nTotal unique athletes: {len(all_athletes)}")

    # Count by league
    league_counts = {}
    for athlete in all_athletes:
        league = athlete.get('league', 'Other')
        league_counts[league] = league_counts.get(league, 0) + 1

    print("\nBreakdown by league:")
    for league, count in sorted(league_counts.items(), key=lambda x: -x[1]):
        print(f"  {league}: {count}")

    # Save to JSON
    output_path = Path(__file__).parent.parent / "src" / "data" / "athletes.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({"athletes": all_athletes}, f, indent=2, ensure_ascii=False)

    print(f"\nSaved to: {output_path}")
    print("=" * 60)

if __name__ == "__main__":
    main()

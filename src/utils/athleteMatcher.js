/**
 * Athlete matching utility using a Set-based lookup for O(1) performance
 */

// Normalize a string for matching: lowercase, remove accents, remove special chars
export function normalizeString(str) {
  return str
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '') // Remove accents
    .replace(/['']/g, "'") // Normalize apostrophes
    .replace(/[^a-z0-9\s'-]/g, '') // Keep only letters, numbers, spaces, hyphens, apostrophes
    .trim();
}

/**
 * Build a lookup map from athlete data for O(1) matching
 * Maps normalized search terms to athlete objects
 */
export function buildAthleteLookup(athletes) {
  const lookup = new Map();

  for (const athlete of athletes) {
    // Add all search terms for this athlete
    for (const term of athlete.searchTerms) {
      const normalized = normalizeString(term);
      // If multiple athletes share a search term, first one wins (as per PRD)
      if (!lookup.has(normalized)) {
        lookup.set(normalized, athlete);
      }
    }
  }

  return lookup;
}

/**
 * Match user input against athlete database
 * Returns { matched: boolean, athlete: object | null, reason: string }
 */
export function matchAthlete(input, lookup, namedAthletes) {
  const normalized = normalizeString(input);

  // Empty or too short input
  if (normalized.length < 2) {
    return { matched: false, athlete: null, reason: 'too_short' };
  }

  // Check if athlete exists
  const athlete = lookup.get(normalized);

  if (!athlete) {
    return { matched: false, athlete: null, reason: 'not_found' };
  }

  // Check for duplicate
  if (namedAthletes.has(athlete.id)) {
    return { matched: false, athlete, reason: 'duplicate' };
  }

  return { matched: true, athlete, reason: 'valid' };
}

/**
 * Get sport/league breakdown from named athletes
 */
export function getBreakdown(namedAthletes, allAthletes) {
  const breakdown = {};

  for (const id of namedAthletes) {
    const athlete = allAthletes.find(a => a.id === id);
    if (athlete) {
      const league = athlete.league || 'Other';
      breakdown[league] = (breakdown[league] || 0) + 1;
    }
  }

  return breakdown;
}

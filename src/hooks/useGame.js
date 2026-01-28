import { useState, useCallback, useEffect, useRef } from 'react';
import { buildAthleteLookup, matchAthlete, getBreakdown } from '../utils/athleteMatcher';
import athleteData from '../data/athletes.json';

const GAME_MODES = {
  '1min': 60,
  '5min': 300,
  'unlimited': null,
};

export function useGame() {
  const [gameState, setGameState] = useState('idle'); // idle, playing, ended
  const [mode, setMode] = useState(null);
  const [timeLeft, setTimeLeft] = useState(null);
  const [score, setScore] = useState(0);
  const [namedAthletes, setNamedAthletes] = useState(new Set());
  const [recentNames, setRecentNames] = useState([]);
  const [feedback, setFeedback] = useState(null); // { type: 'valid' | 'invalid' | 'duplicate', message }
  const [startTime, setStartTime] = useState(null);

  const lookupRef = useRef(null);
  const timerRef = useRef(null);

  // Build lookup on mount
  useEffect(() => {
    lookupRef.current = buildAthleteLookup(athleteData.athletes);
  }, []);

  // Timer logic
  useEffect(() => {
    if (gameState !== 'playing' || timeLeft === null) {
      return;
    }

    if (timeLeft <= 0) {
      endGame();
      return;
    }

    timerRef.current = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          clearInterval(timerRef.current);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timerRef.current);
  }, [gameState, timeLeft === null]);

  // Check for timer end
  useEffect(() => {
    if (gameState === 'playing' && timeLeft === 0) {
      endGame();
    }
  }, [timeLeft, gameState]);

  const startGame = useCallback((selectedMode) => {
    setMode(selectedMode);
    setGameState('playing');
    setTimeLeft(GAME_MODES[selectedMode]);
    setScore(0);
    setNamedAthletes(new Set());
    setRecentNames([]);
    setFeedback(null);
    setStartTime(Date.now());
  }, []);

  const endGame = useCallback(() => {
    clearInterval(timerRef.current);
    setGameState('ended');
  }, []);

  const submitName = useCallback((input) => {
    if (gameState !== 'playing' || !lookupRef.current) {
      return;
    }

    const result = matchAthlete(input, lookupRef.current, namedAthletes);

    if (result.matched) {
      setScore(prev => prev + 1);
      setNamedAthletes(prev => new Set([...prev, result.athlete.id]));
      setRecentNames(prev => [result.athlete.name, ...prev].slice(0, 5));
      setFeedback({ type: 'valid', message: result.athlete.name });
    } else if (result.reason === 'duplicate') {
      setFeedback({ type: 'duplicate', message: 'Already counted!' });
    } else if (result.reason === 'not_found') {
      setFeedback({ type: 'invalid', message: 'Not recognized' });
    } else {
      setFeedback({ type: 'invalid', message: 'Too short' });
    }

    // Clear feedback after a short delay
    setTimeout(() => setFeedback(null), 800);
  }, [gameState, namedAthletes]);

  const resetGame = useCallback(() => {
    clearInterval(timerRef.current);
    setGameState('idle');
    setMode(null);
    setTimeLeft(null);
    setScore(0);
    setNamedAthletes(new Set());
    setRecentNames([]);
    setFeedback(null);
    setStartTime(null);
  }, []);

  // Calculate stats for results
  const getStats = useCallback(() => {
    const elapsedMs = startTime ? (gameState === 'ended' ? Date.now() - startTime : Date.now() - startTime) : 0;
    const elapsedMinutes = elapsedMs / 60000;
    const athletesPerMinute = elapsedMinutes > 0 ? (score / elapsedMinutes).toFixed(1) : 0;
    const breakdown = getBreakdown(namedAthletes, athleteData.athletes);

    return {
      total: score,
      athletesPerMinute,
      breakdown,
      mode,
    };
  }, [score, namedAthletes, startTime, mode, gameState]);

  return {
    gameState,
    mode,
    timeLeft,
    score,
    recentNames,
    feedback,
    startGame,
    endGame,
    submitName,
    resetGame,
    getStats,
  };
}

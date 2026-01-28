import { ModeSelect } from './components/ModeSelect';
import { Game } from './components/Game';
import { Results } from './components/Results';
import { useGame } from './hooks/useGame';
import './App.css';

function App() {
  const {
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
  } = useGame();

  return (
    <div className="app">
      {gameState === 'idle' && (
        <ModeSelect onSelect={startGame} />
      )}

      {gameState === 'playing' && (
        <Game
          timeLeft={timeLeft}
          score={score}
          recentNames={recentNames}
          feedback={feedback}
          onSubmit={submitName}
          onEnd={endGame}
          isUnlimited={mode === 'unlimited'}
        />
      )}

      {gameState === 'ended' && (
        <Results
          stats={getStats()}
          onPlayAgain={resetGame}
        />
      )}
    </div>
  );
}

export default App;

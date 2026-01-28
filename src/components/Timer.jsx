import './Timer.css';

export function Timer({ timeLeft, isUnlimited }) {
  if (isUnlimited) {
    return (
      <div className="timer unlimited">
        <span className="timer-icon">∞</span>
        <span className="timer-label">Unlimited</span>
      </div>
    );
  }

  const minutes = Math.floor(timeLeft / 60);
  const seconds = timeLeft % 60;
  const isLow = timeLeft <= 10;

  return (
    <div className={`timer ${isLow ? 'low' : ''}`}>
      <span className="timer-value">
        {minutes}:{seconds.toString().padStart(2, '0')}
      </span>
    </div>
  );
}

import './ModeSelect.css';

const modes = [
  { id: '1min', label: '1 Minute', description: 'Speed round, pure recall' },
  { id: '5min', label: '5 Minutes', description: 'Standard mode, dig deep' },
  { id: 'unlimited', label: 'Unlimited', description: 'No pressure, find your ceiling' },
];

export function ModeSelect({ onSelect }) {
  return (
    <div className="mode-select">
      <h1 className="title">Athlete Name Game</h1>
      <p className="subtitle">How many athletes can you name?</p>

      <div className="modes">
        {modes.map((mode) => (
          <button
            key={mode.id}
            className="mode-button"
            onClick={() => onSelect(mode.id)}
          >
            <span className="mode-label">{mode.label}</span>
            <span className="mode-description">{mode.description}</span>
          </button>
        ))}
      </div>

      <p className="instructions">
        Type athlete names as fast as you can. Press Enter to submit.
      </p>
    </div>
  );
}

import './RecentNames.css';

export function RecentNames({ names }) {
  if (names.length === 0) {
    return null;
  }

  return (
    <div className="recent-names">
      <span className="recent-label">Recent:</span>
      <ul className="recent-list">
        {names.map((name, index) => (
          <li key={`${name}-${index}`} className="recent-item">
            {name}
          </li>
        ))}
      </ul>
    </div>
  );
}

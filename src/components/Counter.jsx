import './Counter.css';

export function Counter({ score }) {
  return (
    <div className="counter">
      <span className="counter-value">{score}</span>
      <span className="counter-label">athletes</span>
    </div>
  );
}

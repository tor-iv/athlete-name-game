import './Results.css';

const LEAGUE_COLORS = {
  NBA: '#c9082a',
  NFL: '#013369',
  MLB: '#002d72',
  NHL: '#000000',
  Soccer: '#38003c',
  Tennis: '#4e9a51',
  Golf: '#006747',
  Olympics: '#0085c7',
  Boxing: '#8b0000',
  MMA: '#d20a0a',
  Other: '#666666',
};

export function Results({ stats, onPlayAgain }) {
  const { total, athletesPerMinute, breakdown, mode } = stats;

  const sortedBreakdown = Object.entries(breakdown)
    .sort((a, b) => b[1] - a[1]);

  const maxCount = Math.max(...Object.values(breakdown), 1);

  const handleShare = async () => {
    const modeLabel = mode === '1min' ? '1 minute' : mode === '5min' ? '5 minutes' : 'unlimited time';
    const shareText = `I named ${total} athletes in ${modeLabel}! Can you beat me?\n\n🏀 ${breakdown.NBA || 0} NBA\n🏈 ${breakdown.NFL || 0} NFL\n⚾ ${breakdown.MLB || 0} MLB\n🏒 ${breakdown.NHL || 0} NHL\n⚽ ${breakdown.Soccer || 0} Soccer\n\nPlay: ${window.location.href}`;

    if (navigator.share) {
      try {
        await navigator.share({ text: shareText });
      } catch (err) {
        // User cancelled or share failed
      }
    } else {
      await navigator.clipboard.writeText(shareText);
      alert('Results copied to clipboard!');
    }
  };

  return (
    <div className="results">
      <h1 className="results-title">Time's Up!</h1>

      <div className="results-score">
        <span className="score-number">{total}</span>
        <span className="score-label">athletes named</span>
      </div>

      <div className="results-rate">
        {athletesPerMinute} per minute
      </div>

      <div className="results-breakdown">
        <h2 className="breakdown-title">Breakdown by League</h2>
        <div className="breakdown-bars">
          {sortedBreakdown.map(([league, count]) => (
            <div key={league} className="breakdown-row">
              <span className="breakdown-league">{league}</span>
              <div className="breakdown-bar-container">
                <div
                  className="breakdown-bar"
                  style={{
                    width: `${(count / maxCount) * 100}%`,
                    backgroundColor: LEAGUE_COLORS[league] || LEAGUE_COLORS.Other,
                  }}
                />
              </div>
              <span className="breakdown-count">{count}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="results-actions">
        <button className="share-button" onClick={handleShare}>
          Share Results
        </button>
        <button className="play-again-button" onClick={onPlayAgain}>
          Play Again
        </button>
      </div>
    </div>
  );
}

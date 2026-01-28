import './ValidationFeedback.css';

export function ValidationFeedback({ feedback }) {
  if (!feedback) {
    return <div className="feedback-placeholder" />;
  }

  return (
    <div className={`validation-feedback ${feedback.type}`}>
      {feedback.message}
    </div>
  );
}

import { useState, useRef, useEffect } from 'react';
import { Timer } from './Timer';
import { Counter } from './Counter';
import { InputField } from './InputField';
import { RecentNames } from './RecentNames';
import { ValidationFeedback } from './ValidationFeedback';
import './Game.css';

export function Game({
  timeLeft,
  score,
  recentNames,
  feedback,
  onSubmit,
  onEnd,
  isUnlimited
}) {
  const [inputValue, setInputValue] = useState('');
  const inputRef = useRef(null);

  // Auto-focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputValue.trim()) {
      onSubmit(inputValue.trim());
      setInputValue('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      if (inputValue.trim()) {
        onSubmit(inputValue.trim());
        setInputValue('');
      }
    }
  };

  return (
    <div className="game">
      <div className="game-header">
        <Timer timeLeft={timeLeft} isUnlimited={isUnlimited} />
        <Counter score={score} />
      </div>

      <form onSubmit={handleSubmit} className="game-form">
        <InputField
          ref={inputRef}
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          feedback={feedback}
        />
      </form>

      <ValidationFeedback feedback={feedback} />

      <RecentNames names={recentNames} />

      {isUnlimited && (
        <button className="done-button" onClick={onEnd}>
          Done
        </button>
      )}
    </div>
  );
}

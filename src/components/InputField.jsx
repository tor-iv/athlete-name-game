import { forwardRef } from 'react';
import './InputField.css';

export const InputField = forwardRef(({ value, onChange, onKeyDown, feedback }, ref) => {
  const feedbackClass = feedback?.type || '';

  return (
    <input
      ref={ref}
      type="text"
      className={`input-field ${feedbackClass}`}
      value={value}
      onChange={onChange}
      onKeyDown={onKeyDown}
      placeholder="Type an athlete's name..."
      autoComplete="off"
      autoCapitalize="off"
      autoCorrect="off"
      spellCheck="false"
    />
  );
});

InputField.displayName = 'InputField';

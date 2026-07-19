import React from 'react';
import { Send } from 'lucide-react';

export default function ChatPromptInput({ input, onChange, onSubmit, disabled }) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSubmit();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="chat-prompt-input">
      <div className="prompt-input-wrapper">
        <input 
          type="text" 
          className="prompt-input-field" 
          placeholder="Cari rumah impian Anda..."
          value={input}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          autoFocus
        />
        <button 
          type="submit" 
          className="prompt-send-btn" 
          disabled={disabled || !input.trim()}
        >
          <Send size={20} />
        </button>
      </div>
    </form>
  );
}

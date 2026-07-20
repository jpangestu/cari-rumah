import React from "react";
import { Send } from "lucide-react";

export default function ChatInput({ input, onChange, onSubmit, disabled }) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSubmit();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="chat-input-area">
      <div className="chat-input-wrapper">
        <input
          type="text"
          className="chat-input-field"
          placeholder="Cari berdasarkan kriteria, lokasi, atau budget..."
          value={input}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
        />
        <button
          type="submit"
          className="chat-send-btn"
          disabled={disabled || !input.trim()}
        >
          <Send size={18} />
        </button>
      </div>
    </form>
  );
}

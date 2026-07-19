import React from 'react';
import { MessageCircle, X } from 'lucide-react';

export default function ChatWidget({ isExpanded, onToggle, hasNotification }) {
  return (
    <button 
      className={`chat-widget ${isExpanded ? 'expanded' : ''}`}
      onClick={onToggle}
      aria-label={isExpanded ? 'Close chat' : 'Open chat'}
    >
      {isExpanded ? (
        <X size={24} />
      ) : (
        <>
          <MessageCircle size={24} />
          {hasNotification && <span className="chat-widget-badge"></span>}
        </>
      )}
    </button>
  );
}

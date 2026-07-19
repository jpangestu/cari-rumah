import React from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

export default function ChatCollapseToggle({ isCollapsed, onToggle }) {
  return (
    <button 
      className="chat-collapse-toggle"
      onClick={onToggle}
      aria-label={isCollapsed ? 'Expand chat' : 'Collapse chat'}
    >
      {isCollapsed ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
      <span>{isCollapsed ? 'Show Chat' : 'Hide Chat'}</span>
    </button>
  );
}

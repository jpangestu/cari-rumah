import React from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';

export default function PropertyListToggle({ isCollapsed, onToggle }) {
  return (
    <button 
      className="property-list-toggle"
      onClick={onToggle}
      aria-label={isCollapsed ? 'Show property list' : 'Hide property list'}
    >
      {isCollapsed ? <ChevronLeft size={20} /> : <ChevronRight size={20} />}
    </button>
  );
}

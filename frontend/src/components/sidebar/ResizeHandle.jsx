import React from 'react';
import { GripHorizontal } from 'lucide-react';

export default function ResizeHandle({ onMouseDown, isDragging }) {
  return (
    <div 
      className={`resize-handle-horizontal ${isDragging ? 'dragging' : ''}`}
      onMouseDown={onMouseDown}
    >
      <GripHorizontal size={16} className="resize-handle-icon" />
    </div>
  );
}

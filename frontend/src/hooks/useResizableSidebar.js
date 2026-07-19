import { useState, useCallback, useEffect, useRef } from 'react';

const MIN_LIST_HEIGHT = 200;
const MIN_CHAT_HEIGHT = 150;

export function useResizableSidebar(containerHeight) {
  const [listHeight, setListHeight] = useState(() => {
    const saved = localStorage.getItem('sidebar-list-height');
    return saved ? parseInt(saved, 10) : 60; // 60% default
  });
  
  const [isDragging, setIsDragging] = useState(false);
  const startYRef = useRef(0);
  const startHeightRef = useRef(0);

  const handleMouseDown = useCallback((e) => {
    setIsDragging(true);
    startYRef.current = e.clientY;
    startHeightRef.current = listHeight;
    document.body.style.cursor = 'ns-resize';
    document.body.style.userSelect = 'none';
  }, [listHeight]);

  const handleMouseMove = useCallback((e) => {
    if (!isDragging) return;
    
    const deltaY = e.clientY - startYRef.current;
    const deltaPercent = (deltaY / containerHeight) * 100;
    const newHeight = startHeightRef.current + deltaPercent;
    
    const maxHeight = 100 - ((MIN_CHAT_HEIGHT / containerHeight) * 100);
    const minHeight = (MIN_LIST_HEIGHT / containerHeight) * 100;
    
    const clampedHeight = Math.max(minHeight, Math.min(maxHeight, newHeight));
    setListHeight(clampedHeight);
  }, [isDragging, containerHeight]);

  const handleMouseUp = useCallback(() => {
    if (isDragging) {
      setIsDragging(false);
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
      localStorage.setItem('sidebar-list-height', listHeight.toString());
    }
  }, [isDragging, listHeight]);

  useEffect(() => {
    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
      
      return () => {
        window.removeEventListener('mousemove', handleMouseMove);
        window.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isDragging, handleMouseMove, handleMouseUp]);

  return {
    listHeight,
    chatHeight: 100 - listHeight,
    isDragging,
    handleMouseDown
  };
}

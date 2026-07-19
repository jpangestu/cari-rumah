import { useState, useEffect, useCallback, useRef } from 'react';

const SNAP_POINTS = {
  HIDDEN: 0,
  HALF: 50,
  FULL: 85
};

export function useBottomSheet() {
  const [isOpen, setIsOpen] = useState(false);
  const [snapPoint, setSnapPoint] = useState(SNAP_POINTS.HIDDEN);
  const [isDragging, setIsDragging] = useState(false);
  const startYRef = useRef(0);
  const currentYRef = useRef(0);
  const sheetRef = useRef(null);

  const open = useCallback(() => {
    setIsOpen(true);
    setSnapPoint(SNAP_POINTS.HALF);
  }, []);

  const close = useCallback(() => {
    setSnapPoint(SNAP_POINTS.HIDDEN);
    setTimeout(() => setIsOpen(false), 300);
  }, []);

  const snapTo = useCallback((point) => {
    setSnapPoint(point);
    if (point === SNAP_POINTS.HIDDEN) {
      setTimeout(() => setIsOpen(false), 300);
    }
  }, []);

  const handleDragStart = useCallback((e) => {
    setIsDragging(true);
    const clientY = e.type.includes('touch') ? e.touches[0].clientY : e.clientY;
    startYRef.current = clientY;
    currentYRef.current = clientY;
  }, []);

  const handleDragMove = useCallback((e) => {
    if (!isDragging) return;
    
    const clientY = e.type.includes('touch') ? e.touches[0].clientY : e.clientY;
    currentYRef.current = clientY;
    
    const deltaY = clientY - startYRef.current;
    const viewportHeight = window.innerHeight;
    const currentHeightPercent = snapPoint;
    const newHeightPercent = Math.max(0, Math.min(85, currentHeightPercent - (deltaY / viewportHeight) * 100));
    
    if (sheetRef.current) {
      sheetRef.current.style.height = `${newHeightPercent}vh`;
    }
  }, [isDragging, snapPoint]);

  const handleDragEnd = useCallback(() => {
    if (!isDragging) return;
    
    setIsDragging(false);
    const deltaY = currentYRef.current - startYRef.current;
    const velocity = deltaY;
    
    let targetSnap = snapPoint;
    
    if (velocity > 100) {
      // Dragging down
      if (snapPoint === SNAP_POINTS.FULL) {
        targetSnap = SNAP_POINTS.HALF;
      } else if (snapPoint === SNAP_POINTS.HALF) {
        targetSnap = SNAP_POINTS.HIDDEN;
      }
    } else if (velocity < -100) {
      // Dragging up
      if (snapPoint === SNAP_POINTS.HALF) {
        targetSnap = SNAP_POINTS.FULL;
      } else if (snapPoint === SNAP_POINTS.HIDDEN) {
        targetSnap = SNAP_POINTS.HALF;
      }
    } else {
      // Snap to nearest
      const currentHeight = sheetRef.current ? parseFloat(sheetRef.current.style.height) : snapPoint;
      const distances = [
        { point: SNAP_POINTS.HIDDEN, distance: Math.abs(currentHeight - SNAP_POINTS.HIDDEN) },
        { point: SNAP_POINTS.HALF, distance: Math.abs(currentHeight - SNAP_POINTS.HALF) },
        { point: SNAP_POINTS.FULL, distance: Math.abs(currentHeight - SNAP_POINTS.FULL) }
      ];
      targetSnap = distances.sort((a, b) => a.distance - b.distance)[0].point;
    }
    
    snapTo(targetSnap);
  }, [isDragging, snapPoint, snapTo]);

  // ESC key handler
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape' && isOpen) {
        close();
      }
    };
    
    window.addEventListener('keydown', handleEscape);
    return () => window.removeEventListener('keydown', handleEscape);
  }, [isOpen, close]);

  // Prevent body scroll when open
  useEffect(() => {
    if (isOpen && snapPoint > SNAP_POINTS.HIDDEN) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen, snapPoint]);

  return {
    isOpen,
    snapPoint,
    open,
    close,
    snapTo,
    sheetRef,
    dragHandlers: {
      onMouseDown: handleDragStart,
      onMouseMove: handleDragMove,
      onMouseUp: handleDragEnd,
      onTouchStart: handleDragStart,
      onTouchMove: handleDragMove,
      onTouchEnd: handleDragEnd
    },
    SNAP_POINTS
  };
}

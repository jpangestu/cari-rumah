import React, { useState, useRef, useEffect } from 'react';
import PropertyListPanel from './PropertyListPanel';
import ChatPanelSidebar from './ChatPanelSidebar';
import ResizeHandle from './ResizeHandle';
import ChatCollapseToggle from './ChatCollapseToggle';
import { useResizableSidebar } from '../../hooks/useResizableSidebar';

export default function LeftSidebar({
  properties,
  recommendedIds,
  selectedProperty,
  onPropertyClick,
  messages,
  input,
  onInputChange,
  onSendMessage,
  loading
}) {
  const [isChatCollapsed, setIsChatCollapsed] = useState(() => {
    const saved = localStorage.getItem('chat-collapsed');
    return saved ? JSON.parse(saved) : false;
  });

  const containerRef = useRef(null);
  const [containerHeight, setContainerHeight] = useState(0);

  const { listHeight, chatHeight, isDragging, handleMouseDown } = useResizableSidebar(containerHeight);

  useEffect(() => {
    if (containerRef.current) {
      setContainerHeight(containerRef.current.offsetHeight);
    }

    const handleResize = () => {
      if (containerRef.current) {
        setContainerHeight(containerRef.current.offsetHeight);
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const handleToggleChat = () => {
    const newState = !isChatCollapsed;
    setIsChatCollapsed(newState);
    localStorage.setItem('chat-collapsed', JSON.stringify(newState));
  };

  return (
    <div className="left-sidebar" ref={containerRef}>
      <div 
        className="property-list-section"
        style={{ height: isChatCollapsed ? '100%' : `${listHeight}%` }}
      >
        <PropertyListPanel 
          properties={properties}
          recommendedIds={recommendedIds}
          selectedProperty={selectedProperty}
          onPropertyClick={onPropertyClick}
        />
      </div>

      {!isChatCollapsed && (
        <>
          <ResizeHandle onMouseDown={handleMouseDown} isDragging={isDragging} />
          
          <div 
            className="chat-section"
            style={{ height: `${chatHeight}%` }}
          >
            <ChatPanelSidebar 
              messages={messages}
              input={input}
              onInputChange={onInputChange}
              onSendMessage={onSendMessage}
              loading={loading}
              properties={properties}
              onPropertyClick={onPropertyClick}
              isCollapsed={isChatCollapsed}
            />
          </div>
        </>
      )}

      <ChatCollapseToggle 
        isCollapsed={isChatCollapsed}
        onToggle={handleToggleChat}
      />
    </div>
  );
}

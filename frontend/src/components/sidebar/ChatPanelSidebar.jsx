import React from 'react';
import ChatPanel from '../chat/ChatPanel';

export default function ChatPanelSidebar({ 
  messages, 
  input, 
  onInputChange, 
  onSendMessage, 
  loading,
  properties,
  onPropertyClick,
  isCollapsed
}) {
  if (isCollapsed) return null;

  return (
    <div className="chat-panel-sidebar">
      <ChatPanel 
        messages={messages}
        input={input}
        onInputChange={onInputChange}
        onSendMessage={onSendMessage}
        loading={loading}
        properties={properties}
        onPropertyClick={onPropertyClick}
      />
    </div>
  );
}

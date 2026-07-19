import React from 'react';
import ChatPanel from '../chat/ChatPanel';

export default function BottomSection({ 
  messages, 
  input, 
  onInputChange, 
  onSendMessage, 
  loading,
  properties,
  onPropertyClick,
  isVisible
}) {
  if (!isVisible) return null;

  return (
    <div className="bottom-section">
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

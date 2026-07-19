import React, { useRef, useEffect } from 'react';
import { Compass } from 'lucide-react';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import TypingIndicator from './TypingIndicator';

export default function ChatPanel({ 
  messages, 
  input, 
  onInputChange, 
  onSendMessage, 
  loading,
  properties,
  onPropertyClick
}) {
  const messageEndRef = useRef(null);

  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <Compass className="transit-color" size={24} />
        <div>
          <h1>99.co Intelligence Agent</h1>
          <div className="chat-subtitle">Neighborhood Analytics & Scorer</div>
        </div>
      </div>

      <div className="chat-message-list">
        {messages.map((msg, idx) => (
          <ChatMessage 
            key={idx} 
            message={msg} 
            properties={properties}
            onPropertyClick={onPropertyClick}
          />
        ))}

        {loading && <TypingIndicator />}
        <div ref={messageEndRef} />
      </div>

      <ChatInput 
        input={input}
        onChange={onInputChange}
        onSubmit={onSendMessage}
        disabled={loading}
      />
    </div>
  );
}

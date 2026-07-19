import React from 'react';
import { Compass } from 'lucide-react';

export default function ChatWelcome() {
  return (
    <div className="chat-welcome">
      <div className="welcome-icon">
        <Compass size={48} className="transit-color" />
      </div>
      <h1 className="welcome-title">99.co Intelligence Agent</h1>
      <p className="welcome-subtitle">
        Temukan properti impian Anda dengan analisis lingkungan sekitar yang mendalam
      </p>
    </div>
  );
}

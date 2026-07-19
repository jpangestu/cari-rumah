import React from 'react';
import { Home } from 'lucide-react';

export default function ChatMessage({ message, properties, onPropertyClick }) {
  const renderMessageContent = (text) => {
    if (!text) return null;
    
    const lines = text.split('\n');
    return lines.map((line, idx) => {
      let trimmed = line.trim();
      
      if (trimmed.startsWith('###')) {
        return <h3 key={idx}>{trimmed.replace('###', '').trim()}</h3>;
      }
      
      if (trimmed.startsWith('*') || trimmed.startsWith('-')) {
        const itemText = trimmed.substring(1).trim();
        return (
          <ul key={idx}>
            <li>{formatBoldText(itemText)}</li>
          </ul>
        );
      }

      return <p key={idx}>{formatBoldText(line)}</p>;
    });
  };

  const formatBoldText = (text) => {
    const parts = text.split(/\*\*([^*]+)\*\*/g);
    return parts.map((part, index) => {
      return index % 2 === 1 ? <strong key={index}>{part}</strong> : part;
    });
  };

  return (
    <div className={`message-bubble ${message.sender}`}>
      {renderMessageContent(message.text)}
      
      {message.sender === 'agent' && message.matchingIds && message.matchingIds.length > 0 && (
        <div style={{ marginTop: '12px', borderTop: '1px solid var(--border-color)', paddingTop: '10px' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '6px', fontWeight: '500' }}>
            🏡 Rekomendasi Terkait:
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
            {message.matchingIds.map(id => {
              const prop = properties.find(p => p.id === id);
              return prop ? (
                <div 
                  key={id} 
                  className="recommended-property-link"
                  onClick={() => onPropertyClick(prop)}
                >
                  <Home size={10} />
                  {prop.price_formatted} - {prop.location.split(',')[0]}
                </div>
              ) : null;
            })}
          </div>
        </div>
      )}
    </div>
  );
}

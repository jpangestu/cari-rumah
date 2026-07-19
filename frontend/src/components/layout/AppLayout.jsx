import React, { useState } from 'react';
import TopSection from './TopSection';
import BottomSection from './BottomSection';
import ChatWidget from '../chat/ChatWidget';
import PropertyDrawer from '../drawer/PropertyDrawer';
import { useProperties } from '../../hooks/useProperties';
import { useChat } from '../../hooks/useChat';

export default function AppLayout() {
  const { properties, refetch } = useProperties();
  const { messages, input, setInput, loading, sendMessage } = useChat();
  
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [recommendedIds, setRecommendedIds] = useState([]);
  const [isListCollapsed, setIsListCollapsed] = useState(false);
  const [chatVisible, setChatVisible] = useState(true);
  const [chatExpanded, setChatExpanded] = useState(false);

  const handlePropertyClick = (property) => {
    setSelectedProperty(property);
  };

  const handleSendMessage = async () => {
    const userQuery = input.trim();
    if (!userQuery) return;
    
    setInput('');
    await sendMessage(userQuery, async (data) => {
      // Refresh properties after chat response
      await refetch();
      
      if (data.matching_ids && data.matching_ids.length > 0) {
        setRecommendedIds(data.matching_ids);
        
        // Auto-select first recommendation
        setTimeout(() => {
          const firstMatch = properties.find(p => data.matching_ids.includes(p.id));
          if (firstMatch) {
            setSelectedProperty(firstMatch);
          }
        }, 100);
      }
    });
  };

  const handleToggleChatWidget = () => {
    if (chatExpanded) {
      // Collapse from expanded modal to bottom section
      setChatExpanded(false);
      setChatVisible(true);
    } else if (chatVisible) {
      // Hide bottom section, show only widget
      setChatVisible(false);
    } else {
      // Expand to modal
      setChatExpanded(true);
    }
  };

  return (
    <div className="app-layout">
      <TopSection 
        properties={properties}
        selectedProperty={selectedProperty}
        recommendedIds={recommendedIds}
        onMarkerClick={handlePropertyClick}
        onPropertyClick={handlePropertyClick}
        isListCollapsed={isListCollapsed}
        onToggleList={() => setIsListCollapsed(!isListCollapsed)}
      />
      
      <BottomSection 
        messages={messages}
        input={input}
        onInputChange={setInput}
        onSendMessage={handleSendMessage}
        loading={loading}
        properties={properties}
        onPropertyClick={handlePropertyClick}
        isVisible={chatVisible && !chatExpanded}
      />

      <ChatWidget 
        isExpanded={chatExpanded}
        onToggle={handleToggleChatWidget}
        hasNotification={false}
      />

      {chatExpanded && (
        <div className="chat-modal">
          <div className="chat-modal-content">
            <BottomSection 
              messages={messages}
              input={input}
              onInputChange={setInput}
              onSendMessage={handleSendMessage}
              loading={loading}
              properties={properties}
              onPropertyClick={handlePropertyClick}
              isVisible={true}
            />
          </div>
        </div>
      )}

      <PropertyDrawer 
        property={selectedProperty}
        onClose={() => setSelectedProperty(null)}
      />
    </div>
  );
}

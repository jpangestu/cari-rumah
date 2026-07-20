import React, { useState } from 'react';
import EmptyState from '../empty-state/EmptyState';
import ResultsLayout from './ResultsLayout';
import { useAppState } from '../../hooks/useAppState';
import { useProperties } from '../../hooks/useProperties';
import { useChat } from '../../hooks/useChat';

export default function AppContainer() {
  const { isEmpty, transitionToResults, resetToEmpty } = useAppState();
  const { properties, refetch } = useProperties();
  const { messages, input, setInput, loading, sendMessage, clearMessages } = useChat();
  const [recommendedIds, setRecommendedIds] = useState([]);

  const handleReset = () => {
    resetToEmpty();
    clearMessages();
    setRecommendedIds([]);
  };

  const handleSendMessage = async () => {
    const userQuery = input.trim();
    if (!userQuery) return;
    
    // Transition to results layout immediately so the workspace shows right away
    if (isEmpty) {
      transitionToResults();
    }

    setInput('');
    setRecommendedIds([]); // Clear previous search results

    await sendMessage(userQuery, async (data) => {
      // Refresh properties after chat response
      await refetch();
      
      if (data.matching_ids) {
        setRecommendedIds(data.matching_ids);
      }
    });
  };

  // Only display properties that are relevant to the current search
  const displayedProperties = properties.filter(p => recommendedIds.includes(p.id));

  return (
    <div className="app-container-wrapper">
      {isEmpty ? (
        <EmptyState 
          input={input}
          onInputChange={setInput}
          onSubmit={handleSendMessage}
          loading={loading}
        />
      ) : (
        <ResultsLayout 
          properties={displayedProperties}
          recommendedIds={recommendedIds}
          messages={messages}
          input={input}
          onInputChange={setInput}
          onSendMessage={handleSendMessage}
          loading={loading}
          onReset={handleReset}
        />
      )}
    </div>
  );
}

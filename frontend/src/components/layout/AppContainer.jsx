import React, { useState } from 'react';
import EmptyState from '../empty-state/EmptyState';
import ResultsLayout from './ResultsLayout';
import { useAppState } from '../../hooks/useAppState';
import { useProperties } from '../../hooks/useProperties';
import { useChat } from '../../hooks/useChat';

export default function AppContainer() {
  const { isEmpty, transitionToResults } = useAppState();
  const { properties, refetch } = useProperties();
  const { messages, input, setInput, loading, sendMessage } = useChat();
  const [recommendedIds, setRecommendedIds] = useState([]);

  const handleSendMessage = async () => {
    const userQuery = input.trim();
    if (!userQuery) return;
    
    setInput('');
    await sendMessage(userQuery, async (data) => {
      // Refresh properties after chat response
      await refetch();
      
      // Transition to results layout after first search
      if (isEmpty) {
        transitionToResults();
      }
      
      if (data.matching_ids && data.matching_ids.length > 0) {
        setRecommendedIds(data.matching_ids);
      }
    });
  };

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
          properties={properties}
          recommendedIds={recommendedIds}
          messages={messages}
          input={input}
          onInputChange={setInput}
          onSendMessage={handleSendMessage}
          loading={loading}
        />
      )}
    </div>
  );
}

import React, { useState } from 'react';
import EmptyState from '../empty-state/EmptyState';
import ResultsLayout from './ResultsLayout';
import { useAppState } from '../../hooks/useAppState';
import { useProperties } from '../../hooks/useProperties';
import { useChat } from '../../hooks/useChat';

export default function AppContainer() {
  const { isEmpty, transitionToResults, resetToEmpty } = useAppState();
  const { properties, refetch, error: propertiesError } = useProperties();
  const { messages, input, setInput, loading, sendMessage, clearMessages } = useChat();
  const [matchingIds, setMatchingIds] = useState([]);
  const [recommendedIds, setRecommendedIds] = useState([]);
  
  // Pagination State
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 20;

  const handleReset = () => {
    resetToEmpty();
    clearMessages();
    setMatchingIds([]);
    setRecommendedIds([]);
    setCurrentPage(1);
  };

  const handleSendMessage = async () => {
    const userQuery = input.trim();
    if (!userQuery) return;
    
    // Transition to results layout immediately so the workspace shows right away
    if (isEmpty) {
      transitionToResults();
    }

    setInput('');
    setCurrentPage(1); // Reset to first page on new search

    await sendMessage(userQuery, async (data) => {
      // Refresh properties after chat response
      await refetch();
      
      if (data.matching_ids) {
        setMatchingIds(data.matching_ids);
      }
      if (data.recommended_ids) {
        setRecommendedIds(data.recommended_ids);
      }
    });
  };

  // Only display properties that are relevant to the current search
  let relevantProperties = properties;
  if (matchingIds.length > 0) {
    relevantProperties = properties.filter(p => matchingIds.includes(p.id));
  } else if (!isEmpty) {
    // If we've transitioned but no matching ids yet, keep it empty or show all
    relevantProperties = [];
  }

  // Calculate pagination
  const totalPages = Math.max(1, Math.ceil(relevantProperties.length / pageSize));
  const startIndex = (currentPage - 1) * pageSize;
  const endIndex = startIndex + pageSize;
  const paginatedProperties = relevantProperties.slice(startIndex, endIndex);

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
          properties={paginatedProperties}
          recommendedIds={recommendedIds}
          messages={messages}
          input={input}
          onInputChange={setInput}
          onSendMessage={handleSendMessage}
          loading={loading}
          onReset={handleReset}
          currentPage={currentPage}
          totalPages={totalPages}
          onPageChange={setCurrentPage}
          error={propertiesError}
        />
      )}
    </div>
  );
}

import React from 'react';
import CenteredChat from './CenteredChat';

export default function EmptyState({ input, onInputChange, onSubmit, loading }) {
  return (
    <div className="empty-state-container">
      <CenteredChat 
        input={input}
        onInputChange={onInputChange}
        onSubmit={onSubmit}
        loading={loading}
      />
    </div>
  );
}

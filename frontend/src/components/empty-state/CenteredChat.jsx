import React from 'react';
import ChatWelcome from './ChatWelcome';
import ChatPromptInput from './ChatPromptInput';
import SuggestedPrompts from './SuggestedPrompts';

export default function CenteredChat({ input, onInputChange, onSubmit, loading }) {
  const handlePromptSelect = (promptText) => {
    onInputChange(promptText);
  };

  return (
    <div className="centered-chat-wrapper">
      <ChatWelcome />
      <ChatPromptInput 
        input={input}
        onChange={onInputChange}
        onSubmit={onSubmit}
        disabled={loading}
      />
      <SuggestedPrompts onSelectPrompt={handlePromptSelect} />
    </div>
  );
}

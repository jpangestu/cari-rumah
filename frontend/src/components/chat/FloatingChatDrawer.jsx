import React, { useState, useRef, useEffect } from "react";
import {
  Bot,
  ChevronUp,
  ChevronDown,
  Sparkles,
  MessageSquare,
} from "lucide-react";
import ChatMessage from "./ChatMessage";
import TypingIndicator from "./TypingIndicator";
import ChatInput from "./ChatInput";

export default function FloatingChatDrawer({
  messages = [],
  input = "",
  onInputChange,
  onSendMessage,
  loading = false,
  properties = [],
  onPropertyClick,
}) {
  const [isExpanded, setIsExpanded] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    if (isExpanded) {
      scrollToBottom();
    }
  }, [messages, loading, isExpanded]);

  const handleQuickPrompt = (promptText) => {
    onInputChange(promptText);
    if (!isExpanded) {
      setIsExpanded(true);
    }
  };

  return (
    <div
      className={`floating-chat-drawer ${isExpanded ? "expanded" : "collapsed"}`}
    >
      {/* Drawer Header / Bar */}
      <div
        className="floating-chat-header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div className="chat-header-info">
          <div className="agent-avatar">
            <Bot size={18} />
          </div>
          <div className="chat-header-text">
            <span className="chat-title">Asisten AI LangGraph</span>
            <span className="chat-subtitle">
              {loading
                ? "Agen sedang menganalisis..."
                : `${messages.length} pesan dalam percakapan`}
            </span>
          </div>
        </div>

        <div className="chat-header-actions">
          <button
            className="chat-toggle-btn"
            title={isExpanded ? "Tutup Chat" : "Buka Chat"}
          >
            {isExpanded ? <ChevronDown size={20} /> : <ChevronUp size={20} />}
          </button>
        </div>
      </div>

      {/* Expanded Chat Content Area */}
      {isExpanded && (
        <div className="floating-chat-body">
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
            <div ref={messagesEndRef} />
          </div>

          <ChatInput
            input={input}
            onChange={onInputChange}
            onSubmit={onSendMessage}
            disabled={loading}
          />
        </div>
      )}

      {/* Collapsed Compact Input Bar */}
      {!isExpanded && (
        <div className="floating-chat-input-bar">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (input.trim() && !loading) {
                setIsExpanded(true);
                onSendMessage();
              }
            }}
            className="compact-chat-form"
          >
            <input
              type="text"
              className="compact-chat-input"
              placeholder="Cari berdasarkan kriteria, lokasi, atau budgetmu..."
              value={input}
              onChange={(e) => onInputChange(e.target.value)}
              onFocus={() => setIsExpanded(true)}
            />
            <button
              type="submit"
              className="compact-chat-submit"
              disabled={loading || !input.trim()}
            >
              <MessageSquare size={16} />
            </button>
          </form>
        </div>
      )}
    </div>
  );
}

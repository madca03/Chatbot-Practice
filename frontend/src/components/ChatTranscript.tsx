/**
 * ChatTranscript component for displaying message history
 * Enhanced with centered layout and suggestion cards
 */
import { useEffect, useRef, useState, useCallback } from 'react';
import type { Message } from '../types/chat';
import { ChatMessage } from './ChatMessage';
import '../styles/chat.scss';

interface ChatTranscriptProps {
  messages: Message[];
}

interface SuggestionCard {
  title: string;
  description: string;
  prompt: string;
}

const suggestions: SuggestionCard[] = [
  {
    title: 'Explain a concept',
    description: 'Get clear explanations of complex topics',
    prompt: 'Explain quantum computing in simple terms'
  },
  {
    title: 'Write code',
    description: 'Generate code snippets and solutions',
    prompt: 'Write a Python function to sort a list'
  },
  {
    title: 'Brainstorm ideas',
    description: 'Explore creative solutions and alternatives',
    prompt: 'Brainstorm marketing ideas for a coffee shop'
  },
  {
    title: 'Analyze data',
    description: 'Get insights and interpretations',
    prompt: 'Analyze the pros and cons of remote work'
  }
];

const SCROLL_THRESHOLD = 100; // Distance from bottom to consider "near bottom"

export function ChatTranscript({ messages }: ChatTranscriptProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [showScrollButton, setShowScrollButton] = useState(false);
  const isUserNearBottom = useRef(true);
  const isAutoScrollEnabled = useRef(true);

  // Check if user is near bottom
  const checkIfNearBottom = useCallback((container: HTMLElement) => {
    const distanceFromBottom =
      container.scrollHeight - container.scrollTop - container.clientHeight;
    return distanceFromBottom < SCROLL_THRESHOLD;
  }, []);

  // Handle scroll events to detect manual scrolling
  const handleScroll = useCallback(() => {
    if (!containerRef.current) return;

    const container = containerRef.current;
    const nearBottom = checkIfNearBottom(container);

    // Update state
    isUserNearBottom.current = nearBottom;

    // Show/hide scroll to bottom button
    setShowScrollButton(!nearBottom);

    // If user scrolls up, disable auto-scroll
    if (!nearBottom) {
      isAutoScrollEnabled.current = false;
    } else {
      isAutoScrollEnabled.current = true;
    }
  }, [checkIfNearBottom]);

  // Scroll to bottom function
  const scrollToBottom = useCallback(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
      isAutoScrollEnabled.current = true;
      isUserNearBottom.current = true;
      setShowScrollButton(false);
    }
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (bottomRef.current && containerRef.current) {
      // Only auto-scroll if auto-scroll is enabled
      if (isAutoScrollEnabled.current && isUserNearBottom.current) {
        bottomRef.current.scrollIntoView({ behavior: 'smooth' });
      }
    }
  }, [messages]);

  // Attach scroll event listener
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    container.addEventListener('scroll', handleScroll, { passive: true });

    return () => {
      container.removeEventListener('scroll', handleScroll);
    };
  }, [handleScroll]);

  const handleSuggestionClick = (prompt: string) => {
    // Dispatch a custom event that the parent component can listen to
    const event = new CustomEvent('suggestionClick', { detail: { prompt } });
    window.dispatchEvent(event);
  };

  return (
    <div className="chat-transcript" ref={containerRef}>
      <div className="transcript-content">
        {messages.length === 0 ? (
          <div className="empty-state">
            <h2 className="empty-state-title">Welcome to Agno</h2>
            <p className="empty-state-description">
              Start a conversation with AI. Ask questions, get explanations, or explore ideas.
            </p>
            <div className="suggestion-cards">
              {suggestions.map((suggestion, index) => (
                <div
                  key={index}
                  className="suggestion-card"
                  onClick={() => handleSuggestionClick(suggestion.prompt)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      handleSuggestionClick(suggestion.prompt);
                    }
                  }}
                >
                  <div className="card-title">{suggestion.title}</div>
                  <div className="card-description">{suggestion.description}</div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          messages.map((message) => (
            <ChatMessage key={message.id} message={message} />
          ))
        )}
        <div ref={bottomRef} />
      </div>

      {/* Scroll to bottom button */}
      {showScrollButton && messages.length > 0 && (
        <button
          className="scroll-to-bottom"
          onClick={scrollToBottom}
          aria-label="Scroll to bottom"
          title="Scroll to bottom"
        >
          <svg
            width="20"
            height="20"
            viewBox="0 0 20 20"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M5 8L10 13L15 8"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
      )}
    </div>
  );
}

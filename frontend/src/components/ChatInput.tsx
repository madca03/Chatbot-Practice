/**
 * ChatInput component - ChatGPT-like design
 * Features: Integrated send button, auto-expanding textarea, clean minimal design
 */
import { useState, useRef, useEffect, type FormEvent, type KeyboardEvent, type ChangeEvent } from 'react';
import '../styles/chat.scss';

interface ChatInputProps {
  onSend: (message: string) => void;
  isStreaming: boolean;
}

export function ChatInput({ onSend, isStreaming }: ChatInputProps) {
  const [prompt, setPrompt] = useState('');
  const [error, setError] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea based on content
  useEffect(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      // Reset height to auto to get the correct scrollHeight
      textarea.style.height = 'auto';

      // Calculate new height (min 24px for 1 line, max 200px for ~10 lines)
      const newHeight = Math.min(Math.max(textarea.scrollHeight, 24), 200);
      textarea.style.height = `${newHeight}px`;
    }
  }, [prompt]);

  // Handle suggestion clicks from empty state
  useEffect(() => {
    const handleSuggestionClick = (e: Event) => {
      const customEvent = e as CustomEvent<{ prompt: string }>;
      if (customEvent.detail?.prompt) {
        setPrompt(customEvent.detail.prompt);
        setError('');
        // Focus the textarea
        textareaRef.current?.focus();
      }
    };

    window.addEventListener('suggestionClick', handleSuggestionClick);
    return () => window.removeEventListener('suggestionClick', handleSuggestionClick);
  }, []);

  const handleSend = (e: FormEvent) => {
    e.preventDefault();

    // Client-side validation
    const trimmedPrompt = prompt.trim();
    if (!trimmedPrompt) {
      setError('Please enter a message');
      return;
    }

    setError('');
    onSend(trimmedPrompt);
    setPrompt('');

    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = '24px';
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    // Send on Enter (but allow Shift+Enter for newlines)
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend(e);
    }
  };

  const handleChange = (e: ChangeEvent<HTMLTextAreaElement>) => {
    const newValue = e.target.value;
    setPrompt(newValue);
    setError('');
  };

  return (
    <form className="chat-input-container" onSubmit={handleSend}>
      <div className="input-wrapper">
        <div className="input-field-wrapper">
          <textarea
            ref={textareaRef}
            className="chat-input"
            value={prompt}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder="Message Agno..."
            disabled={isStreaming}
            rows={1}
            maxLength={2000}
          />
          <button
            type="submit"
            className="send-button"
            disabled={isStreaming || !prompt.trim()}
            aria-label="Send message"
            title={isStreaming ? 'Sending...' : 'Send message'}
          >
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          </button>
        </div>
        {error && <div className="input-error">{error}</div>}
      </div>
    </form>
  );
}

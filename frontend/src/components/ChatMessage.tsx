/**
 * ChatMessage component for displaying individual messages
 * Clean, minimal design without sender labels or timestamps
 */
import ReactMarkdown from 'react-markdown';
import { useState } from 'react';
import classNames from 'classnames';
import type { Message } from '../chatTypes';
import '../styles/chat.scss';

interface Props {
  message: Message;
}

export function ChatMessage(props: Props) {
  const blockClass = 'chat-message';
  const [isReasoningCollapsed, setIsReasoningCollapsed] = useState(false);
  const [isToolCallsCollapsed, setIsToolCallsCollapsed] = useState(false);
  const [expandedToolCallIds, setExpandedToolCallIds] = useState<Set<string>>(new Set());

  const handleToggleReasoning = () => {
    setIsReasoningCollapsed(!isReasoningCollapsed);
  };

  const handleToggleToolCalls = () => {
    setIsToolCallsCollapsed(!isToolCallsCollapsed);
  };

  const handleToggleToolCallItem = (toolCallId: string) => {
    setExpandedToolCallIds((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(toolCallId)) {
        newSet.delete(toolCallId);
      } else {
        newSet.add(toolCallId);
      }
      return newSet;
    });
  };

  // Use classNames for conditional BEM modifiers
  const containerClasses = classNames(blockClass, {
    [`${blockClass}--user`]: props.message.sender === 'user',
    [`${blockClass}--ai`]: props.message.sender === 'ai',
    [`${blockClass}--error`]: props.message.error
  });

  const reasoningClasses = classNames(`${blockClass}__reasoning`, {
    [`${blockClass}__reasoning--collapsed`]: isReasoningCollapsed
  });

  const reasoningHeaderClasses = classNames(`${blockClass}__reasoning-header`, {
    [`${blockClass}__reasoning-header--collapsed`]: isReasoningCollapsed
  });

  const reasoningContentClasses = classNames(`${blockClass}__reasoning-content`, {
    [`${blockClass}__reasoning-content--collapsed`]: isReasoningCollapsed
  });

  const toggleClasses = classNames(`${blockClass}__toggle`, {
    [`${blockClass}__toggle--collapsed`]: isReasoningCollapsed
  });

  const toolCallsClasses = classNames(`${blockClass}__tool-calls`, {
    [`${blockClass}__tool-calls--collapsed`]: isToolCallsCollapsed
  });

  const toolCallsHeaderClasses = classNames(`${blockClass}__tool-calls-header`, {
    [`${blockClass}__tool-calls-header--collapsed`]: isToolCallsCollapsed
  });

  const toolCallsContentClasses = classNames(`${blockClass}__tool-calls-content`, {
    [`${blockClass}__tool-calls-content--collapsed`]: isToolCallsCollapsed
  });

  const toolCallsToggleClasses = classNames(`${blockClass}__toggle`, {
    [`${blockClass}__toggle--collapsed`]: isToolCallsCollapsed
  });

  const contentClasses = classNames(`${blockClass}__content`);

  return (
    <div className={containerClasses}>
      {props.message.reasoning && (
        <div className={reasoningClasses}>
          <div
            className={reasoningHeaderClasses}
            onClick={handleToggleReasoning}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                handleToggleReasoning();
              }
            }}
          >
            <span className={`${blockClass}__reasoning-title`}>Thinking Process</span>
            <span className={toggleClasses}>
              ▼
            </span>
          </div>
          <div className={reasoningContentClasses}>
            <ReactMarkdown>{props.message.reasoning}</ReactMarkdown>
            {props.message.streaming && !props.message.content && (
              <span className={`${blockClass}__cursor`}></span>
            )}
          </div>
        </div>
      )}

      {props.message.toolCalls && props.message.toolCalls.length > 0 && (
        <div className={toolCallsClasses}>
          <div
            className={toolCallsHeaderClasses}
            onClick={handleToggleToolCalls}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                handleToggleToolCalls();
              }
            }}
          >
            <span className={`${blockClass}__tool-calls-title`}>
              Tool Calls ({props.message.toolCalls.length})
            </span>
            <span className={toolCallsToggleClasses}>
              ▼
            </span>
          </div>
          <div className={toolCallsContentClasses}>
            {props.message.toolCalls.map((toolCall) => {
              const isExpanded = expandedToolCallIds.has(toolCall.id);
              const hasResult = toolCall.result || toolCall.error;
              const hasReasoning = toolCall.reasoning;

              return (
                <div key={toolCall.id} className={`${blockClass}__tool-call`}>
                  <div
                    className={`${blockClass}__tool-call-header ${(hasResult || hasReasoning) ? `${blockClass}__tool-call-header--clickable` : ''}`}
                    onClick={() => (hasResult || hasReasoning) && handleToggleToolCallItem(toolCall.id)}
                    role={(hasResult || hasReasoning) ? "button" : undefined}
                    tabIndex={(hasResult || hasReasoning) ? 0 : undefined}
                    onKeyDown={(e) => {
                      if ((hasResult || hasReasoning) && (e.key === 'Enter' || e.key === ' ')) {
                        e.preventDefault();
                        handleToggleToolCallItem(toolCall.id);
                      }
                    }}
                  >
                    <div className={`${blockClass}__tool-call-info`}>
                      {(hasResult || hasReasoning) && (
                        <span className={`${blockClass}__tool-call-toggle ${isExpanded ? '' : `${blockClass}__tool-call-toggle--collapsed`}`}>
                          ▼
                        </span>
                      )}
                      <span className={`${blockClass}__tool-call-name`}>
                        {toolCall.name}
                      </span>
                    </div>
                    <span className={`${blockClass}__tool-call-status ${blockClass}__tool-call-status--${toolCall.status}`}>
                      {toolCall.status === 'started' && 'Running...'}
                      {toolCall.status === 'completed' && '✓ Completed'}
                      {toolCall.status === 'error' && '✗ Error'}
                    </span>
                  </div>
                  {hasReasoning && (
                    <div className={`${blockClass}__tool-call-reasoning ${isExpanded ? '' : `${blockClass}__tool-call-reasoning--collapsed`}`}>
                      <div className={`${blockClass}__tool-call-reasoning-label`}>Thinking:</div>
                      <ReactMarkdown>{toolCall.reasoning}</ReactMarkdown>
                    </div>
                  )}
                  {toolCall.input && (
                    <div className={`${blockClass}__tool-call-input`}>
                      <span className={`${blockClass}__tool-call-input-label`}>Query:</span>
                      <span className={`${blockClass}__tool-call-input-value`}>{toolCall.input}</span>
                    </div>
                  )}
                  {hasResult && (
                    <div className={`${blockClass}__tool-call-result ${isExpanded ? '' : `${blockClass}__tool-call-result--collapsed`}`}>
                      {toolCall.error ? (
                        <span className={`${blockClass}__tool-call-error`}>{toolCall.error}</span>
                      ) : (
                        <ReactMarkdown>{toolCall.result}</ReactMarkdown>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      <div className={contentClasses}>
        {props.message.content ? (
          <ReactMarkdown>{props.message.content}</ReactMarkdown>
        ) : props.message.streaming ? (
          'Thinking...'
        ) : null}
        {props.message.streaming && props.message.content && (
          <span className={`${blockClass}__cursor`}></span>
        )}
      </div>

      {props.message.error && (
        <div className={`${blockClass}__error`}>
          {props.message.error}
        </div>
      )}
    </div>
  );
}

/**
 * Custom hook for managing SSE chat connections and state
 */
import { useReducer, useEffect, useRef } from 'react';
import type {
  ChatState,
  Message,
  SSEChunkEvent,
  SSEToolCallEvent,
  SSEDoneEvent,
  SSEErrorEvent,
} from '../types/chat';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Action types
type ChatAction =
  | { type: 'ADD_USER_MESSAGE'; payload: Message }
  | { type: 'START_AI_MESSAGE'; payload: { id: string } }
  | { type: 'APPEND_REASONING'; payload: { text: string } }
  | { type: 'APPEND_CONTENT'; payload: { text: string } }
  | { type: 'START_TOOL_CALL'; payload: { toolCall: { id: string; name: string; input?: string } } }
  | { type: 'COMPLETE_TOOL_CALL'; payload: { toolId: string; result?: string; error?: string } }
  | { type: 'COMPLETE_AI_MESSAGE' }
  | { type: 'ERROR'; payload: { error: string } }
  | { type: 'SET_RUN_ID'; payload: { runId: string } }
  | { type: 'RESET_STREAMING' };

// Reducer for chat state management
function chatReducer(state: ChatState, action: ChatAction): ChatState {
  switch (action.type) {
    case 'ADD_USER_MESSAGE':
      return {
        ...state,
        messages: [...state.messages, action.payload],
      };

    case 'START_AI_MESSAGE':
      return {
        ...state,
        isStreaming: true,
        messages: [
          ...state.messages,
          {
            id: action.payload.id,
            sender: 'ai',
            content: '',
            reasoning: '',
            timestamp: new Date(),
            streaming: true,
          },
        ],
      };

    case 'APPEND_REASONING': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai') {
        return state;
      }

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            reasoning: (lastMessage.reasoning || '') + action.payload.text,
          },
        ],
      };
    }

    case 'APPEND_CONTENT': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai') {
        return state;
      }

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            content: lastMessage.content + action.payload.text,
          },
        ],
      };
    }

    case 'START_TOOL_CALL': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai') {
        return state;
      }

      const newToolCall = {
        id: action.payload.toolCall.id,
        name: action.payload.toolCall.name,
        status: 'started' as const,
        input: action.payload.toolCall.input,
      };

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            toolCalls: [...(lastMessage.toolCalls || []), newToolCall],
          },
        ],
      };
    }

    case 'COMPLETE_TOOL_CALL': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai' || !lastMessage.toolCalls) {
        return state;
      }

      const updatedToolCalls = lastMessage.toolCalls.map((tc) =>
        tc.id === action.payload.toolId
          ? {
              ...tc,
              status: (action.payload.error ? 'error' : 'completed') as 'error' | 'completed',
              result: action.payload.result,
              error: action.payload.error,
            }
          : tc
      );

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            toolCalls: updatedToolCalls,
          },
        ],
      };
    }

    case 'COMPLETE_AI_MESSAGE': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai') {
        return state;
      }

      return {
        ...state,
        isStreaming: false,
        currentRunId: null,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            streaming: false,
          },
        ],
      };
    }

    case 'ERROR': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai') {
        return { ...state, error: action.payload.error, isStreaming: false };
      }

      return {
        ...state,
        isStreaming: false,
        currentRunId: null,
        error: action.payload.error,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            streaming: false,
            error: action.payload.error,
          },
        ],
      };
    }

    case 'SET_RUN_ID':
      return {
        ...state,
        currentRunId: action.payload.runId,
      };

    case 'RESET_STREAMING':
      return {
        ...state,
        isStreaming: false,
        currentRunId: null,
      };

    default:
      return state;
  }
}

const initialState: ChatState = {
  messages: [],
  isStreaming: false,
  currentRunId: null,
  error: null,
};

export function useSSEChat() {
  const [state, dispatch] = useReducer(chatReducer, initialState);
  const eventSourceRef = useRef<EventSource | null>(null);

  // Cleanup EventSource on unmount
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
        eventSourceRef.current = null;
      }
    };
  }, []);

  const sendMessage = async (prompt: string) => {
    // Add user message
    const userMessage: Message = {
      id: crypto.randomUUID(),
      sender: 'user',
      content: prompt,
      timestamp: new Date(),
    };
    dispatch({ type: 'ADD_USER_MESSAGE', payload: userMessage });

    try {
      // Create chat run
      const response = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt }),
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      const runId = data.run_id;

      // Start AI message
      dispatch({ type: 'START_AI_MESSAGE', payload: { id: runId } });
      dispatch({ type: 'SET_RUN_ID', payload: { runId } });

      // Open SSE connection
      const eventSource = new EventSource(`${API_URL}${data.stream_url}`);
      eventSourceRef.current = eventSource;

      // Handle chunk events
      eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data);

        // Handle tool_call events
        if (data.type === 'tool_call') {
          const toolCallData: SSEToolCallEvent = data;

          if (toolCallData.status === 'started') {
            // Extract query from tool_args if it's a search tool
            let input: string | undefined;
            if (toolCallData.tool_args) {
              // For search_web tools, the query is typically in tool_args.query
              if ('query' in toolCallData.tool_args) {
                input = String(toolCallData.tool_args.query);
              } else {
                // Otherwise, stringify all args
                input = JSON.stringify(toolCallData.tool_args);
              }
            }

            dispatch({
              type: 'START_TOOL_CALL',
              payload: {
                toolCall: {
                  id: toolCallData.tool_id || crypto.randomUUID(),
                  name: toolCallData.tool_name,
                  input,
                },
              },
            });
          } else if (toolCallData.status === 'completed') {
            dispatch({
              type: 'COMPLETE_TOOL_CALL',
              payload: {
                toolId: toolCallData.tool_id || '',
                result: toolCallData.result,
              },
            });
          } else if (toolCallData.status === 'error') {
            dispatch({
              type: 'COMPLETE_TOOL_CALL',
              payload: {
                toolId: toolCallData.tool_id || '',
                error: toolCallData.error,
              },
            });
          }
          return;
        }

        // Handle reasoning and content events
        const chunkData: SSEChunkEvent = data;
        if (chunkData.type === 'reasoning') {
          dispatch({ type: 'APPEND_REASONING', payload: { text: chunkData.text } });
        } else if (chunkData.type === 'content') {
          dispatch({ type: 'APPEND_CONTENT', payload: { text: chunkData.text } });
        }
      };

      // Handle done event
      eventSource.addEventListener('done', (event) => {
        const data: SSEDoneEvent = JSON.parse(event.data);
        console.log(`Stream completed: ${data.total_chunks} chunks`);
        dispatch({ type: 'COMPLETE_AI_MESSAGE' });
        eventSource.close();
        eventSourceRef.current = null;
      });

      // Handle error event
      eventSource.addEventListener('error', (event) => {
        const messageEvent = event as MessageEvent;
        if (messageEvent.data) {
          const data: SSEErrorEvent = JSON.parse(messageEvent.data);
          dispatch({ type: 'ERROR', payload: { error: data.error } });
        } else {
          dispatch({
            type: 'ERROR',
            payload: { error: 'Connection error' },
          });
        }
        eventSource.close();
        eventSourceRef.current = null;
      });

      // Handle connection errors
      eventSource.onerror = () => {
        if (eventSource.readyState === EventSource.CLOSED) {
          console.log('SSE connection closed');
        } else {
          dispatch({
            type: 'ERROR',
            payload: { error: 'Unable to connect. Please try again.' },
          });
          eventSource.close();
          eventSourceRef.current = null;
        }
      };
    } catch (error) {
      dispatch({
        type: 'ERROR',
        payload: {
          error:
            error instanceof Error
              ? error.message
              : 'Unable to connect. Please try again.',
        },
      });
    }
  };

  return {
    messages: state.messages,
    isStreaming: state.isStreaming,
    error: state.error,
    sendMessage,
  };
}

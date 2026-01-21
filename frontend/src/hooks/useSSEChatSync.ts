/**
 * Custom hook for managing SSE chat connections using sync backend
 */
import { useReducer, useEffect, useRef } from 'react';
import type {
  ChatState,
  Message,
  SSEToolCallEvent,
  SSEDoneEvent,
  SSEErrorEvent,
  ToolCall,
} from '../chatTypes';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Action types
type ChatAction =
  | { type: 'ADD_USER_MESSAGE'; payload: Message }
  | { type: 'START_AI_MESSAGE'; payload: { id: string } }
  | { type: 'APPEND_REASONING'; payload: { text: string } }
  | { type: 'APPEND_CONTENT'; payload: { text: string } }
  | { type: 'START_TOOL_CALL'; payload: { toolCall: ToolCall } }
  | { type: 'COMPLETE_TOOL_CALL'; payload: { toolId: string; result?: string } }
  | { type: 'TOOL_CALL_ERROR'; payload: { toolId: string; error: string } }
  | { type: 'COMPLETE_AI_MESSAGE' }
  | { type: 'ERROR'; payload: { error: string } }
  | { type: 'SET_RUN_ID'; payload: { runId: string } }
  | { type: 'SET_CONVERSATION_ID'; payload: { conversationId: string | null } }
  | { type: 'LOAD_MESSAGES'; payload: { messages: Message[] } }
  | { type: 'RESET_MESSAGES' }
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

      const toolCalls = lastMessage.toolCalls || [];

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            toolCalls: [...toolCalls, action.payload.toolCall],
          },
        ],
      };
    }

    case 'COMPLETE_TOOL_CALL': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai' || !lastMessage.toolCalls) {
        return state;
      }

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            toolCalls: lastMessage.toolCalls.map(tc =>
              tc.id === action.payload.toolId
                ? { ...tc, status: 'completed' as const, result: action.payload.result }
                : tc
            ),
          },
        ],
      };
    }

    case 'TOOL_CALL_ERROR': {
      const lastMessage = state.messages[state.messages.length - 1];
      if (!lastMessage || lastMessage.sender !== 'ai' || !lastMessage.toolCalls) {
        return state;
      }

      return {
        ...state,
        messages: [
          ...state.messages.slice(0, -1),
          {
            ...lastMessage,
            toolCalls: lastMessage.toolCalls.map(tc =>
              tc.id === action.payload.toolId
                ? { ...tc, status: 'error' as const, error: action.payload.error }
                : tc
            ),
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

    case 'SET_CONVERSATION_ID':
      return {
        ...state,
        currentConversationId: action.payload.conversationId,
      };

    case 'LOAD_MESSAGES':
      return {
        ...state,
        messages: action.payload.messages,
      };

    case 'RESET_MESSAGES':
      return {
        ...state,
        messages: [],
        error: null,
      };

    default:
      return state;
  }
}

const initialState: ChatState = {
  messages: [],
  isStreaming: false,
  currentRunId: null,
  currentConversationId: null,
  error: null,
};

export function useSSEChatSync() {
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
      // Create chat run using SYNC endpoint
      const response = await fetch(`${API_URL}/api/chat-sync`, {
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

        if (data.type === 'reasoning') {
          dispatch({ type: 'APPEND_REASONING', payload: { text: data.text } });
        } else if (data.type === 'content') {
          dispatch({ type: 'APPEND_CONTENT', payload: { text: data.text } });
        } else if (data.type === 'tool_call') {
          const toolData = data as SSEToolCallEvent;
          const toolId = toolData.tool_id || crypto.randomUUID();

          if (toolData.status === 'started') {
            // Extract query from tool_args if it's a search tool
            let input: string | undefined;
            if (toolData.tool_args) {
              // For search_web tools, the query is typically in tool_args.query
              if ('query' in toolData.tool_args) {
                input = String(toolData.tool_args.query);
              } else {
                // Otherwise, stringify all args
                input = JSON.stringify(toolData.tool_args);
              }
            }

            dispatch({
              type: 'START_TOOL_CALL',
              payload: {
                toolCall: {
                  id: toolId,
                  name: toolData.tool_name,
                  status: 'started',
                  input,
                },
              },
            });
          } else if (toolData.status === 'completed') {
            dispatch({
              type: 'COMPLETE_TOOL_CALL',
              payload: { toolId, result: toolData.result },
            });
          } else if (toolData.status === 'error') {
            dispatch({
              type: 'TOOL_CALL_ERROR',
              payload: { toolId, error: toolData.error || 'Unknown error' },
            });
          }
        }
      };

      // Handle done event
      eventSource.addEventListener('done', (event) => {
        const data: SSEDoneEvent = JSON.parse(event.data);
        console.log(`SYNC Stream completed: ${data.total_chunks} chunks`);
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

  // Set the current conversation ID
  const setCurrentConversationId = (conversationId: string | null) => {
    dispatch({ type: 'SET_CONVERSATION_ID', payload: { conversationId } });
  };

  // Load messages from a conversation
  const loadMessages = (messages: Message[]) => {
    dispatch({ type: 'LOAD_MESSAGES', payload: { messages } });
  };

  // Reset all messages (for new chat)
  const resetMessages = () => {
    dispatch({ type: 'RESET_MESSAGES' });
    dispatch({ type: 'SET_CONVERSATION_ID', payload: { conversationId: null } });
  };

  return {
    messages: state.messages,
    isStreaming: state.isStreaming,
    error: state.error,
    currentConversationId: state.currentConversationId,
    sendMessage,
    setCurrentConversationId,
    loadMessages,
    resetMessages,
  };
}
/**
 * TypeScript types for chat messages and SSE events
 * Updated with conversation history types
 */

export type MessageSender = 'user' | 'ai';

export type MessageStatus = 'pending' | 'streaming' | 'completed' | 'error';

export type ToolCallStatus = 'started' | 'completed' | 'error';

export interface ToolCall {
  id: string;
  name: string;
  status: ToolCallStatus;
  input?: string;
  result?: string;
  error?: string;
  reasoning?: string;  // Thinking process specific to this tool call
}

export interface Message {
  id: string;
  sender: MessageSender;
  content: string;
  reasoning?: string;
  timestamp: Date;
  streaming?: boolean;
  error?: string;
  toolCalls?: ToolCall[];
}

export interface ChatState {
  messages: Message[];
  isStreaming: boolean;
  currentRunId: string | null;
  currentConversationId: string | null;
  error: string | null;
}

// SSE Event payloads
export interface SSEChunkEvent {
  type: 'reasoning' | 'content';
  text: string;
  messageOrder: number;
}

export interface SSEToolCallEvent {
  type: 'tool_call';
  status: 'started' | 'completed' | 'error';
  tool_name: string;
  tool_id: string | null;
  tool_args?: Record<string, any>;
  result?: string;
  error?: string;
  messageOrder: number;
}

export interface SSEToolReasoningEvent {
  type: 'tool_reasoning';
  text: string;
  tool_id: string | null;
  messageOrder: number;
}

export interface SSEDoneEvent {
  total_chunks: number;
}

export interface SSEErrorEvent {
  error: string;
  code: string;
}

// API Request/Response types
export interface ChatRequest {
  prompt: string;
  conversation_id?: string;
}

export interface ChatResponse {
  run_id: string;
  stream_url: string;
  status: string;
  created_at: string;
  conversation_id?: string;
}

// Conversation types
export interface ConversationMessage {
  id: string;
  conversation_id: string;
  run_id?: string;
  sender: 'user' | 'ai';
  content?: string;
  reasoning?: string;
  tool_calls?: ConversationToolCall[];
  timestamp: string;
}

export interface ConversationToolCall {
  id: string;
  name: string;
  status: 'started' | 'completed' | 'error';
  input: any;
  result?: string;
  error?: string;
}

export type ConversationData = {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: ConversationMessage[];
};

export interface ConversationListItem {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

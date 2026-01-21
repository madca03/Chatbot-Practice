/**
 * Service for conversation API calls
 */

import type { ConversationData } from '../chatTypes';
import type { ConversationListItem } from '../chatTypes';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const conversationService = {
  /**
   * Get list of all conversations
   */
  async listConversations(): Promise<ConversationListItem[]> {
    const response = await fetch(`${API_BASE}/api/conversations`);
    if (!response.ok) {
      throw new Error('Failed to fetch conversations');
    }
    return response.json();
  },

  /**
   * Get a single conversation with all messages
   */
  async getConversation(conversationId: string): Promise<ConversationData> {
    const response = await fetch(`${API_BASE}/api/conversations/${conversationId}`);
    if (!response.ok) {
      throw new Error('Failed to fetch conversation');
    }
    return response.json();
  },

  /**
   * Create a new conversation
   */
  async createConversation(title?: string): Promise<ConversationData> {
    const response = await fetch(`${API_BASE}/api/conversations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(title ? { title } : {}),
    });
    if (!response.ok) {
      throw new Error('Failed to create conversation');
    }
    return response.json();
  },

  /**
   * Update conversation title
   */
  async updateConversation(
    conversationId: string,
    title: string
  ): Promise<ConversationData> {
    const response = await fetch(`${API_BASE}/api/conversations/${conversationId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    });
    if (!response.ok) {
      throw new Error('Failed to update conversation');
    }
    return response.json();
  },

  /**
   * Delete a conversation
   */
  async deleteConversation(conversationId: string): Promise<void> {
    const response = await fetch(`${API_BASE}/api/conversations/${conversationId}`, {
      method: 'DELETE',
    });
    if (!response.ok) {
      throw new Error('Failed to delete conversation');
    }
  },
};

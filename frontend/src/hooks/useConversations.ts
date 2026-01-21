/**
 * Hook for managing conversations
 */

import { useState, useCallback, useEffect } from 'react';
import type { ConversationListItem, ConversationData } from '../chatTypes';
import { conversationService } from '../services/conversationService';

export function useConversations() {
  const [conversations, setConversations] = useState<ConversationListItem[]>([]);
  const [currentConversation, setCurrentConversation] = useState<ConversationData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load all conversations
  const loadConversations = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await conversationService.listConversations();
      setConversations(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversations');
    } finally {
      setLoading(false);
    }
  }, []);

  // Load a specific conversation
  const loadConversation = useCallback(async (conversationId: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await conversationService.getConversation(conversationId);
      setCurrentConversation(data);
      return data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversation');
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Create a new conversation
  const createConversation = useCallback(async (title?: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await conversationService.createConversation(title);
      setConversations(prev => [{
        id: data.id,
        title: data.title,
        created_at: data.created_at,
        updated_at: data.updated_at,
        message_count: data.messages.length
      }, ...prev]);
      setCurrentConversation(data);
      return data;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create conversation');
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Update conversation title
  const updateConversationTitle = useCallback(async (conversationId: string, title: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await conversationService.updateConversation(conversationId, title);
      setConversations(prev =>
        prev.map(conv => (conv.id === conversationId ? { ...conv, title: data.title } : conv))
      );
      if (currentConversation?.id === conversationId) {
        setCurrentConversation(data);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update conversation');
      throw err;
    } finally {
      setLoading(false);
    }
  }, [currentConversation]);

  // Delete a conversation
  const deleteConversation = useCallback(async (conversationId: string) => {
    setLoading(true);
    setError(null);
    try {
      await conversationService.deleteConversation(conversationId);
      setConversations(prev => prev.filter(conv => conv.id !== conversationId));
      if (currentConversation?.id === conversationId) {
        setCurrentConversation(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete conversation');
      throw err;
    } finally {
      setLoading(false);
    }
  }, [currentConversation]);

  // Clear current conversation (start new chat)
  const clearCurrentConversation = useCallback(() => {
    setCurrentConversation(null);
  }, []);

  // Auto-load conversations on mount
  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  return {
    conversations,
    currentConversation,
    loading,
    error,
    loadConversations,
    loadConversation,
    createConversation,
    updateConversationTitle,
    deleteConversation,
    clearCurrentConversation,
    setCurrentConversation,
  };
}

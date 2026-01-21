/**
 * ConversationSidebar Component
 * Displays list of conversations with selection and management
 */

import { useState } from 'react';
import type { ConversationListItem } from '../../chatTypes';
import { ConfirmModal } from '../ConfirmModal/ConfirmModal';
import styles from './ConversationSidebar.module.scss';

interface ConversationSidebarProps {
  conversations: ConversationListItem[];
  currentConversationId: string | null;
  onSelectConversation: (conversationId: string) => void;
  onNewChat: () => void;
  onDeleteConversation?: (conversationId: string) => void;
  loading?: boolean;
}

export function ConversationSidebar({
  conversations,
  currentConversationId,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  loading = false,
}: ConversationSidebarProps) {
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [conversationToDelete, setConversationToDelete] = useState<string | null>(null);

  const handleDeleteClick = (e: React.MouseEvent, conversationId: string) => {
    e.stopPropagation(); // Prevent selecting the conversation when deleting
    setConversationToDelete(conversationId);
    setDeleteModalOpen(true);
  };

  const handleDeleteConfirm = async () => {
    if (!conversationToDelete) return;

    setDeletingId(conversationToDelete);
    setDeleteModalOpen(false);

    try {
      await onDeleteConversation?.(conversationToDelete);
    } finally {
      setDeletingId(null);
      setConversationToDelete(null);
    }
  };

  const handleDeleteCancel = () => {
    setDeleteModalOpen(false);
    setConversationToDelete(null);
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

    if (diffDays === 0) {
      return 'Today';
    } else if (diffDays === 1) {
      return 'Yesterday';
    } else if (diffDays < 7) {
      return date.toLocaleDateString('en-US', { weekday: 'short' });
    } else {
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }
  };

  return (
    <>
      <div className={styles.sidebar}>
        <div className={styles.sidebar__header}>
          <h2 className={styles.sidebar__title}>Conversations</h2>
          <button
            className={styles.sidebar__newBtn}
            onClick={onNewChat}
            disabled={loading}
          >
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path
                d="M10 5V15M5 10H15"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
              />
            </svg>
            New Chat
          </button>
        </div>

        <div className={styles.sidebar__list}>
          {loading && conversations.length === 0 ? (
            <div className={styles.sidebar__loading}>Loading conversations...</div>
          ) : conversations.length === 0 ? (
            <div className={styles.sidebar__empty}>
              No conversations yet. Start a new chat!
            </div>
          ) : (
            conversations.map((conversation) => (
              <div
                key={conversation.id}
                className={`${styles.sidebar__item} ${
                  currentConversationId === conversation.id ? styles['sidebar__item--active'] : ''
                }`}
                onClick={() => onSelectConversation(conversation.id)}
              >
                <div className={styles.sidebar__itemContent}>
                  <div className={styles.sidebar__itemTitle}>{conversation.title}</div>
                  <div className={styles.sidebar__itemMeta}>
                    <span className={styles.sidebar__itemDate}>
                      {formatDate(conversation.updated_at)}
                    </span>
                    <span className={styles.sidebar__itemCount}>
                      {conversation.message_count} {conversation.message_count === 1 ? 'message' : 'messages'}
                    </span>
                  </div>
                </div>
                {onDeleteConversation && (
                  <button
                    className={styles.sidebar__deleteBtn}
                    onClick={(e) => handleDeleteClick(e, conversation.id)}
                    disabled={deletingId === conversation.id}
                    title="Delete conversation"
                  >
                    {deletingId === conversation.id ? (
                      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                        <circle cx="8" cy="8" r="7" stroke="currentColor" strokeWidth="2" />
                      </svg>
                    ) : (
                      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                        <path
                          d="M3 5H13M5 5V13C5 13.55 5.45 14 6 14H10C10.55 14 11 13.55 11 13V5M5 5L5.5 3.5C5.72 2.85 6.32 2.4 7 2.4H9C9.68 2.4 10.28 2.85 10.5 3.5L11 5"
                          stroke="currentColor"
                          strokeWidth="1.5"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                        />
                      </svg>
                    )}
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      </div>

      <ConfirmModal
        isOpen={deleteModalOpen}
        title="Delete Conversation"
        message="Are you sure you want to delete this conversation? This action cannot be undone."
        confirmLabel="Delete"
        cancelLabel="Cancel"
        onConfirm={handleDeleteConfirm}
        onCancel={handleDeleteCancel}
        isDestructive={true}
      />
    </>
  );
}

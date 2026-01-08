/**
 * ChatLayout Component
 * Provides the common layout structure for chat interfaces
 */
import type { ReactNode } from 'react';
import styles from './ChatLayout.module.scss';

interface ChatLayoutProps {
  /** Header content */
  header: ReactNode;
  /** Chat transcript/content area */
  children: ReactNode;
  /** Input area */
  input: ReactNode;
}

export function ChatLayout({ header, children, input }: ChatLayoutProps) {
  return (
    <div className={styles['chat-layout']}>
      {header}
      <div className={styles['chat-layout__content']}>
        {children}
      </div>
      <div className={styles['chat-layout__input']}>
        {input}
      </div>
    </div>
  );
}

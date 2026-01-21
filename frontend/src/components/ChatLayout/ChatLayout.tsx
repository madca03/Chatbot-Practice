/**
 * ChatLayout Component
 * Provides the common layout structure for chat interfaces
 */
import { useState, useEffect } from 'react';
import type { ReactNode } from 'react';
import styles from './ChatLayout.module.scss';

interface ChatLayoutProps {
  /** Sidebar content */
  sidebar?: ReactNode;
  /** Header content */
  header: ReactNode;
  /** Chat transcript/content area */
  children: ReactNode;
  /** Input area */
  input: ReactNode;
}

export function ChatLayout({ sidebar, header, children, input }: ChatLayoutProps) {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isMobile, setIsMobile] = useState(false);

  // Detect mobile screen size
  useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth < 768);
    };

    checkMobile();
    window.addEventListener('resize', checkMobile);
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  // Close sidebar when clicking overlay on mobile
  const handleOverlayClick = () => {
    if (isMobile && isSidebarOpen) {
      setIsSidebarOpen(false);
    }
  };

  const toggleSidebar = () => {
    setIsSidebarOpen(!isSidebarOpen);
  };

  return (
    <div className={styles['chat-layout']}>
      {sidebar && (
        <>
          {/* Mobile overlay */}
          {isMobile && isSidebarOpen && (
            <div
              className={styles['chat-layout__overlay']}
              onClick={handleOverlayClick}
              aria-hidden="true"
            />
          )}

          <div
            className={`${styles['chat-layout__sidebar']} ${
              isSidebarOpen ? styles['chat-layout__sidebar--open'] : styles['chat-layout__sidebar--collapsed']
            } ${isMobile && isSidebarOpen ? styles['chat-layout__sidebar--mobile'] : ''}`}
          >
            {sidebar}
          </div>
        </>
      )}
      <div
        className={`${styles['chat-layout__main']} ${
          !isSidebarOpen ? styles['chat-layout__main--expanded'] : ''
        }`}
      >
        <div className={styles['chat-layout__toggle-wrapper']}>
          <button
            className={`${styles['chat-layout__sidebar-toggle']} ${
              isMobile && isSidebarOpen ? styles['chat-layout__sidebar-toggle--mobile'] : ''
            }`}
            onClick={toggleSidebar}
            aria-label={isSidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
          >
            <svg
              width="24"
              height="24"
              viewBox="0 0 24 24"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M3 12H21M3 6H21M3 18H21"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </button>
        </div>
        {header}
        <div className={styles['chat-layout__content']}>
          {children}
        </div>
        <div className={styles['chat-layout__input']}>
          {input}
        </div>
      </div>
    </div>
  );
}

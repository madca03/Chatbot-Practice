/**
 * ChatHeader Component
 * Displays the app title, theme toggle, and navigation link to switch between sync/async versions
 */
import { Link } from 'react-router-dom';
import { ThemeToggle } from '../ThemeToggle';
import styles from './ChatHeader.module.scss';

interface ChatHeaderProps {
  /** The route path for the navigation link */
  navigationTo: string;
  /** The label for the navigation link */
  navigationLabel: string;
}

export function ChatHeader({ navigationTo, navigationLabel }: ChatHeaderProps) {
  return (
    <header className={styles['chat-header']}>
      <div className={styles['chat-header__content']}>
        <h1 className={styles['chat-header__title']}>Agno</h1>
        <div className={styles['chat-header__actions']}>
          <ThemeToggle />
          <Link
            to={navigationTo}
            className={styles['chat-header__nav-link']}
          >
            {navigationLabel}
          </Link>
        </div>
      </div>
    </header>
  );
}

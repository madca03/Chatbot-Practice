/**
 * Sync Chat Interface - ChatGPT-like redesign
 * Clean, minimal design with neutral colors
 */
import { useSSEChatSync } from '../hooks/useSSEChatSync';
import { ChatTranscript } from '../components/ChatTranscript';
import { ChatInput } from '../components/ChatInput';
import { ChatLayout } from '../components/ChatLayout/ChatLayout';
import { ChatHeader } from '../components/ChatHeader/ChatHeader';

function SyncChat() {
  const { messages, isStreaming, sendMessage } = useSSEChatSync();

  return (
    <ChatLayout
      header={<ChatHeader navigationTo="/" navigationLabel="Async Version" />}
      input={<ChatInput onSend={sendMessage} isStreaming={isStreaming} />}
    >
      <ChatTranscript messages={messages} />
    </ChatLayout>
  );
}

export default SyncChat;

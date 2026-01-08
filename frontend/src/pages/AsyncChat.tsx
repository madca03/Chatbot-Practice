/**
 * Async Chat Interface - ChatGPT-like redesign
 * Clean, minimal design with neutral colors
 */
import { useSSEChat } from '../hooks/useSSEChat';
import { ChatTranscript } from '../components/ChatTranscript';
import { ChatInput } from '../components/ChatInput';
import { ChatLayout } from '../components/ChatLayout/ChatLayout';
import { ChatHeader } from '../components/ChatHeader/ChatHeader';

function AsyncChat() {
  const { messages, isStreaming, sendMessage } = useSSEChat();

  return (
    <ChatLayout
      header={<ChatHeader navigationTo="/sync" navigationLabel="Sync Version" />}
      input={<ChatInput onSend={sendMessage} isStreaming={isStreaming} />}
    >
      <ChatTranscript messages={messages} />
    </ChatLayout>
  );
}

export default AsyncChat;

/**
 * Main App component with sync chat interface
 */
import { useSSEChatSync } from '../hooks/useSSEChatSync';
import { ChatTranscript } from '../components/ChatTranscript';
import { ChatInput } from '../components/ChatInput';
import { ChatLayout } from '../components/ChatLayout';
import { ChatHeader } from '../components/ChatHeader';

function App() {
  const { messages, isStreaming, sendMessage } = useSSEChatSync();

  return (
    <ChatLayout
      header={<ChatHeader navigationTo="/async" navigationLabel="Async Version" />}
      input={<ChatInput onSend={sendMessage} isStreaming={isStreaming} />}
    >
      <ChatTranscript messages={messages} />
    </ChatLayout>
  );
}

export default App;
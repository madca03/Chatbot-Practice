/**
 * Main App component with sync chat interface and conversation history
 */
import { useSSEChatSync } from '../hooks/useSSEChatSync';
import { useConversations } from '../hooks/useConversations';
import { ChatTranscript } from '../components/ChatTranscript';
import { ChatInput } from '../components/ChatInput';
import { ChatLayout } from '../components/ChatLayout';
import { ChatHeader } from '../components/ChatHeader';
import { ConversationSidebar } from '../components/ConversationSidebar/ConversationSidebar';
import type { ConversationMessage } from '../chatTypes';

function App() {
  const { messages, isStreaming, sendMessage, setCurrentConversationId, loadMessages, resetMessages } = useSSEChatSync();
  const {
    conversations,
    currentConversation,
    loading,
    loadConversation,
    deleteConversation,
    clearCurrentConversation,
  } = useConversations();

  // Handle selecting a conversation
  const handleSelectConversation = async (conversationId: string) => {
    try {
      const conversation = await loadConversation(conversationId);
      setCurrentConversationId(conversationId);

      // Convert conversation messages to chat messages
      const chatMessages = conversation.messages.map((msg: ConversationMessage) => ({
        id: msg.id,
        sender: msg.sender as 'user' | 'ai',
        content: msg.content || '',
        reasoning: msg.reasoning,
        timestamp: new Date(msg.timestamp),
        toolCalls: msg.tool_calls?.map(tc => ({
          id: tc.id,
          name: tc.name,
          status: tc.status as 'started' | 'completed' | 'error',
          input: JSON.stringify(tc.input),
          result: tc.result,
          error: tc.error,
        })),
      }));

      loadMessages(chatMessages);
    } catch (error) {
      console.error('Failed to load conversation:', error);
    }
  };

  // Handle new chat
  const handleNewChat = () => {
    clearCurrentConversation();
    resetMessages();
  };

  return (
    <ChatLayout
      sidebar={
        <ConversationSidebar
          conversations={conversations}
          currentConversationId={currentConversation?.id || null}
          onSelectConversation={handleSelectConversation}
          onNewChat={handleNewChat}
          onDeleteConversation={deleteConversation}
          loading={loading}
        />
      }
      header={<ChatHeader navigationTo="/async" navigationLabel="Async Version" />}
      input={<ChatInput onSend={sendMessage} isStreaming={isStreaming} />}
    >
      <ChatTranscript messages={messages} />
    </ChatLayout>
  );
}

export default App;
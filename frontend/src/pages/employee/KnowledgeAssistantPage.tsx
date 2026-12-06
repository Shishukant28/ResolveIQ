import React, { useEffect, useRef, useState } from 'react';
import {
  Activity, Bot, BookOpen, Check, ChevronLeft, ChevronRight, Clock3,
  FileText, Loader2, MessageCircle, Plus, Send, Sparkles, ThumbsDown,
  ThumbsUp, WifiOff, X,
} from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { RAGCitation } from '../../types';

type ChatMessage = {
  id?: number;
  role: 'user' | 'assistant';
  content: string;
  citations?: RAGCitation[];
  grounded?: boolean;
  confidence?: number;
  reward?: number | null;
  strategy?: string | null;
  sendingFeedback?: boolean;
};

type ConversationItem = { id: string; title: string; updated_at: string; message_count: number };
type LearningStats = {
  total_replies: number;
  rated_replies: number;
  positive_feedback: number;
  negative_feedback: number;
  helpfulness_rate: number | null;
  learning_method: string;
  offline: boolean;
};

const suggestedQuestions = [
  'Wi-Fi connected hai, lekin internet nahi chal raha. Kya karun?',
  'Cisco AnyConnect VPN error 412 kaise fix karun?',
  'Mera Active Directory account lock ho gaya hai.',
  'Outlook email send aur receive nahi kar raha.',
  'CrowdStrike ne malware alert diya hai. Next step kya hai?',
  'Mere recent ticket ka status batao.',
];

const renderFormattedText = (text: string) => text.split('\n').map((line, index) => (
  <React.Fragment key={index}>
    {line.split(/(\*\*[^*]+\*\*)/g).map((part, partIndex) =>
      part.startsWith('**') && part.endsWith('**')
        ? <strong key={partIndex} className="font-semibold text-slate-900 dark:text-white">{part.slice(2, -2)}</strong>
        : <React.Fragment key={partIndex}>{part}</React.Fragment>
    )}
    {index < text.split('\n').length - 1 && <br />}
  </React.Fragment>
));

export const KnowledgeAssistantPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [conversations, setConversations] = useState<ConversationItem[]>([]);
  const [stats, setStats] = useState<LearningStats | null>(null);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const endRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const loadSidebarData = async () => {
    try {
      const [history, learning] = await Promise.all([
        apiFetch<{ items: ConversationItem[] }>('/api/v1/chatbot/conversations'),
        apiFetch<LearningStats>('/api/v1/chatbot/learning-stats'),
      ]);
      setConversations(history.items || []);
      setStats(learning);
    } catch {
      // The conversation view itself remains usable; errors surface on send.
    }
  };

  useEffect(() => { void loadSidebarData(); }, []);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }); }, [messages, loading]);

  const startNewChat = () => {
    setConversationId(null);
    setMessages([]);
    setQuestion('');
    setError(null);
    inputRef.current?.focus();
  };

  const openConversation = async (id: string) => {
    setHistoryLoading(true);
    setError(null);
    try {
      const result = await apiFetch<{ conversation: { id: string }; messages: any[] }>(
        `/api/v1/chatbot/conversations/${encodeURIComponent(id)}`
      );
      setConversationId(result.conversation.id);
      setMessages(result.messages.map((item) => ({
        id: item.id,
        role: item.role,
        content: item.content,
        citations: item.citations || [],
        grounded: item.grounded,
        confidence: item.confidence,
        reward: item.reward,
        strategy: item.strategy,
      })));
    } catch (err: any) {
      setError(err.message || 'Conversation load nahi ho paayi.');
    } finally {
      setHistoryLoading(false);
    }
  };

  const sendMessage = async (value?: string) => {
    const text = (value ?? question).trim();
    if (!text || loading) return;
    setQuestion('');
    setError(null);
    setMessages((current) => [...current, { role: 'user', content: text }]);
    setLoading(true);
    try {
      const result = await apiFetch<{
        conversation_id: string; message_id: number; reply: string; citations: RAGCitation[];
        confidence: number; grounded: boolean; strategy: string | null;
      }>('/api/v1/chatbot/message', {
        method: 'POST',
        body: JSON.stringify({ message: text, conversation_id: conversationId }),
      });
      setConversationId(result.conversation_id);
      setMessages((current) => [...current, {
        id: result.message_id,
        role: 'assistant',
        content: result.reply,
        citations: result.citations || [],
        confidence: result.confidence,
        grounded: result.grounded,
        strategy: result.strategy,
        reward: null,
      }]);
      void loadSidebarData();
    } catch (err: any) {
      setError(err.message || 'Chatbot se connect nahi ho paaya. Backend running hai?');
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const sendFeedback = async (messageId: number | undefined, rating: 'up' | 'down') => {
    if (!messageId) return;
    setMessages((current) => current.map((item) => item.id === messageId ? { ...item, sendingFeedback: true } : item));
    try {
      await apiFetch('/api/v1/chatbot/feedback', {
        method: 'POST',
        body: JSON.stringify({ message_id: messageId, rating }),
      });
      setMessages((current) => current.map((item) => item.id === messageId
        ? { ...item, reward: rating === 'up' ? 1 : -1, sendingFeedback: false }
        : item));
      void loadSidebarData();
    } catch (err: any) {
      setError(err.message || 'Feedback save nahi hua.');
      setMessages((current) => current.map((item) => item.id === messageId ? { ...item, sendingFeedback: false } : item));
    }
  };

  return (
    <AppShellLayout portalScope="employee">
      <div className="max-w-7xl mx-auto space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/20 text-cyan-500 dark:text-cyan-300 text-[11px] font-mono uppercase tracking-wider mb-2">
              <WifiOff className="w-3.5 h-3.5" /> 100% Local • No API Key
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">ResolveIQ Chatbot</h1>
            <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1 max-w-2xl">
              Apne IT issues natural language mein poochhein. Chatbot local runbooks search karta hai, ticket status batata hai aur aapke feedback se response style improve karta hai.
            </p>
          </div>
          <button onClick={startNewChat} className="btn-primary text-xs py-2.5 px-4 self-start sm:self-auto">
            <Plus className="w-4 h-4" /> New conversation
          </button>
        </div>

        <div className="grid lg:grid-cols-[260px_minmax(0,1fr)] gap-4 items-start">
          <aside className={`${sidebarOpen ? 'block' : 'hidden'} lg:block space-y-4`}>
            <GlassCard className="p-3">
              <div className="flex items-center justify-between px-2 py-1 mb-2">
                <span className="text-[11px] font-mono uppercase tracking-wider text-slate-500 dark:text-slate-400">Recent conversations</span>
                <button onClick={() => setSidebarOpen(false)} className="lg:hidden p-1 rounded hover:bg-white/10" aria-label="Hide conversation list"><X className="w-4 h-4" /></button>
              </div>
              <div className="space-y-1 max-h-[360px] overflow-y-auto">
                {conversations.length === 0 && <p className="text-xs text-slate-500 px-2 py-3">Abhi koi saved conversation nahi hai.</p>}
                {conversations.map((item) => (
                  <button key={item.id} onClick={() => void openConversation(item.id)} className={`w-full text-left flex gap-2 p-2.5 rounded-xl text-xs transition-colors ${conversationId === item.id ? 'bg-cyan-500/10 border border-cyan-500/20 text-cyan-600 dark:text-cyan-300' : 'hover:bg-slate-200/60 dark:hover:bg-white/5 text-slate-600 dark:text-slate-300'}`}>
                    <MessageCircle className="w-4 h-4 mt-0.5 shrink-0" />
                    <span className="min-w-0"><span className="block truncate font-medium">{item.title}</span><span className="text-[10px] text-slate-500">{item.message_count} messages</span></span>
                  </button>
                ))}
              </div>
            </GlassCard>

            <GlassCard className="p-4 space-y-3">
              <div className="flex items-center gap-2"><Activity className="w-4 h-4 text-cyan-500" /><span className="text-xs font-semibold">Learning status</span></div>
              <div className="grid grid-cols-2 gap-2">
                <div className="rounded-xl bg-slate-200/50 dark:bg-white/5 p-2.5"><p className="text-[10px] text-slate-500">Replies</p><p className="text-xl font-bold">{stats?.total_replies ?? '—'}</p></div>
                <div className="rounded-xl bg-slate-200/50 dark:bg-white/5 p-2.5"><p className="text-[10px] text-slate-500">Rated</p><p className="text-xl font-bold">{stats?.rated_replies ?? '—'}</p></div>
              </div>
              <div className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed">
                {stats?.helpfulness_rate !== null && stats?.helpfulness_rate !== undefined
                  ? `Helpful feedback: ${Math.round(stats.helpfulness_rate * 100)}%`
                  : 'Replies par 👍/👎 dekar learning start karein.'}
              </div>
              <p className="text-[10px] text-slate-500 border-t border-slate-200 dark:border-white/10 pt-2">Policy: contextual bandit • feedback saved locally</p>
            </GlassCard>
          </aside>

          <GlassCard className="p-0 overflow-hidden border-cyan-500/20 min-w-0">
            <div className="flex items-center justify-between gap-3 px-4 sm:px-5 py-3 border-b border-slate-200 dark:border-white/10 bg-slate-100/60 dark:bg-white/[0.025]">
              <div className="flex items-center gap-3 min-w-0">
                {!sidebarOpen && <button onClick={() => setSidebarOpen(true)} className="lg:hidden p-1.5 rounded-lg hover:bg-white/10" aria-label="Show conversations"><ChevronRight className="w-4 h-4" /></button>}
                <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center text-white shrink-0"><Bot className="w-5 h-5" /></div>
                <div className="min-w-0"><p className="text-sm font-bold truncate">ResolveIQ Assistant</p><p className="text-[10px] text-emerald-500 flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> Running locally</p></div>
              </div>
              <div className="hidden sm:flex items-center gap-2 text-[10px] text-slate-500"><Sparkles className="w-3.5 h-3.5 text-cyan-500" /> Learns from feedback</div>
            </div>

            <div className="h-[min(62vh,620px)] min-h-[390px] overflow-y-auto p-4 sm:p-6 space-y-5 bg-slate-50/60 dark:bg-[#080d17]/30">
              {messages.length === 0 && !historyLoading && (
                <div className="max-w-2xl mx-auto py-6 sm:py-10">
                  <div className="mx-auto w-14 h-14 rounded-2xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-500 mb-4"><Bot className="w-7 h-7" /></div>
                  <h2 className="text-xl font-bold text-center">Namaste! Main aapki kya help karun?</h2>
                  <p className="text-xs text-center text-slate-500 dark:text-slate-400 mt-2 mb-7">IT problem ko simple words mein type karein. Main local knowledge base se relevant steps aur references dhoondhunga.</p>
                  <div className="grid sm:grid-cols-2 gap-2">
                    {suggestedQuestions.map((item) => <button key={item} onClick={() => void sendMessage(item)} className="group text-left p-3 rounded-xl border border-slate-200 dark:border-white/10 bg-white/70 dark:bg-white/[0.03] hover:border-cyan-500/40 hover:bg-cyan-500/5 transition-colors text-xs text-slate-600 dark:text-slate-300"><span className="flex items-start gap-2"><Sparkles className="w-3.5 h-3.5 text-cyan-500 shrink-0 mt-0.5" />{item}</span></button>)}
                  </div>
                </div>
              )}
              {historyLoading && <div className="h-full flex items-center justify-center text-xs text-slate-500 gap-2"><Loader2 className="w-4 h-4 animate-spin" /> Loading conversation...</div>}
              {messages.map((message, index) => (
                <div key={message.id ?? `${message.role}-${index}`} className={`flex gap-2.5 sm:gap-3 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  {message.role === 'assistant' && <div className="w-8 h-8 rounded-xl bg-cyan-500/10 text-cyan-500 flex items-center justify-center shrink-0 mt-1"><Bot className="w-4 h-4" /></div>}
                  <div className={`max-w-[88%] sm:max-w-[82%] min-w-0 ${message.role === 'user' ? 'order-first' : ''}`}>
                    <div className={`rounded-2xl px-4 py-3 text-xs sm:text-sm leading-relaxed whitespace-pre-wrap break-words ${message.role === 'user' ? 'bg-blue-600 text-white rounded-tr-md ml-auto' : 'bg-white dark:bg-[#111a2a] border border-slate-200 dark:border-white/10 text-slate-700 dark:text-slate-200 rounded-tl-md'}`}>
                      {renderFormattedText(message.content)}
                    </div>
                    {message.role === 'assistant' && (
                      <div className="mt-2 space-y-2">
                        {message.citations && message.citations.length > 0 && (
                          <div className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-3 space-y-2">
                            <div className="flex items-center gap-1.5 text-[10px] uppercase tracking-wider font-mono text-cyan-600 dark:text-cyan-300"><BookOpen className="w-3.5 h-3.5" /> Local runbook references</div>
                            <div className="grid sm:grid-cols-2 gap-2">
                              {message.citations.map((citation) => <div key={citation.chunk_id} className="rounded-lg bg-white/70 dark:bg-black/10 p-2.5 text-[10px] min-w-0"><div className="flex justify-between gap-2"><span className="font-bold text-cyan-700 dark:text-cyan-300">{citation.doc_code}</span><span className="text-slate-500">Page {citation.page_number}</span></div><p className="font-medium text-slate-700 dark:text-slate-200 mt-1 truncate">{citation.document_title}</p><p className="text-slate-500 mt-1 line-clamp-2">{citation.section_title}</p></div>)}
                            </div>
                          </div>
                        )}
                        <div className="flex items-center justify-between gap-3 px-1">
                          <div className="text-[10px] text-slate-500 flex items-center gap-1.5">{message.grounded ? <><Check className="w-3 h-3 text-emerald-500" /> Runbook-grounded</> : <><Clock3 className="w-3 h-3" /> Local assistant</>}{message.strategy && <span>• {message.strategy.replace('_', ' ')}</span>}</div>
                          {message.id && message.strategy && <div className="flex items-center gap-1">
                            {message.reward !== undefined && message.reward !== null ? <span className="text-[10px] text-emerald-600 dark:text-emerald-400 px-1.5">Feedback saved</span> : <>
                              <button disabled={message.sendingFeedback} onClick={() => void sendFeedback(message.id, 'up')} title="This answer was helpful" className="p-1.5 rounded-lg text-slate-400 hover:text-emerald-500 hover:bg-emerald-500/10 disabled:opacity-50"><ThumbsUp className="w-3.5 h-3.5" /></button>
                              <button disabled={message.sendingFeedback} onClick={() => void sendFeedback(message.id, 'down')} title="This answer was not helpful" className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-500/10 disabled:opacity-50"><ThumbsDown className="w-3.5 h-3.5" /></button>
                            </>}
                          </div>}
                        </div>
                      </div>
                    )}
                  </div>
                  {message.role === 'user' && <div className="w-8 h-8 rounded-xl bg-blue-600 text-white flex items-center justify-center shrink-0 mt-1"><MessageCircle className="w-4 h-4" /></div>}
                </div>
              ))}
              {loading && <div className="flex items-center gap-2.5"><div className="w-8 h-8 rounded-xl bg-cyan-500/10 text-cyan-500 flex items-center justify-center"><Bot className="w-4 h-4" /></div><div className="rounded-2xl rounded-tl-md bg-white dark:bg-[#111a2a] border border-slate-200 dark:border-white/10 px-4 py-3 text-xs text-slate-500 flex items-center gap-2"><Loader2 className="w-3.5 h-3.5 animate-spin" /> Local runbooks search ho rahe hain...</div></div>}
              <div ref={endRef} />
            </div>

            {error && <div className="px-4 pt-3"><p className="rounded-lg bg-red-500/10 border border-red-500/20 text-red-500 text-xs p-2.5">{error}</p></div>}
            <form onSubmit={(event) => { event.preventDefault(); void sendMessage(); }} className="p-3 sm:p-4 border-t border-slate-200 dark:border-white/10 bg-white/60 dark:bg-white/[0.02]">
              <div className="flex gap-2 items-center">
                <input ref={inputRef} value={question} onChange={(event) => setQuestion(event.target.value)} disabled={loading} maxLength={1200} placeholder="Apna IT question yahan type karein..." className="glass-input flex-1 text-xs sm:text-sm min-w-0" />
                <button type="submit" disabled={loading || !question.trim()} className="btn-primary px-4 py-2.5 text-xs disabled:opacity-50"><Send className="w-4 h-4" /><span className="hidden sm:inline">Send</span></button>
              </div>
              <p className="text-[9px] text-slate-500 mt-2 px-1">Local mode • Queries and feedback stay in the project's SQLite database. Password, OTP or secret keys share na karein.</p>
            </form>
          </GlassCard>
        </div>
      </div>
    </AppShellLayout>
  );
};

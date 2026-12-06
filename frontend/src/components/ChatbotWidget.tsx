import React, { useState } from 'react';
import { Bot, MessageCircle, Minimize2, Send, ThumbsDown, ThumbsUp, X } from 'lucide-react';
import { apiFetch } from '../services/api';

type WidgetMessage = { id?: number; role: 'user' | 'assistant'; content: string; reward?: number | null; strategy?: string | null };

export const ChatbotWidget: React.FC = () => {
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState('');
  const [messages, setMessages] = useState<WidgetMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const send = async (event: React.FormEvent) => {
    event.preventDefault();
    const text = draft.trim();
    if (!text || busy) return;
    setDraft('');
    setError('');
    setMessages((current) => [...current, { role: 'user', content: text }]);
    setBusy(true);
    try {
      const result = await apiFetch<{ conversation_id: string; message_id: number; reply: string; strategy: string | null }>(
        '/api/v1/chatbot/message',
        { method: 'POST', body: JSON.stringify({ message: text, conversation_id: conversationId }) }
      );
      setConversationId(result.conversation_id);
      setMessages((current) => [...current, { id: result.message_id, role: 'assistant', content: result.reply, reward: null, strategy: result.strategy }]);
    } catch (err: any) {
      setError(err.message || 'Chatbot unavailable. Check that the local backend is running.');
    } finally {
      setBusy(false);
    }
  };

  const rate = async (id: number | undefined, rating: 'up' | 'down') => {
    if (!id) return;
    try {
      await apiFetch('/api/v1/chatbot/feedback', { method: 'POST', body: JSON.stringify({ message_id: id, rating }) });
      setMessages((current) => current.map((message) => message.id === id ? { ...message, reward: rating === 'up' ? 1 : -1 } : message));
    } catch (err: any) {
      setError(err.message || 'Could not save feedback.');
    }
  };

  return (
    <div className="fixed bottom-5 right-5 z-[70]">
      {open && (
        <section className="mb-3 w-[min(92vw,370px)] h-[min(72vh,520px)] rounded-2xl border border-cyan-500/25 bg-white dark:bg-[#0e1726] shadow-2xl shadow-black/25 overflow-hidden flex flex-col">
          <header className="flex items-center justify-between px-4 py-3 bg-gradient-to-r from-cyan-600 to-blue-600 text-white">
            <div className="flex items-center gap-2.5"><div className="w-8 h-8 rounded-xl bg-white/15 flex items-center justify-center"><Bot className="w-4 h-4" /></div><div><p className="text-sm font-bold">ResolveIQ Assistant</p><p className="text-[10px] text-white/75">Local • No API</p></div></div>
            <button onClick={() => setOpen(false)} className="p-1.5 rounded-lg hover:bg-white/15" aria-label="Close chatbot"><Minimize2 className="w-4 h-4" /></button>
          </header>
          <div className="flex-1 overflow-y-auto p-3 space-y-3 bg-slate-50 dark:bg-[#080d17]">
            {messages.length === 0 && <div className="rounded-xl bg-white dark:bg-[#111a2a] border border-slate-200 dark:border-white/10 p-3 text-xs text-slate-600 dark:text-slate-300"><p className="font-semibold mb-1">Hi! Kya help chahiye?</p>Wi-Fi, VPN, Windows, password/MFA, email issues ya ticket status ke baare mein pooch sakte hain.</div>}
            {messages.map((message, index) => <div key={message.id ?? `${message.role}-${index}`} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}><div className={`max-w-[88%] rounded-2xl px-3 py-2.5 text-xs whitespace-pre-wrap break-words ${message.role === 'user' ? 'bg-blue-600 text-white rounded-tr-sm' : 'bg-white dark:bg-[#142033] border border-slate-200 dark:border-white/10 text-slate-700 dark:text-slate-200 rounded-tl-sm'}`}>{message.content}{message.role === 'assistant' && message.id && message.strategy && <div className="flex items-center justify-end gap-2 mt-2 pt-1 border-t border-slate-200 dark:border-white/10">{message.reward !== null && message.reward !== undefined ? <span className="text-[9px] text-emerald-500">Feedback saved</span> : <><button onClick={() => void rate(message.id, 'up')} className="text-slate-400 hover:text-emerald-500" title="Helpful"><ThumbsUp className="w-3 h-3" /></button><button onClick={() => void rate(message.id, 'down')} className="text-slate-400 hover:text-red-500" title="Not helpful"><ThumbsDown className="w-3 h-3" /></button></>}</div>}</div></div>)}
            {busy && <p className="text-[11px] text-slate-500 animate-pulse">Searching local knowledge base…</p>}
          </div>
          {error && <p className="px-3 py-2 text-[10px] text-red-500 bg-red-500/5">{error}</p>}
          <form onSubmit={send} className="p-3 border-t border-slate-200 dark:border-white/10 flex gap-2"><input value={draft} onChange={(event) => setDraft(event.target.value)} placeholder="Ask ResolveIQ..." maxLength={1200} className="glass-input text-xs min-w-0 flex-1" /><button type="submit" disabled={busy || !draft.trim()} className="btn-primary p-2.5 disabled:opacity-50"><Send className="w-4 h-4" /></button></form>
        </section>
      )}
      <button onClick={() => setOpen((value) => !value)} className="ml-auto w-14 h-14 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 text-white shadow-xl shadow-blue-900/25 hover:scale-105 transition-transform flex items-center justify-center" aria-label={open ? 'Close ResolveIQ chatbot' : 'Open ResolveIQ chatbot'}>
        {open ? <X className="w-6 h-6" /> : <MessageCircle className="w-6 h-6" />}
      </button>
    </div>
  );
};

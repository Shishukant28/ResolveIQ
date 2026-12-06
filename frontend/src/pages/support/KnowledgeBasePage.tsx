import React, { useEffect, useState } from 'react';
import { BookOpen, FileText, Plus, Upload, GraduationCap, ShieldCheck, Server, Network, Search, ChevronRight } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const KnowledgeBasePage: React.FC = () => {
  const [documents, setDocuments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Upload modal state
  const [showUpload, setShowUpload] = useState(false);
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState('Network');
  const [content, setContent] = useState('');
  const [fileName, setFileName] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [levelFilter, setLevelFilter] = useState('All');

  const fetchDocs = () => {
    setLoading(true);
    apiFetch<{ items: any[] }>('/api/v1/knowledge/documents')
      .then((d) => setDocuments(d.items || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const levelFor = (code: string) => code === 'KB-101' ? 'Beginner' : ['KB-102','KB-103','KB-104'].includes(code) ? 'Beginner → Intermediate' : ['KB-105','KB-106','KB-107'].includes(code) ? 'Intermediate' : 'Advanced';
  const levelTone = (level: string) => level === 'Beginner' ? 'text-emerald-300 bg-emerald-500/10 border-emerald-500/20' : level === 'Advanced' ? 'text-violet-300 bg-violet-500/10 border-violet-500/20' : 'text-sky-300 bg-sky-500/10 border-sky-500/20';
  const filteredDocuments = documents.filter((doc) => {
    const matchesSearch = `${doc.title} ${doc.category} ${doc.doc_code}`.toLowerCase().includes(searchTerm.toLowerCase());
    const level = levelFor(doc.doc_code);
    const matchesLevel = levelFilter === 'All' || (levelFilter === 'Beginner' && level.includes('Beginner')) || (levelFilter === 'Intermediate' && level.includes('Intermediate')) || (levelFilter === 'Advanced' && level === 'Advanced');
    return matchesSearch && matchesLevel;
  });

  const handleUploadTextRunbook = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch('/api/v1/knowledge/upload', {
        method: 'POST',
        body: JSON.stringify({
          title,
          category,
          content,
          file_name: fileName.endsWith('.txt') ? fileName : `${fileName}.txt`,
        }),
      });
      setShowUpload(false);
      setTitle('');
      setContent('');
      setFileName('');
      fetchDocs();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <AppShellLayout portalScope="support">
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Knowledge Base & Runbooks</h1>
            <p className="text-xs sm:text-sm text-slate-400 mt-1">
              Practical IT support learning path and indexed operational procedures powering the local RAG Assistant.
            </p>
          </div>
          <button onClick={() => setShowUpload(!showUpload)} className="btn-primary text-xs py-2.5 px-4">
            <Plus className="w-4 h-4" /> Add Runbook Document
          </button>
        </div>

        <GlassCard className="p-5 space-y-4">
          <div className="flex items-center gap-2"><GraduationCap className="w-5 h-5 text-cyan-300" /><div><h2 className="text-sm font-bold">Support Engineer Learning Path</h2><p className="text-[11px] text-slate-400">Start with the fundamentals, practise diagnostics, then move to production operations.</p></div></div>
          <div className="grid md:grid-cols-3 gap-3">
            <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4 space-y-2"><div className="flex items-center gap-2 text-emerald-300"><BookOpen className="w-4 h-4"/><span className="text-xs font-bold uppercase tracking-wide">01 · Beginner</span></div><h3 className="text-sm font-semibold text-slate-100">IT Support Foundations</h3><p className="text-[11px] leading-relaxed text-slate-400">Ticket lifecycle, impact vs urgency, Windows basics, IP/DNS/DHCP, and safe first-response habits.</p><p className="text-[10px] text-slate-500">Suggested order: KB-101 → KB-102 → KB-103</p></div>
            <div className="rounded-xl border border-sky-500/20 bg-sky-500/5 p-4 space-y-2"><div className="flex items-center gap-2 text-sky-300"><Network className="w-4 h-4"/><span className="text-xs font-bold uppercase tracking-wide">02 · Intermediate</span></div><h3 className="text-sm font-semibold text-slate-100">Enterprise Troubleshooting</h3><p className="text-[11px] leading-relaxed text-slate-400">Identity and MFA, email flow, endpoint alerts, Linux services, logs, permissions and escalation.</p><p className="text-[10px] text-slate-500">Suggested order: KB-104 → KB-105 → KB-106 → KB-107</p></div>
            <div className="rounded-xl border border-violet-500/20 bg-violet-500/5 p-4 space-y-2"><div className="flex items-center gap-2 text-violet-300"><Server className="w-4 h-4"/><span className="text-xs font-bold uppercase tracking-wide">03 · Advanced</span></div><h3 className="text-sm font-semibold text-slate-100">Production & Major Incidents</h3><p className="text-[11px] leading-relaxed text-slate-400">Cloud/container diagnostics, controlled rollback, incident command, RCA, resilience and service improvement.</p><p className="text-[10px] text-slate-500">Suggested order: KB-108 → KB-109</p></div>
          </div>
          <div className="rounded-lg border border-amber-500/20 bg-amber-500/5 p-3 text-[11px] text-amber-100/90"><ShieldCheck className="w-3.5 h-3.5 inline mr-1.5"/>Safety rule: use read-only checks first. Production changes, account recovery, endpoint isolation and rollbacks require the organisation's approval and change/incident procedure.</div>
        </GlassCard>

        {/* Upload Modal Form */}
        {showUpload && (
          <GlassCard className="p-6 border-cyan-500/40 space-y-4">
            <h3 className="text-sm font-bold flex items-center gap-2">
              <Upload className="w-4 h-4 text-cyan-400" />
              <span>Ingest New Troubleshooting Runbook</span>
            </h3>
            <form onSubmit={handleUploadTextRunbook} className="space-y-3 text-xs">
              <div className="grid sm:grid-cols-3 gap-3">
                <div>
                  <label className="block text-slate-400 mb-1">Doc Title *</label>
                  <input
                    type="text"
                    required
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g. Cisco AnyConnect TLS 443 Fallback SOP"
                    className="glass-input text-xs"
                  />
                </div>
                <div>
                  <label className="block text-slate-400 mb-1">Target Category</label>
                  <select value={category} onChange={(e) => setCategory(e.target.value)} className="glass-input text-xs bg-slate-900">
                    <option value="Network">Network</option>
                    <option value="Hardware">Hardware</option>
                    <option value="Software">Software</option>
                    <option value="Account and Access">Account and Access</option>
                    <option value="Email and Collaboration">Email and Collaboration</option>
                    <option value="Cybersecurity">Cybersecurity</option>
                    <option value="Server and Database">Server and Database</option>
                    <option value="Peripherals">Peripherals</option>
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 mb-1">File Name (.txt)</label>
                  <input
                    type="text"
                    required
                    value={fileName}
                    onChange={(e) => setFileName(e.target.value)}
                    placeholder="KB-007_vpn_fix.txt"
                    className="glass-input text-xs"
                  />
                </div>
              </div>
              <div>
                <label className="block text-slate-400 mb-1">Runbook Markdown/Text Content *</label>
                <textarea
                  rows={4}
                  required
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  placeholder="Section 1: Diagnostic checklist...\n1. Step one..."
                  className="glass-input text-xs font-mono"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowUpload(false)} className="btn-secondary text-xs py-2 px-3">
                  Cancel
                </button>
                <button type="submit" className="btn-primary text-xs py-2 px-4">
                  Save & Index Chunks
                </button>
              </div>
            </form>
          </GlassCard>
        )}

        {/* Indexed Document Grid */}
        <div className="flex flex-col sm:flex-row gap-2 sm:items-center sm:justify-between">
          <div><h2 className="text-sm font-bold">Indexed Knowledge Documents & Runbooks</h2><p className="text-[11px] text-slate-400">{documents.length} active documents available to search and the RAG assistant.</p></div>
          <div className="flex flex-wrap gap-2"><div className="relative"><Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-500"/><input value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} placeholder="Search runbooks..." className="glass-input text-xs pl-8 py-2 w-44"/></div><select value={levelFilter} onChange={(e) => setLevelFilter(e.target.value)} className="glass-input text-xs py-2 bg-slate-900 w-auto"><option>All</option><option>Beginner</option><option>Intermediate</option><option>Advanced</option></select></div>
        </div>
        {loading ? <GlassCard className="p-8 text-center text-sm text-slate-400">Loading knowledge documents...</GlassCard> : filteredDocuments.length === 0 ? <GlassCard className="p-8 text-center text-sm text-slate-400">No runbooks match this search. Try another keyword or level.</GlassCard> : <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredDocuments.map((doc) => (
            <GlassCard key={doc.id} className="p-5 flex flex-col justify-between space-y-3">
              <div>
                <div className="flex items-center justify-between text-xs mb-2">
                  <span className="font-mono font-bold text-cyan-400 px-2 py-0.5 rounded bg-cyan-500/10 border border-cyan-500/20">
                    {doc.doc_code}
                  </span>
                  <span className={`text-[9px] px-2 py-0.5 rounded-full border ${levelTone(levelFor(doc.doc_code))}`}>{levelFor(doc.doc_code)}</span>
                </div>
                <h4 className="font-bold text-sm text-slate-100 line-clamp-2">{doc.title}</h4>
                <p className="text-[11px] text-slate-400 mt-1">Category: {doc.category}</p>
                <p className="text-[10px] text-slate-500 mt-2">{doc.file_type} • Version {doc.version}</p>
              </div>
              <div className="pt-3 border-t border-white/10 flex items-center justify-between text-[11px] text-slate-400">
                <span>{doc.chunk_count} indexed sections</span>
                <span className="font-mono">{Math.round((doc.file_size_bytes || 0) / 1024)} KB <ChevronRight className="inline w-3 h-3"/></span>
              </div>
            </GlassCard>
          ))}
        </div>}
      </div>
    </AppShellLayout>
  );
};

import { PriorityLevel, SLAStatus, TicketStatus } from '../types';

export function priorityBadgeClass(priority: PriorityLevel | string): string {
  switch (priority) {
    case 'P1':
      return 'bg-red-500/15 text-red-400 border border-red-500/30';
    case 'P2':
      return 'bg-amber-500/15 text-amber-400 border border-amber-500/30';
    case 'P3':
      return 'bg-blue-500/15 text-blue-400 border border-blue-500/30';
    default:
      return 'bg-slate-500/15 text-slate-400 border border-slate-500/30';
  }
}

export function statusBadgeClass(status: TicketStatus | string): string {
  switch (status) {
    case 'OPEN':
      return 'bg-cyan-500/15 text-cyan-400 border border-cyan-500/30';
    case 'ASSIGNED':
      return 'bg-indigo-500/15 text-indigo-400 border border-indigo-500/30';
    case 'IN_PROGRESS':
      return 'bg-amber-500/15 text-amber-400 border border-amber-500/30';
    case 'PENDING_USER':
      return 'bg-purple-500/15 text-purple-400 border border-purple-500/30';
    case 'RESOLVED':
      return 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30';
    case 'CLOSED':
      return 'bg-slate-500/15 text-slate-400 border border-slate-500/30';
    default:
      return 'bg-slate-500/15 text-slate-400 border border-slate-500/30';
  }
}

export function slaBadgeClass(sla: SLAStatus | string): string {
  switch (sla) {
    case 'BREACHED':
      return 'bg-red-500/20 text-red-400 border border-red-500/40 font-semibold';
    case 'AT_RISK':
      return 'bg-amber-500/20 text-amber-400 border border-amber-500/40 font-semibold';
    case 'MET':
      return 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40';
    default:
      return 'bg-cyan-500/15 text-cyan-400 border border-cyan-500/30';
  }
}

export function formatRemainingTime(minutes: number, slaStatus: string): string {
  if (slaStatus === 'MET') return 'SLA Met';
  if (minutes < 0 || slaStatus === 'BREACHED') {
    const over = Math.abs(minutes);
    const hrs = Math.floor(over / 60);
    return `Breached (${hrs}h ${over % 60}m ago)`;
  }
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return `${h}h ${m}m left`;
}

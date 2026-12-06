export type PortalType = 'employee' | 'technical';
export type UserRole = 'Employee' | 'Support Agent' | 'Technical Team Lead' | 'Administrator';
export type PriorityLevel = 'P1' | 'P2' | 'P3' | 'P4';
export type TicketStatus = 'OPEN' | 'ASSIGNED' | 'IN_PROGRESS' | 'PENDING_USER' | 'RESOLVED' | 'CLOSED';
export type SLAStatus = 'ON_TRACK' | 'AT_RISK' | 'BREACHED' | 'MET';

export interface UserProfile {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  portal_type: PortalType;
  department_id?: number;
  department_name?: string;
  avatar_color?: string;
}

export interface TechnicalEntities {
  devices?: string[];
  software?: string[];
  operating_systems?: string[];
  error_codes?: string[];
  network_terms?: string[];
  dates_times?: string[];
  departments?: string[];
}

export interface TicketComment {
  id: number;
  ticket_id: number;
  author_id: number;
  author_name: string;
  author_role: string;
  body: string;
  is_internal: number;
  created_at: string;
}

export interface TicketEvent {
  id: number;
  ticket_id: number;
  actor_id?: number;
  actor_name?: string;
  event_type: string;
  old_value?: string;
  new_value?: string;
  reason?: string;
  created_at: string;
}

export interface DuplicateMatch {
  match_id?: number;
  matched_ticket_id: number;
  ticket_number: string;
  subject: string;
  description?: string;
  status?: string;
  ticket_status?: string;
  priority: PriorityLevel;
  assigned_agent: string;
  similarity_score: number;
  match_status?: 'SUGGESTED' | 'LINKED' | 'MERGED' | 'IGNORED';
}

export interface RAGCitation {
  chunk_id: number;
  document_id: number;
  doc_code: string;
  document_title: string;
  file_name: string;
  category: string;
  version: string;
  page_number: number;
  section_title: string;
  excerpt: string;
  relevance_score: number;
}

export interface TicketRecord {
  id: number;
  ticket_number: string;
  subject: string;
  description: string;
  category_name: string;
  subcategory: string;
  department_name: string;
  affected_device: string;
  location: string;
  impact: 'Individual' | 'Department' | 'Organization-Wide';
  urgency: 'Low' | 'Medium' | 'High' | 'Critical';
  priority: PriorityLevel;
  status: TicketStatus;
  requester_id: number;
  requester_name: string;
  requester_email: string;
  assigned_agent_id?: number | null;
  assigned_agent_name?: string | null;
  ai_category: string;
  ai_subcategory: string;
  ai_priority: PriorityLevel;
  ai_confidence: number;
  ai_sentiment: 'Positive' | 'Neutral' | 'Negative';
  ai_sentiment_score: number;
  ai_summary: string;
  ai_entities: TechnicalEntities;
  response_due_at: string;
  resolution_due_at: string;
  first_responded_at?: string | null;
  resolved_at?: string | null;
  closed_at?: string | null;
  sla_status: SLAStatus;
  remaining_minutes: number;
  resolution_notes?: string | null;
  feedback_rating?: number | null;
  feedback_comment?: string | null;
  is_escalated: number;
  created_at: string;
  updated_at: string;
  comments?: TicketComment[];
  events?: TicketEvent[];
  duplicates?: DuplicateMatch[];
  ai_suggestions?: any[];
  ai_prediction_detail?: any;
}

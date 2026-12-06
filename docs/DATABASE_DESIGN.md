# Database Design & Entity-Relationship Specification — ResolveIQ AI

## 1. Relational Schema Overview (17 Entities)
The database (`backend/app/database/schema.sql`) enforces `PRAGMA foreign_keys = ON` and is compatible with both SQLite and PostgreSQL:

1. `roles` (`id` PK, `name` UNIQUE, `description`, `permissions_json`)
2. `departments` (`id` PK, `name` UNIQUE, `code` UNIQUE, `manager_name`, `location`)
3. `sla_policies` (`id` PK, `priority_level` UNIQUE, `name`, `response_time_minutes`, `resolution_time_minutes`, `business_hours_only`, `escalation_role`)
4. `categories` (`id` PK, `name` UNIQUE, `subcategories_json`, `default_priority`, `sla_policy_id` FK)
5. `users` (`id` PK, `email` UNIQUE, `full_name`, `password_hash`, `role_id` FK, `department_id` FK, `portal_type`, `is_active`)
6. `tickets` (`id` PK, `ticket_number` UNIQUE, `subject`, `description`, `category_id` FK, `department_id` FK, `requester_id` FK, `assigned_agent_id` FK, `priority`, `status`, `ai_category`, `ai_confidence`, `sla_policy_id` FK, `response_due_at`, `resolution_due_at`, `sla_status`)
7. `ticket_comments` (`id` PK, `ticket_id` FK, `author_id` FK, `body`, `is_internal`)
8. `ticket_events` (`id` PK, `ticket_id` FK, `actor_id` FK, `event_type`, `old_value`, `new_value`, `reason`)
9. `attachments` (`id` PK, `ticket_id` FK, `uploaded_by` FK, `file_name`, `stored_name`, `mime_type`, `file_size_bytes`)
10. `ai_predictions` (`id` PK, `ticket_id` FK, `model_name`, `predicted_category`, `category_confidence`, `predicted_priority`, `sentiment_label`, `entities_json`, `all_model_scores_json`)
11. `duplicate_matches` (`id` PK, `source_ticket_id` FK, `matched_ticket_id` FK, `similarity_score`, `status`)
12. `knowledge_documents` (`id` PK, `doc_code` UNIQUE, `title`, `category`, `version`, `file_name`, `file_type`, `chunk_count`)
13. `document_chunks` (`id` PK, `document_id` FK, `chunk_index`, `page_number`, `section_title`, `content`, `keywords_json`)
14. `ai_suggestions` (`id` PK, `ticket_id` FK, `document_id` FK, `chunk_id` FK, `suggestion_title`, `suggestion_text`, `relevance_score`)
15. `sla_events` (`id` PK, `ticket_id` FK, `sla_policy_id` FK, `event_type`, `deadline_at`, `details`)
16. `audit_logs` (`id` PK, `actor_id` FK, `actor_email`, `actor_role`, `action`, `resource_type`, `resource_id`, `details_json`)
17. `model_registry` (`id` PK, `model_name`, `version`, `task`, `accuracy`, `precision_score`, `recall_score`, `f1_score`, `is_production`)

## 2. Entity-Relationship (ER) Diagram
```
[roles] 1---* [users] *---1 [departments]
                 |
                 | (requester_id / assigned_agent_id)
                 v
[categories] 1---* [tickets] *---1 [sla_policies]
                     |
      +--------------+--------------+--------------+--------------+
      |              |              |              |              |
      v              v              v              v              v
[ticket_comments] [ticket_events] [ai_predictions] [sla_events] [duplicate_matches]
                                                                  |
[knowledge_documents] 1---* [document_chunks] 1---* [ai_suggestions]
```

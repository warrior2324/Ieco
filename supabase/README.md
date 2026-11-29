# I'ECO backend (Supabase)

Postgres schema, security and API for the client portal, the money-management (wealth) book and the website forms.
Everything is in versioned migrations; apply them in order to a fresh Supabase project.

## Migrations

| File | What it creates |
|---|---|
| `0100_foundation` | Extensions, `private` + `audit` schemas (not exposed), enums, money/currency/percentage domains |
| `0200_identity` | `profiles` (auto-created on sign-up), `organizations` (clients + Section 01 fields), `organization_members`, `staff_assignments`, `invitations` (hashed tokens), access helpers |
| `0300_mandates` | `mandates` + stage history, `mandate_sections` (01–05 ownership/progress), `shareholders` (Q5), `financing_requests` (Section 02), `lender_relationships` (03), `financing_discussions` (04), `tasks` (Waiting on you / on I'ECO), `investors` + `mandate_investor_matches`, `staff_notes` |
| `0400_documents` | `document_types` catalogue, `document_requests` (what each mandate needs), `documents` (versioned, immutable for clients), private `client-documents` storage bucket + policies |
| `0500_wealth` | `instruments`, `instrument_prices`, `fx_rates`, `portfolios`, append-only `portfolio_transactions` ledger, `portfolio_valuations`, views `portfolio_positions` and `portfolio_cash_balances` |
| `0600_intake_activity_audit` | `leads`, `eligibility_checks`, `newsletter_subscribers`, client-visible `activity_events` feed, immutable `audit.log` on every core table |
| `0700_row_level_security` | RLS on every table + guard triggers on fields clients must not change |
| `0800_api_functions` | RPCs listed below |

## Access model

- **Clients** see only organisations they are an active member of. Roles: `owner`, `admin` (edit all sections, invite, submit), `contributor` (edit only sections assigned to them), `viewer` (read only).
- **Staff** (`profiles.staff_role` set by an administrator) see only organisations where they are the relationship manager or listed in `staff_assignments`; `admin` staff see everything.
- After **Submit profile**, the mandate moves to `ieco_review` and clients can no longer edit sections 02–05.
- **Anon** (public website) has no table access at all; forms call `submit_lead`, `submit_eligibility_check`, `subscribe_newsletter`.
- Files live in the private `client-documents` bucket at `{organization_id}/{mandate_id|general}/{uuid}-{filename}` and are served via signed URLs only. Clients can upload but never delete.
- The transaction ledger is append-only — corrections are reversing entries (`reverses_id`).

## RPCs (`supabase.rpc(name, args)`)

| Function | Who | Purpose |
|---|---|---|
| `submit_lead` · `submit_eligibility_check` · `subscribe_newsletter` | anyone | Website forms (rate-limited per email) |
| `touch_last_seen()` | signed in | Returns previous visit time for "Since your last visit" |
| `staff_onboard_client(legal_name, owner_email, …)` | staff | Creates org + mandate + document requests + owner invitation; returns the raw token to email |
| `create_invitation(org, email, role, title, sections, mandate)` | org admin / staff | "Invite a colleague to a section" |
| `accept_invitation(token)` | invitee | Joins the org and takes ownership of the invited sections (email must match) |
| `get_mandate_dashboard(mandate)` | members / staff | Whole dashboard in one call: stage, RM, section progress, tasks, team, activity |
| `section_progress(mandate)` | members / staff | "4 of 6", "2 of 7", "1 of 3" counters |
| `complete_task(task)` | members / staff | Close a "Waiting on you" item |
| `submit_mandate(mandate)` | org admin / staff | "Submit profile to I'ECO" |
| `staff_set_mandate_stage(mandate, stage, note)` | staff | Move along the 5-stage timeline |
| `get_portfolio_summary(portfolio)` | members / staff | NAV, valued positions, cash, allocation |
| `get_audit_log(table, record, limit)` | admin / compliance staff | Read the audit trail |

## Testing locally

`tests/run_local.sh` builds a throwaway Postgres 16 database with a minimal Supabase shim (`tests/local_shim.sql`),
applies every migration and runs `tests/rls_scenarios.sql` — 21 scenarios covering cross-client isolation,
section permissions, invitation theft, submission locking, anon access, storage paths and the wealth ledger.

## Email & sign-in (live configuration)

- Sign-in is a one-time code (plus a "sign in directly" link) sent by Supabase Auth. Templates "Magic link or OTP" and "Confirm sign up" use `templates/magic-link.html`.
- Sender: custom SMTP via Google Workspace (`smtp.gmail.com:465`, from `alex@iecoinfo.com`, name "I'ECO Client Portal") using a Google app password. Messages sent to the sender's own mailbox land in Gmail's Sent folder only.
- To send from a dedicated address via Resend instead, the iecoinfo.com DNS (hosted at Wix) needs Resend's `resend._domainkey` TXT and `send` MX/TXT records.
- Site URL / redirect allow-list: `https://ieco-delta.vercel.app` and `https://ieco-delta.vercel.app/**`.
- Staff link a client email to an organisation in advance with `pre_authorized_members`; access is granted automatically at first sign-in.

## Still to wire up

- Auth: enable Email OTP (magic link + 6-digit code, 15-minute expiry) and Azure (Microsoft 365) in the Supabase dashboard; set Site URL to the Vercel domain.
- An Edge Function to email invitation tokens and notify RMs of new leads.
- The front-end: replace the demo state in `portal/*.html` and the `connect.html` form with `supabase-js` calls to the functions above.

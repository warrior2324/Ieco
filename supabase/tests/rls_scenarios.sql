\set ON_ERROR_STOP 0
\set QUIET 1
insert into auth.users (id,email,raw_user_meta_data) values
 ('00000000-0000-0000-0000-0000000000a1','rm@iecoinfo.com','{"first_name":"Rita","last_name":"Manager"}'),
 ('00000000-0000-0000-0000-0000000000c1','cfo@bank.uz','{"first_name":"Cara","last_name":"Finance"}'),
 ('00000000-0000-0000-0000-0000000000c2','treasury@bank.uz','{}'),
 ('00000000-0000-0000-0000-0000000000f1','evil@other.com','{}');
update public.profiles set staff_role='relationship_manager' where email='rm@iecoinfo.com';
create temp table ctx(k text primary key, v text); grant all on ctx to authenticated, anon;

-- RM onboards client
set role authenticated; set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000a1';
insert into ctx select 'onb', public.staff_onboard_client('Test Bank JSC','cfo@bank.uz')::text;
\echo [1] RM onboarded client:
select (v::jsonb)->>'organization_id' is not null as ok from ctx where k='onb';

-- Client owner accepts
set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000c1';
\echo [2] CFO accepts invite, sees 1 org, 1 mandate, 5 sections:
select public.accept_invitation((select (v::jsonb)->>'invitation_token' from ctx where k='onb')) is not null as accepted;
select (select count(*) from organizations) orgs, (select count(*) from mandates) mandates, (select count(*) from mandate_sections) sections;
\echo [3] CFO edits section 01 (expect 1):
update organizations set country_of_incorporation='UZ', institution_type='commercial_bank';
select count(*) from organizations where country_of_incorporation='UZ';
\echo [4] CFO tries to change kyc_status (expect ERROR):
update organizations set kyc_status='approved';
\echo [5] CFO tries to make self staff (expect ERROR):
update profiles set staff_role='admin' where id=auth.uid();
\echo [6] CFO invites treasury to 03,04:
insert into ctx select 'inv2', public.create_invitation((select id from organizations), 'treasury@bank.uz','contributor','Treasury', array['03','04'], (select id from mandates))::text;
select count(*) as invites_visible from invitations;

-- outsider
set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000f1';
\echo [7] Outsider sees nothing (expect 0 0 0) and cannot steal invite (expect ERROR):
select (select count(*) from organizations), (select count(*) from mandates), (select count(*) from profiles where email<>'evil@other.com');
select public.accept_invitation((select (v::jsonb)->>'invitation_token' from ctx where k='inv2'));

-- treasury
set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000c2';
\echo [8] Treasury accepts; adds lender (03 ok); tries 02 (expect UPDATE 0 rows):
select public.accept_invitation((select (v::jsonb)->>'invitation_token' from ctx where k='inv2')) is not null;
insert into lender_relationships (mandate_id, lender_name, instrument_type, outstanding_usd) select id,'FMO','senior_loan',5000000 from mandates;
select count(*) as lenders from lender_relationships;
\set QUIET 0
update financing_requests set amount=1000000;
\set QUIET 1
\echo [9] Treasury cannot submit (expect ERROR):
select public.submit_mandate((select id from mandates));

-- CFO uploads document + dashboard + submit
set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000c1';
\echo [10] CFO uploads deck (storage + row):
insert into storage.objects (bucket_id,name) select 'client-documents', o.id||'/'||m.id||'/x-deck.pdf' from organizations o, mandates m;
insert into documents (organization_id, mandate_id, document_type, storage_path, file_name, mime_type, size_bytes)
  select o.id, m.id, 'investor_deck', o.id||'/'||m.id||'/x-deck.pdf','deck.pdf','application/pdf',1000 from organizations o, mandates m;
select count(*) docs from documents;
\echo [11] CFO cannot upload into another org folder (expect ERROR):
insert into storage.objects (bucket_id,name) values ('client-documents','11111111-1111-1111-1111-111111111111/a.pdf');
\echo [12] Dashboard sections:
select jsonb_path_query_array(public.get_mandate_dashboard((select id from mandates)), '$.sections[*] ? (@.section != "x")') ->> 0 is not null as ok;
select section, answered, total, assignee_id is not null as assigned from public.section_progress((select id from mandates));
select jsonb_array_length(public.get_mandate_dashboard((select id from mandates))->'recent_activity') as activity_items,
       jsonb_array_length(public.get_mandate_dashboard((select id from mandates))->'team') as team;
\echo [13] CFO submits; then edits locked (expect stage ieco_review, then ERROR on lender insert):
select public.submit_mandate((select id from mandates));
select stage from mandates;
insert into lender_relationships (mandate_id, lender_name) select id,'Late' from mandates;

-- anon website
reset request.jwt.claim.sub; set role anon;
\echo [14] Anon submits lead (ok) and cannot read leads (expect ERROR):
select public.submit_lead('financial_institution','A','B','C','a@b.co','hi','/connect.html') is not null as lead_ok;
select count(*) from leads;
\echo [15] Anon cannot call staff function (expect ERROR):
select public.staff_onboard_client('X','x@y.z');

-- wealth
set role authenticated; set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000a1';
insert into instruments (id,isin,name,asset_class,currency) values ('22222222-2222-2222-2222-222222222222','US0378331005','Apple Inc','equity','USD');
insert into instrument_prices values ('22222222-2222-2222-2222-222222222222','2026-11-27',230,'USD');
insert into portfolios (id, organization_id, name) select '33333333-3333-3333-3333-333333333333', id, 'Treasury reserve' from organizations;
insert into portfolio_transactions (portfolio_id,type,trade_date,gross_amount,currency) values ('33333333-3333-3333-3333-333333333333','deposit','2026-11-01',100000,'USD');
insert into portfolio_transactions (portfolio_id,type,instrument_id,trade_date,quantity,price,gross_amount,fees,currency) values ('33333333-3333-3333-3333-333333333333','buy','22222222-2222-2222-2222-222222222222','2026-11-02',100,200,-20000,10,'USD');
\echo [16] RM cannot edit ledger (expect ERROR):
update portfolio_transactions set gross_amount=0;
\echo [17] RM cannot read audit log (expect ERROR):
select public.get_audit_log();
set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000c1';
\echo [18] CFO portfolio summary (market value 23000, cash 79990):
select s->'positions'->0->>'market_value' mv, s->'cash'->0->>'balance' cash from (select public.get_portfolio_summary('33333333-3333-3333-3333-333333333333') s) x;
\echo [19] CFO cannot post a transaction (expect ERROR):
insert into portfolio_transactions (portfolio_id,type,trade_date,gross_amount,currency) values ('33333333-3333-3333-3333-333333333333','deposit','2026-11-01',1,'USD');
set request.jwt.claim.sub='00000000-0000-0000-0000-0000000000f1';
\echo [20] Outsider cannot read portfolio (expect ERROR):
select public.get_portfolio_summary('33333333-3333-3333-3333-333333333333');
reset role;
\echo [21] Audit rows captured:
select count(*) > 10 as audited from audit.log;

-- The website's forms go through the submit-enquiry edge function, which uses the service role.
-- Nobody else needs to call these three functions directly, so close them to the public roles.
revoke execute on function public.submit_lead(public.lead_persona, text, text, text, text, text, text, text, jsonb, text, text) from public, anon, authenticated;
revoke execute on function public.submit_eligibility_check(jsonb, text, text) from public, anon, authenticated;
revoke execute on function public.subscribe_newsletter(text, text, text[]) from public, anon, authenticated;
grant execute on function public.submit_lead(public.lead_persona, text, text, text, text, text, text, text, jsonb, text, text) to service_role;
grant execute on function public.submit_eligibility_check(jsonb, text, text) to service_role;
grant execute on function public.subscribe_newsletter(text, text, text[]) to service_role;

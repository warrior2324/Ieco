// I'ECO · submit-enquiry
// Receives the homepage eligibility check, validates it, stores it (leads + eligibility_checks)
// and emails the details to the I'ECO team. Public endpoint: protected by an origin allow-list,
// strict validation against fixed option lists, a honeypot field and the per-email rate limit
// enforced inside public.submit_lead().
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.49.4";
import nodemailer from "npm:nodemailer@6.9.16";

export const INSTITUTION_TYPES = [
  "Commercial bank", "Development bank", "Microfinance institution (MFI)", "Non-bank financial institution (NBFI)",
  "Leasing company", "Factoring company", "Credit union / cooperative bank", "Islamic bank",
  "Investment bank / broker-dealer", "Insurance / reinsurance company", "Asset manager / fund", "Pension fund",
  "Sovereign or state-owned entity", "Corporate (non-financial)", "Other",
];
export const INSTRUMENTS = [
  "Senior loan", "Subordinated debt / Tier 2 capital", "Trade finance line", "Guarantee facility", "Syndicated loan",
  "Bond / note issuance", "Green, social or sustainability-linked financing", "Islamic finance (sukuk, murabaha)",
  "Structured and project finance", "Mezzanine / hybrid capital", "Equity / quasi-equity", "M&A advisory",
  "Restructuring / refinancing", "Other",
];
export const ASSET_BANDS = ["Under $500M", "$500M – $5B", "Over $5B", "Not sure"];
export const AMOUNT_BANDS = ["Under $10M", "$10M – $25M", "$25M – $50M", "$50M – $100M", "Over $100M", "To be determined"];

const ALLOWED_ORIGIN = /^(https:\/\/ieco-delta(-[a-z0-9-]+)?\.vercel\.app|https:\/\/(www\.)?iecoinfo\.com|http:\/\/localhost(:\d+)?|http:\/\/127\.0\.0\.1(:\d+)?)$/;
const NOTIFY_TO = Deno.env.get("NOTIFY_TO") ?? "service@iecoinfo.com";
const SMTP_USER = Deno.env.get("SMTP_USER") ?? "alex@iecoinfo.com";
const SMTP_PASS = Deno.env.get("SMTP_PASS") ?? "";
const SMTP_HOST = Deno.env.get("SMTP_HOST") ?? "smtp.gmail.com";
const SMTP_PORT = Number(Deno.env.get("SMTP_PORT") ?? "465");

function cors(origin: string | null) {
  const ok = origin && ALLOWED_ORIGIN.test(origin);
  return {
    "Access-Control-Allow-Origin": ok ? origin! : "https://ieco-delta.vercel.app",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type, apikey, authorization, x-client-info",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}
const json = (body: unknown, status: number, headers: Record<string, string>) =>
  new Response(JSON.stringify(body), { status, headers: { ...headers, "Content-Type": "application/json" } });
const esc = (v: unknown) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
const clean = (v: unknown, max: number) => (typeof v === "string" ? v.replace(/[\u0000-\u001f\u007f]/g, " ").trim().slice(0, max) : "");

function fitFor(band: string): "strong" | "possible" | "review" {
  if (band === "$500M – $5B") return "strong";
  if (band === "Under $500M" || band === "Over $5B") return "possible";
  return "review";
}

Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const headers = cors(origin);
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405, headers);
  if (!origin || !ALLOWED_ORIGIN.test(origin)) return json({ error: "Origin not allowed" }, 403, headers);

  let b: Record<string, unknown>;
  try { b = await req.json(); } catch { return json({ error: "Invalid request" }, 400, headers); }

  // Bots fill every field; people never see this one.
  if (clean(b.website, 200)) return json({ ok: true }, 200, headers);

  const f = {
    first_name: clean(b.first_name, 100),
    last_name: clean(b.last_name, 100),
    job_title: clean(b.job_title, 150),
    company: clean(b.company, 300),
    email: clean(b.email, 254).toLowerCase(),
    phone: clean(b.phone, 40),
    country: clean(b.country, 2).toUpperCase(),
    institution_type: clean(b.institution_type, 120),
    assets: clean(b.assets, 60),
    instruments: Array.isArray(b.instruments) ? [...new Set(b.instruments.map((x) => clean(x, 80)))] : [],
    amount: clean(b.amount, 60),
    message: clean(b.message, 3000),
    locale: b.locale === "ru" ? "ru" : "en",
    source: clean(b.source, 300) || "/",
    consent: b.consent === true,
  };

  const errors: string[] = [];
  if (!f.first_name) errors.push("first_name");
  if (!f.last_name) errors.push("last_name");
  if (!f.company) errors.push("company");
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(f.email)) errors.push("email");
  if (!/^[A-Z]{2}$/.test(f.country)) errors.push("country");
  if (!INSTITUTION_TYPES.includes(f.institution_type)) errors.push("institution_type");
  if (!ASSET_BANDS.includes(f.assets)) errors.push("assets");
  if (!f.instruments.length || f.instruments.some((x) => !INSTRUMENTS.includes(x))) errors.push("instruments");
  if (f.amount && !AMOUNT_BANDS.includes(f.amount)) errors.push("amount");
  if (!f.consent) errors.push("consent");
  if (errors.length) return json({ error: "Please complete the highlighted fields.", fields: errors }, 422, headers);

  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
  const fit = fitFor(f.assets);

  // 1. Store (submit_lead applies the per-email rate limit).
  const { data: leadId, error: leadErr } = await sb.rpc("submit_lead", {
    p_persona: "financial_institution", p_first_name: f.first_name, p_last_name: f.last_name, p_company_name: f.company,
    p_email: f.email, p_message: f.message || null, p_source_page: f.source, p_locale: f.locale, p_utm: {},
    p_phone: f.phone || null, p_country: f.country,
  });
  if (leadErr) {
    const limited = /too many/i.test(leadErr.message);
    console.error("submit_lead failed", leadErr.message);
    return json({ error: limited ? "We have already received several requests from this email. Our team will be in touch." : "We could not save your request. Please try again or email service@iecoinfo.com." }, limited ? 429 : 500, headers);
  }
  await sb.from("leads").update({
    job_title: f.job_title || null, institution_type: f.institution_type, total_assets_band: f.assets,
    instruments: f.instruments, amount_band: f.amount || null, fit,
  }).eq("id", leadId);
  await sb.from("eligibility_checks").insert({
    lead_id: leadId, email: f.email, locale: f.locale,
    answers: { country: f.country, institution_type: f.institution_type, total_assets: f.assets, instruments: f.instruments, amount: f.amount || null },
    outcome: fit === "strong" ? "eligible" : "review",
  });

  // 2. Notify the team.
  const countryName = (() => { try { return new Intl.DisplayNames(["en"], { type: "region" }).of(f.country) ?? f.country; } catch { return f.country; } })();
  const fitLabel = { strong: "Strong fit (core range)", possible: "Possible fit (case by case)", review: "To be reviewed" }[fit];
  const rows: [string, string][] = [
    ["Name", `${f.first_name} ${f.last_name}`], ["Job title", f.job_title || "—"], ["Institution", f.company],
    ["Email", f.email], ["Phone", f.phone || "—"], ["Country of incorporation", countryName],
    ["Type of institution", f.institution_type], ["Total assets (USD)", f.assets], ["Instruments of interest", f.instruments.join(", ")],
    ["Financing sought", f.amount || "—"], ["Initial assessment", fitLabel], ["Message", f.message || "—"],
    ["Page / language", `${f.source} · ${f.locale.toUpperCase()}`], ["Reference", String(leadId)],
  ];
  const html = `<div style="font-family:Arial,Helvetica,sans-serif;color:#1E2B20;max-width:640px">
<div style="background:#001501;color:#fff;padding:20px 24px"><div style="font-size:22px;letter-spacing:1px">I'ECO</div><div style="font-size:12px;letter-spacing:3px;text-transform:uppercase;color:#20CE88;margin-top:4px">New eligibility enquiry</div></div>
<table cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;border:1px solid #D9DED8;border-top:0">
${rows.map(([k, v]) => `<tr><td style="padding:10px 14px;border-top:1px solid #ECEFEB;width:190px;color:#46544A;font-size:13px;vertical-align:top">${esc(k)}</td><td style="padding:10px 14px;border-top:1px solid #ECEFEB;font-size:14px;white-space:pre-wrap">${esc(v)}</td></tr>`).join("")}
</table><p style="font-size:12px;color:#6B786E">Reply to this email to answer ${esc(f.first_name)} directly. Stored in Supabase → leads.</p></div>`;
  const text = rows.map(([k, v]) => `${k}: ${v}`).join("\n");

  let notified = false;
  if (SMTP_PASS) {
    try {
      const transport = nodemailer.createTransport({ host: SMTP_HOST, port: SMTP_PORT, secure: SMTP_PORT === 465, auth: { user: SMTP_USER, pass: SMTP_PASS } });
      await transport.sendMail({
        from: `"I'ECO Website" <${SMTP_USER}>`, to: NOTIFY_TO, replyTo: `"${f.first_name} ${f.last_name}" <${f.email}>`,
        subject: `New enquiry: ${f.company} (${countryName}) · ${fitLabel}`, text, html,
      });
      notified = true;
      await sb.from("leads").update({ notified_at: new Date().toISOString(), notify_error: null }).eq("id", leadId);
    } catch (e) {
      console.error("notify failed", (e as Error).message);
      await sb.from("leads").update({ notify_error: String((e as Error).message).slice(0, 500) }).eq("id", leadId);
    }
  } else {
    await sb.from("leads").update({ notify_error: "SMTP_PASS secret not set" }).eq("id", leadId);
  }

  return json({ ok: true, reference: String(leadId).slice(0, 8).toUpperCase(), fit, notified }, 200, headers);
});

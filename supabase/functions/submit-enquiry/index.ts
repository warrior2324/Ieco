// I'ECO · submit-enquiry
// Public endpoint for the website's three forms:
//   kind "eligibility" (default): the homepage eligibility check → leads + eligibility_checks
//   kind "message": the contact sheet → leads
//   kind "booking": an introductory call in a free 30-minute slot → leads + call_bookings
//   GET ?slots=1: the free slots for the next ten UK business days (no personal data)
// Protected by an origin allow-list, strict validation against fixed option lists, a honeypot
// field and the per-email rate limit enforced inside public.submit_lead(). Emails the team (and
// confirms a booking to the client) when the SMTP_PASS secret is set.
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
export const ASSET_BANDS = ["Under $500M", "$500M to $5B", "Over $5B", "Not sure", "$500M – $5B"];
export const AMOUNT_BANDS = ["Under $10M", "$10M to $25M", "$25M to $50M", "$50M to $100M", "Over $100M", "To be determined",
  "$10M – $25M", "$25M – $50M", "$50M – $100M"];
const PERSONAS: Record<string, string> = {
  financial_institution: "Bank or financial institution", lender_investor: "Lender or investor",
  existing_client: "Existing client", corporate_client: "Company seeking advice or capital",
  seed_investor: "Prospective seed partner", subscriber: "Insight subscriber", other: "Other",
};

// ---- call slots: Monday to Friday, 09:00 to 17:00 UK time, 30 minutes, the next ten business days ----
const TZ = "Europe/London";
const SLOT_MIN = 30, DAY_START = 9 * 60, DAY_END = 17 * 60, BUSINESS_DAYS = 10;
const BANK_HOLIDAYS = new Set(["2026-12-25", "2026-12-28", "2027-01-01", "2027-03-26", "2027-03-29", "2027-05-03",
  "2027-05-31", "2027-08-30", "2027-12-27", "2027-12-28", "2028-01-03"]);
function londonOffsetMin(d: Date): number {
  const part = new Intl.DateTimeFormat("en-GB", { timeZone: TZ, timeZoneName: "shortOffset" }).formatToParts(d)
    .find((p) => p.type === "timeZoneName")?.value ?? "GMT";
  const m = part.match(/GMT([+-]\d+)?(?::(\d+))?/);
  return m && m[1] ? Number(m[1]) * 60 + (m[2] ? Number(m[2]) : 0) * Math.sign(Number(m[1])) : 0;
}
function londonYmd(d: Date): string {
  return new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(d);
}
function allSlots(now = new Date()): string[] {
  const out: string[] = [];
  const earliest = now.getTime() + 18 * 3600_000; // at least 18 hours' notice
  let day = new Date(now.getTime() + 24 * 3600_000), days = 0, guard = 0;
  while (days < BUSINESS_DAYS && guard++ < 40) {
    const ymd = londonYmd(day);
    const [y, mo, da] = ymd.split("-").map(Number);
    const dow = new Date(Date.UTC(y, mo - 1, da)).getUTCDay();
    if (dow !== 0 && dow !== 6 && !BANK_HOLIDAYS.has(ymd)) {
      days++;
      for (let t = DAY_START; t < DAY_END; t += SLOT_MIN) {
        const guess = new Date(Date.UTC(y, mo - 1, da, Math.floor(t / 60), t % 60));
        const utc = new Date(guess.getTime() - londonOffsetMin(guess) * 60_000);
        if (utc.getTime() >= earliest) out.push(utc.toISOString());
      }
    }
    day = new Date(day.getTime() + 24 * 3600_000);
  }
  return out;
}
async function freeSlots(sb: ReturnType<typeof createClient>): Promise<string[]> {
  const slots = allSlots();
  if (!slots.length) return [];
  const { data } = await sb.from("call_bookings").select("slot_start").neq("status", "cancelled")
    .gte("slot_start", slots[0]).lte("slot_start", slots[slots.length - 1]);
  const taken = new Set((data ?? []).map((r: { slot_start: string }) => new Date(r.slot_start).toISOString()));
  return slots.filter((x) => !taken.has(x));
}
const fmtSlot = (iso: string, locale = "en") => new Intl.DateTimeFormat(locale === "ru" ? "ru-RU" : "en-GB",
  { timeZone: TZ, weekday: "long", day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" }).format(new Date(iso)) + (locale === "ru" ? " (время Лондона)" : " (UK time)");
function ics(iso: string, name: string, email: string, uid: string): string {
  const s = new Date(iso), e = new Date(s.getTime() + SLOT_MIN * 60_000);
  const z = (d: Date) => d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//I'ECO Holdings//Website//EN", "METHOD:REQUEST", "BEGIN:VEVENT",
    `UID:${uid}@iecoinfo.com`, `DTSTAMP:${z(new Date())}`, `DTSTART:${z(s)}`, `DTEND:${z(e)}`,
    "SUMMARY:Introductory call with I'ECO", "DESCRIPTION:Introductory call with an I'ECO relationship manager. Dial-in details will follow.",
    `ORGANIZER;CN=I'ECO Holdings:mailto:${NOTIFY_TO}`, `ATTENDEE;CN=${name.replace(/[,;:]/g, " ")};RSVP=TRUE:mailto:${email}`,
    "END:VEVENT", "END:VCALENDAR"].join("\r\n");
}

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
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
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
  if (band === "$500M to $5B" || band === "$500M – $5B") return "strong";
  if (band === "Under $500M" || band === "Over $5B") return "possible";
  return "review";
}

Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const headers = cors(origin);
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers });
  if (!origin || !ALLOWED_ORIGIN.test(origin)) return json({ error: "Origin not allowed" }, 403, headers);
  const sbAdmin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
  if (req.method === "GET") {
    if (new URL(req.url).searchParams.get("slots") !== "1") return json({ error: "Not found" }, 404, headers);
    return json({ tz: TZ, minutes: SLOT_MIN, slots: await freeSlots(sbAdmin) }, 200, { ...headers, "Cache-Control": "no-store" });
  }
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405, headers);

  let b: Record<string, unknown>;
  try { b = await req.json(); } catch { return json({ error: "Invalid request" }, 400, headers); }

  // Bots fill every field; people never see this one.
  if (clean(b.website, 200)) return json({ ok: true }, 200, headers);
  if (b.kind === "message" || b.kind === "booking") return contact(b, headers, sbAdmin);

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
    ["Name", `${f.first_name} ${f.last_name}`], ["Job title", f.job_title || "Not given"], ["Institution", f.company],
    ["Email", f.email], ["Phone", f.phone || "Not given"], ["Country of incorporation", countryName],
    ["Type of institution", f.institution_type], ["Total assets (USD)", f.assets], ["Instruments of interest", f.instruments.join(", ")],
    ["Financing sought", f.amount || "Not given"], ["Initial assessment", fitLabel], ["Message", f.message || "Not given"],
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

// ---- contact sheet: a message, or an introductory call in a free slot ----
async function contact(b: Record<string, unknown>, headers: Record<string, string>, sb: ReturnType<typeof createClient>) {
  const booking = b.kind === "booking";
  const f = {
    first_name: clean(b.first_name, 100), last_name: clean(b.last_name, 100), company: clean(b.company, 300),
    email: clean(b.email, 254).toLowerCase(), phone: clean(b.phone, 40),
    persona: Object.keys(PERSONAS).includes(String(b.persona)) ? String(b.persona) : "",
    message: clean(b.message, 3000), slot: clean(b.slot, 40),
    locale: b.locale === "ru" ? "ru" : "en", source: clean(b.source, 300) || "/", consent: b.consent === true,
  };
  // Connect page: up to eight short answers chosen from the audience's own lists.
  const details: [string, string][] = (b.details && typeof b.details === "object" && !Array.isArray(b.details))
    ? Object.entries(b.details as Record<string, unknown>).slice(0, 8).map(([k, v]) => [clean(k, 80), clean(v, 120)] as [string, string]).filter(([k, v]) => k && v)
    : [];
  const errors: string[] = [];
  if (!f.first_name) errors.push("first_name");
  if (!f.last_name) errors.push("last_name");
  if (!f.company) errors.push("company");
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(f.email)) errors.push("email");
  if (!f.persona) errors.push("persona");
  if (!booking && f.persona !== "subscriber" && f.message.length < 2) errors.push("message");
  if (f.persona === "subscriber" && !f.message) f.message = "Please add me to the I'ECO Insight mailing list.";
  if (booking) {
    const iso = (() => { try { return new Date(f.slot).toISOString(); } catch { return ""; } })();
    if (!iso || !allSlots().includes(iso)) errors.push("slot"); else f.slot = iso;
  }
  if (!f.consent) errors.push("consent");
  if (errors.length) return json({ error: f.locale === "ru" ? "Пожалуйста, заполните отмеченные поля." : "Please complete the highlighted fields.", fields: errors }, 422, headers);

  const { data: leadId, error: leadErr } = await sb.rpc("submit_lead", {
    p_persona: f.persona, p_first_name: f.first_name, p_last_name: f.last_name, p_company_name: f.company,
    p_email: f.email, p_message: (booking ? `Introductory call requested for ${fmtSlot(f.slot)}.` + (f.message ? `\n\n${f.message}` : "") : f.message)
      + (details.length ? "\n\n" + details.map(([k, v]) => `${k}: ${v}`).join("\n") : ""),
    p_source_page: f.source, p_locale: f.locale, p_utm: {}, p_phone: f.phone || null, p_country: null,
  });
  if (leadErr) {
    const limited = /too many/i.test(leadErr.message);
    console.error("submit_lead failed", leadErr.message);
    return json({ error: limited ? "We have already received several requests from this email. Our team will be in touch." : "We could not save your request. Please try again or email service@iecoinfo.com." }, limited ? 429 : 500, headers);
  }
  const name = `${f.first_name} ${f.last_name}`;
  let bookingId = "";
  if (booking) {
    const { data, error } = await sb.from("call_bookings").insert({
      lead_id: leadId, slot_start: f.slot, name, email: f.email, company: f.company, phone: f.phone || null,
      topic: f.message || null, locale: f.locale,
    }).select("id").single();
    if (error) {
      const taken = /duplicate|unique/i.test(error.message);
      console.error("booking failed", error.message);
      return json({ error: taken ? (f.locale === "ru" ? "Это время только что заняли. Пожалуйста, выберите другое." : "That time has just been taken. Please choose another.") : "We could not book that time. Please try again or email service@iecoinfo.com.", fields: taken ? ["slot"] : [] }, taken ? 409 : 500, headers);
    }
    bookingId = data.id;
  }

  const when = booking ? fmtSlot(f.slot) : "";
  const rows: [string, string][] = [["Name", name], ["Organisation", f.company], ["Email", f.email], ["Phone", f.phone || "Not given"],
    ["I am", PERSONAS[f.persona]], ...(booking ? [["Call booked", when] as [string, string]] : []),
    ...details, [booking ? "Topic" : "Message", f.message || "Not given"], ["Page / language", `${f.source} · ${f.locale.toUpperCase()}`], ["Reference", String(leadId)]];
  const table = (title: string) => `<div style="font-family:Arial,Helvetica,sans-serif;color:#1E2B20;max-width:640px">
<div style="background:#001501;color:#fff;padding:20px 24px"><div style="font-size:22px;letter-spacing:1px">I'ECO</div><div style="font-size:12px;letter-spacing:3px;text-transform:uppercase;color:#20CE88;margin-top:4px">${esc(title)}</div></div>
<table cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;border:1px solid #D9DED8;border-top:0">
${rows.map(([k, v]) => `<tr><td style="padding:10px 14px;border-top:1px solid #ECEFEB;width:190px;color:#46544A;font-size:13px;vertical-align:top">${esc(k)}</td><td style="padding:10px 14px;border-top:1px solid #ECEFEB;font-size:14px;white-space:pre-wrap">${esc(v)}</td></tr>`).join("")}
</table><p style="font-size:12px;color:#6B786E">Reply to this email to answer ${esc(f.first_name)} directly.</p></div>`;

  let notified = false, notifyError = "SMTP_PASS secret not set";
  if (SMTP_PASS) {
    try {
      const transport = nodemailer.createTransport({ host: SMTP_HOST, port: SMTP_PORT, secure: SMTP_PORT === 465, auth: { user: SMTP_USER, pass: SMTP_PASS } });
      await transport.sendMail({
        from: `"I'ECO Website" <${SMTP_USER}>`, to: NOTIFY_TO, replyTo: `"${name}" <${f.email}>`,
        subject: booking ? `Call booked: ${f.company} · ${when}` : `New message: ${f.company} (${name})`,
        text: rows.map(([k, v]) => `${k}: ${v}`).join("\n"), html: table(booking ? "Introductory call booked" : "New message from the website"),
        ...(booking ? { icalEvent: { method: "REQUEST", content: ics(f.slot, name, f.email, bookingId) } } : {}),
      });
      if (booking) {
        const ru = f.locale === "ru", whenL = fmtSlot(f.slot, f.locale);
        await transport.sendMail({
          from: `"I'ECO Holdings" <${SMTP_USER}>`, to: `"${name}" <${f.email}>`, replyTo: NOTIFY_TO,
          subject: ru ? `Звонок с I'ECO: ${whenL}` : `Your call with I'ECO: ${whenL}`,
          text: ru ? `Здравствуйте, ${f.first_name}!\n\nВаш вводный звонок с I'ECO запланирован на ${whenL}. Менеджер пришлет детали подключения.\n\nI'ECO Holdings · 100 Bishopsgate, London EC2N 4AG`
                   : `Dear ${f.first_name},\n\nYour introductory call with I'ECO is booked for ${whenL}. A relationship manager will send the dial-in details.\n\nIf you need to change the time, simply reply to this email.\n\nI'ECO Holdings · 100 Bishopsgate, London EC2N 4AG`,
          icalEvent: { method: "REQUEST", content: ics(f.slot, name, f.email, bookingId) },
        });
      }
      notified = true; notifyError = "";
    } catch (e) { notifyError = String((e as Error).message).slice(0, 500); console.error("notify failed", notifyError); }
  }
  await sb.from("leads").update(notified ? { notified_at: new Date().toISOString(), notify_error: null } : { notify_error: notifyError }).eq("id", leadId);
  if (bookingId) await sb.from("call_bookings").update(notified ? { notified_at: new Date().toISOString() } : { notify_error: notifyError }).eq("id", bookingId);
  return json({ ok: true, reference: String(leadId).slice(0, 8).toUpperCase(), slot: booking ? f.slot : null, notified }, 200, headers);
}

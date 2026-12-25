// I'ECO · submit-enquiry
// Public endpoint for the website's three forms:
//   kind "eligibility" (default): the homepage eligibility check → leads + eligibility_checks
//   kind "message": the contact sheet → leads
//   kind "booking": an introductory call in a free 30-minute slot → leads + call_bookings
//   GET ?slots=1: the free slots for the next ten UK business days (no personal data)
// Protected by an origin allow-list, strict validation against fixed option lists, a honeypot
// field, a minimum time on the form, a per-address limit, a link-spam filter and the per-email rate
// limit enforced inside public.submit_lead(). Emails the team, and sends the sender an automatic
// confirmation, when the SMTP_PASS secret is set.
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

const ALLOWED_ORIGIN = /^(https:\/\/ieco-delta(-[a-z0-9-]+)?\.vercel\.app|https:\/\/(www\.)?iecoinfo\.com|https:\/\/(www\.)?iecoholdings\.com|http:\/\/localhost(:\d+)?|http:\/\/127\.0\.0\.1(:\d+)?)$/;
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

// ---- emails: one designed shell for every message the website sends ----
const FONT = "Arial,Helvetica,sans-serif", SERIF = "Georgia,'Times New Roman',serif";
function shell(o: { pre: string; eyebrow: string; title: string; body: string; panel?: [string, string][]; note?: string; ru?: boolean }): string {
  const panel = o.panel && o.panel.length ? `<table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="margin:26px 0 4px;border-collapse:collapse;background:#F3F5F1;border-left:3px solid #0F6B45">
${o.panel.map(([k, v], i) => `<tr><td style="padding:${i ? 0 : 16}px 20px 4px;font:600 11px ${FONT};letter-spacing:1.6px;text-transform:uppercase;color:#6B786E">${esc(k)}</td></tr><tr><td style="padding:0 20px ${i === o.panel!.length - 1 ? 16 : 12}px;font:15px/1.55 ${FONT};color:#001501;white-space:pre-wrap">${esc(v)}</td></tr>`).join("")}</table>` : "";
  const legal = o.ru
    ? "I’ECO Holdings Ltd · 100 Bishopsgate, London EC2N 4AG · Зарегистрирована в Англии, № 12148367"
    : "I’ECO Holdings Ltd · 100 Bishopsgate, London EC2N 4AG · Registered in England No. 12148367";
  const conf = o.ru
    ? "Это письмо предназначено только адресату. Если вы получили его по ошибке, пожалуйста, сообщите нам и удалите его."
    : "This email is intended only for the person it is addressed to. If you received it in error, please let us know and delete it.";
  return `<!doctype html><html lang="${o.ru ? "ru" : "en"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><title>${esc(o.title)}</title></head>
<body style="margin:0;padding:0;background:#EEF2EC">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:#EEF2EC">${esc(o.pre)}</div>
<table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="background:#EEF2EC"><tr><td align="center" style="padding:32px 12px">
<table role="presentation" cellpadding="0" cellspacing="0" width="600" style="width:100%;max-width:600px;border-collapse:collapse">
<tr><td style="background:#001501;padding:26px 36px"><table role="presentation" cellpadding="0" cellspacing="0" width="100%"><tr>
<td style="font:400 30px ${SERIF};color:#FFFFFF;letter-spacing:.5px">I’ECO</td>
<td align="right" style="font:600 11px ${FONT};letter-spacing:2.4px;text-transform:uppercase;color:#20CE88">${esc(o.eyebrow)}</td></tr></table></td></tr>
<tr><td style="height:3px;background:#20CE88;font-size:0;line-height:0">&nbsp;</td></tr>
<tr><td style="background:#FFFFFF;padding:38px 36px 34px">
<h1 style="margin:0 0 18px;font:400 30px/1.2 ${SERIF};color:#001501">${esc(o.title)}</h1>
<div style="font:15px/1.7 ${FONT};color:#2D3B30">${o.body}</div>
${panel}
${o.note ? `<p style="margin:22px 0 0;font:13px/1.65 ${FONT};color:#6B786E">${o.note}</p>` : ""}
</td></tr>
<tr><td style="background:#001501;padding:22px 36px"><table role="presentation" cellpadding="0" cellspacing="0" width="100%"><tr>
<td style="font:13px/1.6 ${FONT};color:#C5D1C7"><a href="mailto:service@iecoinfo.com" style="color:#FFFFFF;text-decoration:none">service@iecoinfo.com</a><br><a href="tel:+442080508008" style="color:#C5D1C7;text-decoration:none">+44 20 8050 8008</a></td>
<td align="right" style="font:13px/1.6 ${FONT};color:#C5D1C7"><a href="https://www.iecoholdings.com" style="color:#20CE88;text-decoration:none">iecoholdings.com</a></td></tr></table></td></tr>
<tr><td style="padding:18px 8px 0;font:11.5px/1.6 ${FONT};color:#6B786E;text-align:center">${legal}<br>${conf}</td></tr>
</table></td></tr></table></body></html>`;
}
const para = (...xs: string[]) => xs.map((x) => `<p style="margin:0 0 14px">${x}</p>`).join("");

// What happens next, by audience: the same promises the website makes.
const NEXT: Record<string, [string, string]> = {
  financial_institution: ["We review your institution against the lenders and investors we work with, then a relationship manager arranges an introductory call.",
    "Мы сопоставим ваш институт с кредиторами и инвесторами, с которыми работаем, после чего менеджер согласует вводный звонок."],
  lender_investor: ["We record your mandate and share opportunities that match it, with full information under a confidentiality agreement.",
    "Мы зафиксируем ваш мандат и будем направлять подходящие возможности, с полной информацией после подписания соглашения о конфиденциальности."],
  corporate_client: ["A senior adviser reviews your situation and comes back with an initial view on structure, timing and the capital available.",
    "Старший консультант изучит вашу ситуацию и вернётся с первым мнением о структуре, сроках и доступном капитале."],
  seed_investor: ["We send you the seed brief and arrange a call with the founding team to walk through the platform.",
    "Мы направим вам краткое описание для посевных инвесторов и согласуем звонок с командой основателей."],
  existing_client: ["Your relationship manager replies directly. For documents and progress, the client portal is always open.",
    "Ваш менеджер ответит напрямую. Документы и ход работы всегда доступны в клиентском портале."],
  subscriber: ["You will receive I’ECO Insight when it is published. Every issue includes a link to stop receiving it.",
    "Вы будете получать I’ECO Insight по мере выхода. В каждом выпуске есть ссылка для отказа от рассылки."],
  other: ["We read every message and pass it to the right person.", "Мы читаем каждое сообщение и передаём его нужному специалисту."],
};
function clientEmail(kind: "eligibility" | "message" | "booking", f: { first_name: string; persona: string; locale: string }, ref: string, when = ""): { subject: string; html: string; text: string } {
  const ru = f.locale === "ru", next = (NEXT[f.persona] ?? NEXT.other)[ru ? 1 : 0], sub = f.persona === "subscriber";
  const hours = ru ? "Мы работаем с понедельника по пятницу, с 09:00 до 17:00 по лондонскому времени." : "Our office hours are Monday to Friday, 09:00 to 17:00 UK time.";
  const hi = ru ? `Здравствуйте, ${f.first_name}!` : `Dear ${f.first_name},`;
  let subject: string, title: string, eyebrow: string, lines: string[], panel: [string, string][];
  if (kind === "booking") {
    subject = ru ? `Ваш звонок с I’ECO: ${when}` : `Your call with I’ECO: ${when}`;
    title = ru ? "Ваш звонок запланирован" : "Your call is booked"; eyebrow = ru ? "Подтверждение" : "Confirmation";
    lines = ru ? ["Спасибо. Вводный звонок с I’ECO запланирован, приглашение в календарь приложено к этому письму.", "Менеджер пришлёт детали подключения до звонка. Если время нужно изменить, просто ответьте на это письмо."]
               : ["Thank you. Your introductory call with I’ECO is booked, and a calendar invitation is attached to this email.", "A relationship manager will send the dial-in details before the call. If you need to change the time, simply reply to this email."];
    panel = [[ru ? "Когда" : "When", when], [ru ? "Длительность" : "Length", ru ? "30 минут, по видео или телефону" : "30 minutes, by video or telephone"], [ru ? "Номер обращения" : "Reference", ref]];
  } else if (sub) {
    subject = ru ? "Вы подписаны на I’ECO Insight" : "You are subscribed to I’ECO Insight";
    title = ru ? "Вы в списке рассылки" : "You are on the list"; eyebrow = "Insight";
    lines = [ru ? "Спасибо за подписку на I’ECO Insight." : "Thank you for subscribing to I’ECO Insight.", next];
    panel = [];
  } else {
    const elig = kind === "eligibility";
    subject = ru ? (elig ? "Мы получили вашу заявку" : "Мы получили ваше сообщение") : (elig ? "We have received your eligibility check" : "We have received your message");
    title = ru ? (elig ? "Заявка получена" : "Сообщение получено") : (elig ? "Your eligibility check has reached us" : "Your message has reached us");
    eyebrow = ru ? "Подтверждение" : "Confirmation";
    lines = ru ? ["Спасибо, что обратились в I’ECO. Ваше обращение получено и будет рассмотрено сотрудником нашей команды. Оно строго конфиденциально.", next, hours]
               : ["Thank you for contacting I’ECO. Your enquiry has been received and will be read by a member of our team. It is treated as strictly confidential.", next, hours];
    panel = [[ru ? "Что дальше" : "What happens next", next], [ru ? "Номер обращения" : "Reference", ref]];
    lines = [lines[0], lines[2]];
  }
  const note = ru ? "Это автоматическое подтверждение. Чтобы что-то добавить, просто ответьте на это письмо." : "This is an automatic confirmation. If you would like to add anything, simply reply to this email.";
  const html = shell({ pre: lines[0], eyebrow, title, body: para(esc(hi), ...lines.map(esc)), panel, note, ru });
  const text = [hi, "", ...lines, "", ...panel.map(([k, v]) => `${k}: ${v}`), "", note, "", "I’ECO Holdings · 100 Bishopsgate, London EC2N 4AG · service@iecoinfo.com"].join("\n");
  return { subject, html, text };
}
function teamEmail(title: string, rows: [string, string][], first: string): string {
  return shell({ pre: rows.slice(0, 3).map(([, v]) => v).join(" · "), eyebrow: "Website", title,
    body: para(`A new submission from the website. Reply to this email to answer ${esc(first)} directly.`), panel: rows,
    note: "Stored in Supabase, table leads. The sender has received an automatic confirmation." });
}

// ---- spam protection, beyond the hidden field ----
// 1. Forms sent faster than a person can type are dropped. 2. A sender address is limited to a few
// submissions per hour. 3. Text that looks like link spam is dropped. Dropped requests still get a
// normal reply, so a bot learns nothing.
const MIN_FILL_MS = 2500, LIMIT_10_MIN = 4, LIMIT_HOUR = 8;
async function ipHash(req: Request): Promise<string> {
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim() || req.headers.get("cf-connecting-ip") || "unknown";
  const salt = (Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "ieco").slice(-24);
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(salt + "|" + ip));
  return Array.from(new Uint8Array(buf)).slice(0, 16).map((x) => x.toString(16).padStart(2, "0")).join("");
}
const LINK = /(https?:\/\/|www\.)[^\s]+/gi;
function looksLikeSpam(b: Record<string, unknown>): boolean {
  const short = [b.first_name, b.last_name, b.company, b.job_title].map((x) => String(x ?? ""));
  if (short.some((x) => /https?:\/\/|www\.|<a\s|\[url/i.test(x))) return true;
  const msg = String(b.message ?? "");
  if ((msg.match(LINK) ?? []).length > 2) return true;
  if (/\[url=|<a\s+href|viagra|casino|crypto\s+giveaway|seo\s+services|backlinks/i.test(msg)) return true;
  return false;
}
async function tooMany(sb: ReturnType<typeof createClient>, hash: string, kind: string): Promise<boolean> {
  const since = new Date(Date.now() - 3600_000).toISOString();
  const { data, error } = await sb.from("form_hits").select("created_at").eq("ip_hash", hash).gte("created_at", since);
  if (error) { console.error("form_hits read failed", error.message); return false; }
  const recent = (data ?? []).filter((r: { created_at: string }) => Date.now() - new Date(r.created_at).getTime() < 600_000).length;
  if ((data ?? []).length >= LIMIT_HOUR || recent >= LIMIT_10_MIN) return true;
  await sb.from("form_hits").insert({ ip_hash: hash, kind });
  return false;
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
  if (typeof b.elapsed === "number" && b.elapsed >= 0 && b.elapsed < MIN_FILL_MS) return json({ ok: true }, 200, headers);
  if (looksLikeSpam(b)) { console.warn("dropped: looks like spam"); return json({ ok: true }, 200, headers); }
  if (await tooMany(sbAdmin, await ipHash(req), String(b.kind ?? "eligibility"))) {
    return json({ error: b.locale === "ru" ? "Слишком много обращений за короткое время. Пожалуйста, попробуйте позже или напишите на service@iecoinfo.com." : "Too many requests in a short time. Please try again later or email service@iecoinfo.com." }, 429, headers);
  }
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
  const html = teamEmail("New eligibility enquiry", rows, f.first_name);
  const text = rows.map(([k, v]) => `${k}: ${v}`).join("\n");

  let notified = false;
  if (SMTP_PASS) {
    try {
      const transport = nodemailer.createTransport({ host: SMTP_HOST, port: SMTP_PORT, secure: SMTP_PORT === 465, auth: { user: SMTP_USER, pass: SMTP_PASS } });
      await transport.sendMail({
        from: `"I'ECO Website" <${SMTP_USER}>`, to: NOTIFY_TO, replyTo: `"${f.first_name} ${f.last_name}" <${f.email}>`,
        subject: `New enquiry: ${f.company} (${countryName}) · ${fitLabel}`, text, html,
      });
      const ack = clientEmail("eligibility", { first_name: f.first_name, persona: "financial_institution", locale: f.locale }, String(leadId).slice(0, 8).toUpperCase());
      await transport.sendMail({ from: `"I'ECO Holdings" <${SMTP_USER}>`, to: `"${(f.first_name + " " + f.last_name).replace(/["<>]/g, "")}" <${f.email}>`, replyTo: NOTIFY_TO, subject: ack.subject, text: ack.text, html: ack.html });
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
  const table = (title: string) => teamEmail(title, rows, f.first_name);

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
      const ack = clientEmail(booking ? "booking" : "message", f, String(leadId).slice(0, 8).toUpperCase(), booking ? fmtSlot(f.slot, f.locale) : "");
      await transport.sendMail({
        from: `"I'ECO Holdings" <${SMTP_USER}>`, to: `"${name.replace(/["<>]/g, "")}" <${f.email}>`, replyTo: NOTIFY_TO,
        subject: ack.subject, text: ack.text, html: ack.html,
        ...(booking ? { icalEvent: { method: "REQUEST", content: ics(f.slot, name, f.email, bookingId) } } : {}),
      });
      notified = true; notifyError = "";
    } catch (e) { notifyError = String((e as Error).message).slice(0, 500); console.error("notify failed", notifyError); }
  }
  await sb.from("leads").update(notified ? { notified_at: new Date().toISOString(), notify_error: null } : { notify_error: notifyError }).eq("id", leadId);
  if (bookingId) await sb.from("call_bookings").update(notified ? { notified_at: new Date().toISOString() } : { notify_error: notifyError }).eq("id", bookingId);
  return json({ ok: true, reference: String(leadId).slice(0, 8).toUpperCase(), slot: booking ? f.slot : null, notified }, 200, headers);
}

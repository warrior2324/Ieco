"""Rebuild the homepage template (index.html) section by section.
Edits only the <template id="page-template"> part; the static #app copy is regenerated
from it afterwards by render_static.py so the two never drift apart."""
import re, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ieco/index.html'
s = open(PATH, encoding='utf-8').read()
t0 = s.index('<template id="page-template">')
t1 = s.index('</template>', t0)
tpl = s[t0:t1]

# ---- split template into head (up to first section), sections, tail (footer etc.) ----
first = tpl.index('<section id="top"')
last_end = tpl.rindex('</section>') + len('</section>')
head, body, tail = tpl[:first], tpl[first:last_end], tpl[last_end:]
secs = re.findall(r'<section[\s\S]*?</section>', body)
by = {}
for x in secs:
    tag = x[:x.index('>') + 1]
    m = re.search(r'\bid="([^"]+)"', tag) or re.search(r'aria-label="([^"]+)"', tag)
    by[m.group(1)] = x
assert set(by) == {'top', 'Our principles', 'Who we work with', 'how', 'check', 'Latest transaction advisory', 'advisory', 'insight', 'connect'}, by.keys()

# ======================= 1. HERO =======================
hero = by['top']
hero = re.sub(r'<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">Transaction advisory · London</div>\n', '', hero)
hero = hero.replace(
    """<h1 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 96px; line-height: 1.02; font-weight: 400; letter-spacing: -0.01em">I'ECO, where purposes intersect with <em style="font-style: italic">opportunities</em></h1>""",
    """<h1 class="hero-title" style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 96px; line-height: 1.02; font-weight: 600; letter-spacing: -0.015em">I'ECO, where purposes intersect with opportunities</h1>""")
assert 'hero-title' in hero
hero = hero.replace('padding: 220px 32px 120px; display: flex; flex-wrap: wrap; gap: 56px 72px; align-items: flex-end',
                    'padding: 120px 32px 112px; display: flex; flex-wrap: wrap; gap: 44px 72px; align-items: flex-end')
assert '120px 32px 112px' in hero
# remove the 01/02/03 strip (moved into Our principles)
hero = re.sub(r'<div style="position: relative; border-top: 1px solid rgba\(255,255,255,0\.14\)">[\s\S]*?</div></div>\n(?=</section>)', '', hero)
assert 'Our core line of work' not in hero

# ======================= 2. PRINCIPLES =======================
PRINCIPLES = [
    ('01', 'Experience', 'We have arranged financing across emerging and frontier markets for banks and financial institutions. We know how lenders assess an institution, and we prepare every mandate to meet that standard.'),
    ('02', 'Integrity', 'Discretion and transparency in equal measure. Information is shared only with your consent, terms are presented as they stand, and our interests are aligned with yours from the first call.'),
    ('03', 'Rationality', 'Decisions rest on evidence, not momentum. Structure, pricing and risk are analysed rigorously, so every recommendation can be defended in front of a credit committee.'),
]
FOCUS = [
    ('Banks and financial institutions', 'Our core line of work'),
    ('Emerging and frontier markets', 'Local insight, global expertise'),
    ('From first call to disbursement', 'One team throughout'),
]
principles = """<section aria-label="Our principles" class="principles" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px 120px; display: flex; flex-direction: column; gap: 56px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px"><div style="width: 72px; height: 1px; background: #0F6B45"></div><div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #0F6B45; font-weight: 600">Our principles</div></div><p style="margin: 0; max-width: 560px; font-size: 18px; line-height: 1.65; color: #46544A">We live in a complex environment, filled with uncertainties and continuous changes. We embrace these challenges.</p></div>
<ul class="focus" aria-label="Our focus">""" + ''.join(
    f'<li class="focus-item"><span class="focus-dot" aria-hidden="true"></span><span class="focus-t">{a}</span><span class="focus-d">{b}</span></li>' for a, b in FOCUS) + """</ul>
<ol class="pr-list">""" + ''.join(
    f"""<li class="pr-row" tabindex="0"><span class="pr-line" aria-hidden="true"></span><span class="pr-n">{n}</span><span class="pr-word-wrap"><span class="pr-word big-word">{w}</span></span><p class="pr-d">{d}</p></li>""" for n, w, d in PRINCIPLES) + """</ol>
</div>
</section>"""

# ======================= 3. WHO WE WORK WITH =======================
who = by['Who we work with'].replace('<li>Anonymised summaries by country, size and instrument</li>',
                                     '<li>Confidential mandate summaries by country, size and instrument</li>')
assert 'Confidential mandate summaries' in who

# ======================= 4. HOW WE WORK (timeline) =======================
STEPS = [
    ('01', 'Introduction', 'Week 1', 'An initial conversation to understand your institution, your financing needs and your timing.',
     ['One-minute eligibility check online', 'Introductory call with your relationship manager', 'Scope and engagement terms agreed'],
     'A clear view of fit and next steps'),
    ('02', 'Institutional profile', 'Weeks 1 to 3', 'Confirm pre-filled information, add your financing request and provide documents in the portal.',
     ['Profile pre-filled from public sources for you to confirm', 'Financing request and audited financial statements', 'Colleagues invited to the sections they own'],
     'A lender-ready institutional profile'),
    ('03', 'Investor matching', 'Weeks 3 to 8', 'We identify the most appropriate lenders and share your mandate under confidentiality.',
     ['Shortlist of suitable lenders and investors', 'Confidential mandate summary and NDAs', 'Lender questions coordinated by I\'ECO'],
     'Indicative interest from qualified counterparties'),
    ('04', 'Terms to closing', 'Weeks 8 to 16', 'Indicative terms, documentation and disbursement, with one team throughout.',
     ['Term sheets compared and negotiated', 'Due diligence and documentation', 'Conditions precedent, signing and disbursement'],
     'Funds disbursed'),
]
how = """<section id="how" class="how" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 144px 32px; display: flex; flex-direction: column; gap: 48px">
<div style="display: flex; flex-wrap: wrap; gap: 24px 48px; align-items: flex-end; justify-content: space-between">
<div style="display: flex; flex-direction: column; gap: 14px; max-width: 640px">
<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">How we work</div>
<h2 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 56px; line-height: 1.08; font-weight: 500; letter-spacing: -0.01em">From first call to disbursement</h2>
<p style="margin: 0; font-size: 17px; line-height: 1.6; color: #C5D1C7">Four stages, one team. Timings are indicative; every mandate is planned with you.</p>
</div>
<div class="tl-controls"><span class="tl-count" aria-live="polite"><b>01</b> / 04</span><button type="button" class="tl-arrow" data-dir="-1" aria-label="Previous stage">&#8592;</button><button type="button" class="tl-arrow" data-dir="1" aria-label="Next stage">&#8594;</button></div>
</div>
<div class="tl-rail" role="tablist" aria-label="Stages"><span class="tl-rail-fill" aria-hidden="true"></span>""" + ''.join(
    f'<button type="button" class="tl-node" role="tab" id="tl-tab-{i}" aria-controls="tl-step-{i}" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}"><span class="tl-dot" aria-hidden="true"></span><span class="tl-node-n">{n}</span><span class="tl-node-t">{t}</span><span class="tl-node-w">{w}</span></button>'
    for i, (n, t, w, *_r) in enumerate(STEPS)) + """</div>
<div class="tl-track" tabindex="0" aria-label="Stage details, scroll sideways">""" + ''.join(
    f"""<article class="tl-card" id="tl-step-{i}" role="tabpanel" aria-labelledby="tl-tab-{i}" data-i="{i}"><div class="tl-card-top"><span class="tl-card-n">{n}</span><span class="tl-pill">{w}</span></div><h3 class="tl-card-t">{t}</h3><p class="tl-card-d">{d}</p><ul class="tl-card-l">{''.join(f'<li>{x}</li>' for x in items)}</ul><div class="tl-card-o"><span>Outcome</span>{o}</div></article>"""
    for i, (n, t, w, d, items, o) in enumerate(STEPS)) + """</div>
</div>
</section>"""

# ======================= 5. LATEST TRANSACTIONS =======================
deals_sec = by['Latest transaction advisory']
deals_sec = deals_sec.replace('<div style="display: flex; flex-wrap: wrap; gap: 20px">\n<sc-for list="{{deals}}" as="d" hint-placeholder-count="3">\n<div style="flex: 1 1 300px; border-top: 1px solid #001501; padding: 32px 0 0; display: flex; flex-direction: column; gap: 10px">',
                              '<div class="deals-grid">\n<sc-for list="{{deals}}" as="d" hint-placeholder-count="5">\n<div class="deal-item" style="border-top: 1px solid #001501; padding: 32px 0 0; display: flex; flex-direction: column; gap: 10px">')
deals_sec = deals_sec.replace("""<div style="font-family: 'Cormorant Garamond', Georgia, serif; font-size: 67px; line-height: 1.08; color: #001501; letter-spacing: -0.01em">{{d.amount}}</div>""",
                              """<div class="deal-amount" style="font-family: 'Cormorant Garamond', Georgia, serif; font-size: 56px; line-height: 1.08; color: #001501; letter-spacing: -0.01em">{{d.amount}}</div>""")
assert 'deals-grid' in deals_sec and 'deal-amount' in deals_sec

# ======================= 6. ELIGIBILITY CHECK =======================
INST = ["Commercial bank", "Development bank", "Microfinance institution (MFI)", "Non-bank financial institution (NBFI)",
        "Leasing company", "Factoring company", "Credit union / cooperative bank", "Islamic bank",
        "Investment bank / broker-dealer", "Insurance / reinsurance company", "Asset manager / fund", "Pension fund",
        "Sovereign or state-owned entity", "Corporate (non-financial)", "Other"]
INSTR = ["Senior loan", "Subordinated debt / Tier 2 capital", "Trade finance line", "Guarantee facility", "Syndicated loan",
         "Bond / note issuance", "Green, social or sustainability-linked financing", "Islamic finance (sukuk, murabaha)",
         "Structured and project finance", "Mezzanine / hybrid capital", "Equity / quasi-equity", "M&A advisory",
         "Restructuring / refinancing", "Other"]
ASSETS = ["Under $500M", "$500M – $5B", "Over $5B", "Not sure"]
AMOUNTS = ["Under $10M", "$10M – $25M", "$25M – $50M", "$50M – $100M", "Over $100M", "To be determined"]

def field(id_, label, inp, req=True, cls=''):
    star = '<span class="req" aria-hidden="true">*</span>' if req else '<span class="opt">Optional</span>'
    return f'<div class="ef {cls}"><label for="{id_}">{label} {star}</label>{inp}<span class="ef-err" id="{id_}-err"></span></div>'

def text(id_, name, ac, req=True, typ='text', ph=''):
    r = ' required aria-required="true"' if req else ''
    return f'<input id="{id_}" name="{name}" type="{typ}" autocomplete="{ac}"{r} maxlength="300" placeholder="{ph}" aria-describedby="{id_}-err">'

def chips(name, options, multi):
    role = 'group'
    return f'<div class="chips" role="{role}" data-name="{name}" data-multi="{str(multi).lower()}">' + ''.join(
        f'<button type="button" class="chip" aria-pressed="false" data-value="{o}">{o}</button>' for o in options) + '</div>'

check = f"""<section id="check" class="check" style="background: #F4F6F3">
<div style="max-width: 1200px; margin: 0 auto; padding: 144px 32px; display: flex; flex-wrap: wrap; gap: 48px; align-items: flex-start">
<div class="check-intro" style="flex: 1 1 320px; display: flex; flex-direction: column; gap: 16px">
<div style="width: 72px; height: 1px; background: #0F6B45"></div>
<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #0F6B45; font-weight: 600">Eligibility check · two minutes</div>
<h2 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Can we help your institution?</h2>
<p style="margin: 0; font-size: 17px; line-height: 1.6; color: #46544A">Share a few details about your institution and the financing you are considering. Every request is reviewed by our team, and a relationship manager will contact you directly.</p>
<ul class="assure"><li>Strictly confidential</li><li>No obligation</li><li>Reviewed by a senior adviser</li></ul>
</div>
<div class="check-card" style="flex: 1 1 560px; background: #FFFFFF">
<form id="enquiry" class="enquiry" novalidate>
<fieldset><legend>About you</legend>
<div class="ef-row">{field('e-first', 'First name', text('e-first', 'first_name', 'given-name'))}{field('e-last', 'Last name', text('e-last', 'last_name', 'family-name'))}</div>
<div class="ef-row">{field('e-title', 'Job title', text('e-title', 'job_title', 'organization-title', False, ph='e.g. Chief Financial Officer'), False)}{field('e-email', 'Work email', text('e-email', 'email', 'email', True, 'email', 'name@institution.com'))}</div>
{field('e-phone', 'Phone', text('e-phone', 'phone', 'tel', False, 'tel', '+44 20 0000 0000'), False)}
</fieldset>
<fieldset><legend>Your institution</legend>
{field('e-company', 'Institution name', text('e-company', 'company', 'organization', ph='Full legal name'))}
<div class="ef-row">{field('e-country', 'Country of incorporation', '<select id="e-country" name="country" required aria-required="true" aria-describedby="e-country-err" autocomplete="country"><option value="">Select country</option></select>')}{field('e-type', 'Type of institution', '<select id="e-type" name="institution_type" required aria-required="true" aria-describedby="e-type-err"><option value="">Select type</option>' + ''.join(f'<option>{o}</option>' for o in INST) + '</select>')}</div>
<div class="ef" role="group" aria-labelledby="e-assets-l"><span class="ef-label" id="e-assets-l">Total assets (USD) <span class="req" aria-hidden="true">*</span></span>{chips('assets', ASSETS, False)}<span class="ef-err" id="e-assets-err"></span><div class="fit" aria-live="polite" data-fit="">Select your asset size to see whether we are a fit.</div></div>
</fieldset>
<fieldset><legend>Your financing need</legend>
<div class="ef" role="group" aria-labelledby="e-instr-l"><span class="ef-label" id="e-instr-l">Instruments of interest <span class="req" aria-hidden="true">*</span> <span class="hint">Select all that apply</span></span>{chips('instruments', INSTR, True)}<span class="ef-err" id="e-instruments-err"></span></div>
{field('e-amount', 'Amount sought (USD equivalent)', '<select id="e-amount" name="amount" aria-describedby="e-amount-err"><option value="">Select range</option>' + ''.join(f'<option>{o}</option>' for o in AMOUNTS) + '</select>', False)}
{field('e-msg', 'Anything we should know', '<textarea id="e-msg" name="message" rows="4" maxlength="3000" placeholder="Timing, purpose of funds, existing lenders…"></textarea>', False)}
</fieldset>
<div class="hp" aria-hidden="true"><label for="e-website">Website</label><input id="e-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<label class="consent"><input type="checkbox" id="e-consent" name="consent" required aria-describedby="e-consent-err"><span>I agree that I'ECO may use these details to respond to my enquiry, in line with the <a href="#">Privacy Policy</a>.</span></label>
<span class="ef-err" id="e-consent-err"></span>
<div class="form-error" role="alert" hidden></div>
<button type="submit" class="submit">Submit to I'ECO</button>
</form>
<div class="enquiry-done" hidden tabindex="-1">
<div class="done-mark" aria-hidden="true"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>
<h3 class="done-t">Thank you<span class="done-name"></span>.</h3>
<p class="done-p">Your request has reached our team. A relationship manager will review it and contact you at <b class="done-email"></b>.</p>
<p class="done-ref">Reference <b class="done-code"></b></p>
<p class="done-reset">This form will reset in <b class="done-count">30</b> seconds.</p>
</div>
</div>
</div>
</section>"""

# ======================= ORDER =======================
order = [hero, principles, who, by['advisory'], how, deals_sec, check, by['insight'], by['connect']]
new_body = '\n\n'.join(order)
tpl_new = head + new_body + tail
s = s[:t0] + tpl_new + s[t1:]

# ======================= COMPONENT (render-only, no state) =======================
c0 = s.index('class Component extends DCLogic {'); c1 = s.index('DC.mount(Component);')
comp = s[c0:c1]
deals_js = """deals: [
{ name: 'Silk-way 2.0', country: 'Uzbekistan', amount: '$50.0M', type: 'Senior debt facility for a financial institution' },
{ name: 'Bridge Point', country: 'Turkey', amount: '$80.0M', type: 'Strategic financial advisory mandate for a financial institution' },
{ name: 'Silk-way', country: 'Uzbekistan', amount: '$20.0M', type: 'Debt investment for a financial institution' },
{ name: 'Northstar', country: 'Canada', amount: '$75.0M', type: 'Debt and equity investment in mining' },
{ name: 'Ivory Blue', country: "Côte d'Ivoire", amount: '$33.0M', type: 'Debt investment in infrastructure' }
],"""
comp = re.sub(r'deals: \[[\s\S]*?\],', deals_js, comp, count=1)
comp = comp.replace("constructor(props) { super(props); this.state = { band: null }; }", "constructor(props) { super(props); this.state = {}; }")
# drop the old band/steps/result values (the form and timeline are now plain HTML driven by assets/home.js)
comp = re.sub(r"const bandList = [\s\S]*?return \{", "return {", comp, count=1)
comp = re.sub(r"steps: \[[\s\S]*?\],\n", "", comp, count=1)
comp = re.sub(r"bands: bandList\.map[\s\S]*?\}\),\nresult, resultBg, resultFg,\n", "", comp, count=1)
assert 'bandList' not in comp and 'resultBg' not in comp and 'Northstar' in comp
s = s[:c0] + comp + s[c1:]

# home.js after motion.js
if 'assets/home.js' not in s:
    s = s.replace('<script src="assets/motion.js" defer></script>', '<script src="assets/motion.js" defer></script>\n<script src="assets/home.js" defer></script>')
open(PATH, 'w', encoding='utf-8').write(s)
print('template rebuilt; sections:', len(order))

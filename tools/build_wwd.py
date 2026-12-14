"""What we do (4 Dec 2026): FI slider, short mandate timeline, sectors showcase; transactions removed.
Copy comes from I'ECO's own published pages (iecoinfo.com/what-we-do, /financial-advisory) and the
eligibility form's instrument list. Usage: python3 tools/build_wwd.py what-we-do.html"""
import re, sys
PATH = sys.argv[1]
s = open(PATH, encoding='utf-8').read()
# Sector photographs (Unsplash, hot-linked; chosen 11 Dec 2026)
SECTOR_IMG = {'mining': '1709489662983-3674d790b224', 'infrastructure': '1515674744565-0d7112cd179a', 'realestate': '1791188212443-46c4cc02debd',
              'commodities': '1601311852860-1d8f42381551', 'energy': '1756913453779-ea366264b54a'}

def section(sid):
    m = re.search(r'<section id="%s"[\s\S]*?</section>' % sid, s)
    return m.group(0)

SERIF = "font-family: 'Cormorant Garamond', Georgia, serif"
H2 = f"margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; letter-spacing: -0.01em"
ST = 'https://aaaztuoofxpjszksaqhz.supabase.co/storage/v1/object/public/site/'
def eyebrow(text, color):
    return (f'<div style="width: 72px; height: 1px; background: {color}"></div>'
            f'<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: {color}; font-weight: 600">{text}</div>')
def head(eb, title, text, light=True):
    c, tc, pc = ('#0F6B45', '#001501', '#46544A') if light else ('#20CE88', '#FFFFFF', '#C5D1C7')
    return (f'<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between">'
            f'<div style="display: flex; flex-direction: column; gap: 14px">{eyebrow(eb, c)}<h2 style="{H2}; color: {tc}">{title}</h2></div>'
            f'<p style="margin: 0; max-width: 520px; font-size: 18px; line-height: 1.65; color: {pc}">{text}</p></div>')

# ---------------- Financial institutions: one idea per slide ----------------
SLIDES = [
    ('fi/district.jpg', 'Who we work with', 'Banks, asset managers and sovereign entities',
     'We strengthen financial ecosystems through strategic advisory, capital structuring and institutional partnerships, advancing liquidity, stability and innovation across evolving markets.',
     [('Sustainable financing', 'Capital aligned with long-term economic, environmental and social value'),
      ('Digital transformation', 'Funding that supports modern, resilient financial services'),
      ('Regulatory alignment', 'Structures built around capital and supervisory requirements')],
     ('Track record', '$150M', "arranged for financial institutions in Uzbekistan and Turkey: Silk-way, Silk-way 2.0 and Bridge Point")),
    ('fi/glass.jpg', 'Senior and market debt', 'Funding for growth and lending capacity',
     'The core of most mandates: term funding from banks, development lenders and capital-market investors, matched to your balance sheet and tenor needs.',
     [('Senior loan', 'Term funding that ranks first in the capital structure'),
      ('Syndicated loan', 'One facility shared across a group of lenders'),
      ('Bond / note issuance', 'Debt raised directly from capital-market investors')],
     ('Related transaction', '$50.0M', 'Silk-way 2.0 · Uzbekistan · senior debt facility for a returning client')),
    ('fi/lines.jpg', 'Capital strengthening', 'Building the capital base',
     'Instruments that support capital ratios and absorb growth, structured so they sit comfortably with regulators, shareholders and existing lenders.',
     [('Subordinated debt / Tier 2 capital', 'Junior debt that can count towards regulatory capital'),
      ('Mezzanine / hybrid capital', 'Between senior debt and equity, with flexible terms'),
      ('Equity / quasi-equity', 'Long-term capital for expansion and resilience')],
     ('Current mandate', '$20-30M', 'Commercial bank · Central Africa · equity or subordinated capital for regional expansion')),
    ('fi/bridge.jpg', 'Trade, guarantees and structured finance', 'Financing tied to real flows and assets',
     'Facilities that follow the business: import and export flows, credit enhancement and funding secured on specific assets or cash flows.',
     [('Trade finance line', 'Short-term funding for import and export flows'),
      ('Guarantee facility', 'Third-party guarantees that improve credit terms'),
      ('Structured and project finance', 'Funding secured on defined assets or cash flows')],
     ('Related transaction', '$20.0M', 'Silk-way · Uzbekistan · debt investment to expand financial services')),
    ('fi/terrain.jpg', 'Sustainable and Islamic finance', 'Broadening the investor base',
     'Frameworks that open the door to dedicated pools of capital, from sustainability-focused investors to Sharia-compliant funding.',
     [('Green, social or sustainability-linked financing', 'Funding linked to environmental or social outcomes'),
      ('Islamic finance (sukuk, murabaha)', 'Sharia-compliant structures for institutions and investors')],
     ('Current mandate', '$30-40M', 'Commercial bank · West Africa · senior funding for SME, agriculture, climate and gender lending')),
    ('../../../../assets/media/wwd-fi.jpg', 'Strategic transactions', 'Advice beyond a single facility',
     'When the question is structure rather than funding, we act as independent adviser, from acquisitions and partnerships to refinancing the balance sheet.',
     [('M&amp;A advisory', 'Acquisitions, divestitures and strategic partnerships'),
      ('Restructuring / refinancing', 'Rebalancing maturities, cost and capital structure')],
     ('Related transaction', '$80.0M', 'Bridge Point · Turkey · strategic financial advisory mandate')),
]
def img_url(p):
    return 'assets/media/wwd-fi.jpg' if p.startswith('../') else ST + p
slides = ''
for i, (img, kick, title, text, items, rel) in enumerate(SLIDES):
    lis = ''.join(f'<li><span class="fs-i">{a}</span><span class="fs-d">{b}</span></li>' for a, b in items)
    relh = f'<div class="fs-rel"><span class="fs-rel-k">{rel[0]}</span><span class="fs-rel-n">{rel[1]}</span><span class="fs-rel-t">{rel[2]}</span></div>' if rel else ''
    slides += (f'<li class="fs" id="fs-{i}" role="group" aria-roledescription="slide" aria-label="{i + 1} of {len(SLIDES)}: {kick}">'
               f'<div class="fs-img"><img src="{img_url(img)}" alt="" loading="{"eager" if i == 0 else "lazy"}"></div>'
               f'<div class="fs-body"><div class="fs-k">{kick}</div><h3 class="fs-t">{title}</h3><p class="fs-p">{text}</p><ul class="fs-l">{lis}</ul>{relh}</div></li>')
dots = ''.join(f'<button type="button" class="fs-dot" aria-label="Show slide {i + 1}: {k}"{" aria-current=\"true\"" if i == 0 else ""}><span></span></button>' for i, (_, k, *_r) in enumerate(SLIDES))
BTN = 'display: inline-flex; align-items: center; justify-content: center; min-height: 58px; padding: 0 28px; text-decoration: none; text-transform: uppercase; letter-spacing: 2.5px; font-size: 13px; font-weight: 500'
fi = f"""<section id="financial-institutions" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 48px">
{head('Financial institutions', 'Driving financial resilience across markets', 'We collaborate with banks, asset managers and sovereign entities on the full range of instruments, from senior funding to capital, trade and strategic advice.')}
<div class="fsl" aria-roledescription="carousel" aria-label="Instruments for financial institutions">
<ul class="fsl-track" tabindex="0">{slides}</ul>
<div class="fsl-bar"><div class="fsl-dots">{dots}</div><div class="fsl-nav"><button type="button" class="fsl-arrow" data-dir="-1" aria-label="Previous slide"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M12.5 4 6.5 10l6 6" stroke="currentColor" stroke-width="1.4"/></svg></button><button type="button" class="fsl-arrow" data-dir="1" aria-label="Next slide"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m7.5 4 6 6-6 6" stroke="currentColor" stroke-width="1.4"/></svg></button></div></div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 12px"><a href="index.html#check" style="{BTN}; background: #001501; color: #FFFFFF">Check if we can help</a><a href="portal/login.html" style="{BTN}; border: 1px solid #001501; color: #001501">Client login</a></div>
</div>
</section>"""

# ---------------- How a mandate runs: five short stages, each placed on a 32-week scale ----------------
STAGES = [
    ('Week 1', 0, 1, 'Introduction', 'A tailored eligibility call with a senior adviser. Scope and confidentiality are agreed in writing.'),
    ('Weeks 1 to 3', 1, 3, 'Institutional profile', 'One complete profile, prepared with you in the secure client portal.'),
    ('Weeks 3 to 8', 3, 8, 'Investor matching', 'A focused shortlist of suitable lenders, with full information shared only under NDA.'),
    ('Weeks 8 to 16', 8, 16, 'Terms to closing', 'Terms negotiated in your interest alone, through due diligence to signing.'),
    ('Weeks 16 to 32', 16, 32, 'Disbursement &amp; monitoring', 'Funds drawn down, reporting set up and the relationship kept for the next facility.'),
]
FILL = [0.06, 0.25, 0.5, 0.75, 1.0]   # how far along the mandate is by the end of each stage
cards = ''.join(f"""<li class="mr" style="--f: {FILL[i]}; --d: {i * 140}ms"><span class="mr-w">{w}</span><h3 class="mr-t">{t}</h3><p class="mr-p">{d}</p><span class="mr-scale" aria-hidden="true"><span class="mr-bar"></span></span></li>""" for i, (w, a0, b0, t, d) in enumerate(STAGES))
mandate = f"""<section id="mandate" class="mandate" style="background: #001501; color: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 56px">
{head('How a mandate runs', 'Five stages, one team', 'From the first call to disbursement in around 32 weeks. Timings are indicative and every mandate is planned with you.', light=False)}
<ol class="mrs">{cards}</ol>
</div>
</section>"""

# ---------------- Sectors of focus: each photograph beside its own story ----------------
SECTORS = [
    ('mining', 'Mining', '7', 'Advancing critical resources for a sustainable future',
     'Our mining investments focus on critical minerals and metals vital to industrial development, clean energy technologies and global supply chains. We take a disciplined approach to operational efficiency, environmental responsibility and community impact, creating long-term value while supporting the foundation of a sustainable, modern economy.',
     ['Critical minerals', 'Metals', 'Clean energy supply chains'], ('ca', 'Northstar · Canada', '$75.0M', 'Debt and equity investment in a mining venture')),
    ('infrastructure', 'Infrastructure', '21', 'Building resilient connectivity for sustainable growth',
     'We invest in resilient, future-ready infrastructure spanning transportation, energy, utilities and digital networks. Our strategy supports urbanisation, climate adaptation and economic connectivity, building the backbone for sustainable growth and long-term societal impact.',
     ['Transportation', 'Utilities', 'Digital networks'], ('ci', "Ivory Blue · Côte d'Ivoire", '$33.0M', 'Debt investment in essential infrastructure assets')),
    ('realestate', 'Real estate', '78', 'Building adaptive, high-value urban assets',
     'We invest in high-quality, strategically located assets across residential, commercial and mixed-use sectors. Our focus lies where demographic trends, infrastructure development and urban transformation converge, unlocking long-term value through adaptive design, sustainable development and resilient income streams.',
     ['Residential', 'Commercial', 'Mixed-use'], ('ae', 'Cedar Row · United Arab Emirates', '$42.5M', 'Construction finance for a mixed-use residential and retail development in Dubai')),
    ('commodities', 'Global commodities', '47', 'Enabling efficient trade and long-term value creation',
     'Our focus spans the full value chain of global commodity markets, including sourcing, logistics and strategic trading. We pursue differentiated positions that align with structural demand trends, balancing risk, liquidity and macroeconomic insight to capture long-term value across cycles.',
     ['Sourcing', 'Logistics', 'Strategic trading'], ('gh', 'Gold Coast Cocoa · Ghana', '$18.0M', 'Pre-export finance for a cocoa trader, secured on contracted offtake')),
    ('energy', 'Energy', '11', 'Powering efficient and sustainable transitions',
     'We invest across the energy spectrum, from traditional oil and gas to renewable sources such as solar, wind and hydro. Our approach balances immediate energy demands with the imperative for long-term sustainability, focusing on operational efficiency, innovation and a responsible transition to a low-carbon future.',
     ['Oil and gas', 'Solar, wind and hydro', 'Low-carbon transition'], ('ng', 'Delta Sun · Nigeria', '$27.0M', 'Senior debt for a solar and battery storage plant supplying industrial users near Lagos')),
]
POS = {'mining': 'center 72%', 'infrastructure': 'center 55%', 'realestate': 'center 50%', 'commodities': 'center 50%', 'energy': 'center 60%'}
# 12 Dec 2026: original photographs, except real estate (Unsplash) and energy (the Insight energy photograph)
SECTOR_SRC = {k: ST + f'sectors/{k}.jpg' for k in POS}
SECTOR_SRC['realestate'] = 'https://images.unsplash.com/photo-1791188212443-46c4cc02debd?auto=format&fit=crop&w=1600&q=80'
SECTOR_SRC['energy'] = 'assets/news/news-19.jpg'
rows = ''
for i, (k, n, c, tag, text, chips, deal) in enumerate(SECTORS):
    dh = (f'<div class="sr-deal"><span class="sr-deal-k">Transaction advised</span><span class="sr-deal-n"><img src="assets/flags/{deal[0]}.svg" alt="" width="20" height="15">{deal[1]}</span>'
          f'<span class="sr-deal-a">{deal[2]}</span><span class="sr-deal-t">{deal[3]}</span></div>') if deal else ''
    rows += (f'<article class="srow" id="sector-{k}"><figure class="srow-fig"><img src="{SECTOR_SRC[k]}" alt="" loading="lazy" style="object-position: {POS[k]}"></figure>'
             f'<div class="srow-txt"><div class="srow-tag">{tag}</div><h3 class="srow-t">{n}</h3><p class="srow-p">{text}</p>'
             f'<ul class="srow-chips">{"".join(f"<li>{x}</li>" for x in chips)}</ul>'
             f'<div class="srow-foot"><div class="srow-stat"><span class="srow-n">{c}</span><span class="srow-s">executed projects</span></div>{dh}</div></div></article>')
sectors = f"""<section id="sectors" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 72px">
{head('Sectors of focus', 'Beyond financial institutions', 'We identify high-potential opportunities across five further sectors that drive global innovation, resilience and long-term value, with 164 projects executed between them.')}
<div class="srows">{rows}</div>
</div>
</section>"""

# ---------------- closing: Engage joins the green footer ----------------
connect = section('connect')
connect2 = connect.replace('<section id="connect" style="background: #F4F6F3">', '<section id="connect" class="closing" style="background: #001501; color: #FFFFFF">')
connect2 = re.sub(r'(<h2 style="[^"]*?)color: #001501', r'\1color: #FFFFFF', connect2, count=1)
connect2 = connect2.replace('color: #46544A', 'color: #C5D1C7')
connect2 = connect2.replace('background: #001501; color: #FFFFFF; text-decoration: none', 'background: #FFFFFF; color: #001501; text-decoration: none')
connect2 = connect2.replace('border: 1px solid #001501; color: #001501; text-decoration: none', 'border: 1px solid #FFFFFF; color: #FFFFFF; text-decoration: none')
assert 'cx-sec' in connect2 or ('class="closing"' in connect2 and 'background: #FFFFFF; color: #001501' in connect2), connect2[:600]

hero, about, foundation = section('top'), section('about'), section('foundation')
about = about.replace('padding: 144px 32px', 'padding: 128px 32px', 1)
foundation = foundation.replace('padding: 144px 32px', 'padding: 128px 32px', 1)
first = s.index('<section id="top"'); last = s.index('</section>', s.index('<section id="connect"')) + len('</section>')
body = '\n\n'.join([hero, about, foundation, fi, mandate, sectors, connect2])
s = s[:first] + body + s[last:]
if 'assets/home.js' not in s:
    s = s.replace('<script src="assets/motion.js" defer></script>', '<script src="assets/motion.js" defer></script>\n<script src="assets/home.js" defer></script>')
assert 'Latest transaction advisory' not in s
open(PATH, 'w', encoding='utf-8').write(s)
print('what-we-do rebuilt')

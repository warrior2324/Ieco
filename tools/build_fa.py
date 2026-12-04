"""Financial advisory (4 Dec 2026): the five services as full-screen slides over photography.
Removes the 'Our services' bar, the client-login box and the 'How we work' timeline.
Copy follows I'ECO's published Financial Advisory page (iecoinfo.com/financial-advisory); the one-line
explanations of each 'What we cover' item are plain-English definitions of those services.
Usage: python3 tools/build_fa.py financial-advisory.html"""
import re, sys
PATH = sys.argv[1]
s = open(PATH, encoding='utf-8').read()
ST = 'https://aaaztuoofxpjszksaqhz.supabase.co/storage/v1/object/public/site/'

SERVICES = [
    ('debt', 'Debt advisory', ST + 'fi/district.jpg', "Structuring smart debt capital for today's complex debt market.",
     'We advise clients on navigating the full spectrum of debt financing, from refinancing to structured credit, enabling access to optimal terms across diverse capital markets. Our role is to support businesses, private equity firms and shareholders in raising, retaining or restructuring capital efficiently.',
     'We engage early in the financing process to craft tailored solutions and manage execution with precision, across sectors, ownership types and market conditions.',
     [('Guarantee-backed financing', 'Loans supported by guarantees from banks, export-credit agencies or development institutions, lowering cost and widening the lender pool.'),
      ('Receivables-based lending and discounting', 'Working capital released early by financing or selling invoices and other receivables.'),
      ('Equipment and commodity flow financing', 'Funding secured on equipment, or on the movement and sale of commodities.'),
      ('Acquisition and growth financing', 'Debt structured to fund acquisitions, capital expenditure and expansion.'),
      ('Refinancing and debt restructuring', 'Replacing or reshaping existing debt to improve pricing, tenor and covenants.'),
      ('Recapitalisations and staple financing', 'Rebalancing debt and equity, and pre-arranged financing offered to buyers in a sale.'),
      ('Stress financing and liquidity solutions', 'Bridge and liquidity facilities when cash flow is under pressure.'),
      ('Structured credit', 'Tailored debt secured on defined assets or cash flows, often arranged in tranches.')]),
    ('strategic', 'Strategic finance', ST + 'fi/terrain.jpg', 'Long-term vision meets tactical execution.',
     'We help companies address the core financial issues shaping their future. From capital structure optimisation to scenario planning, we provide board-level strategic guidance rooted in data, market intelligence and decades of deal experience.',
     'We focus on real-world, executable strategies that align with current capital markets and long-term business objectives, guiding clients through transformation, uncertainty and opportunity.',
     [('Capital structure optimisation', 'The balance of debt and equity that supports your strategy at a sustainable cost of capital.'),
      ('Scenario planning', 'Testing plans against market, interest-rate and currency scenarios before decisions are made.'),
      ('Board-level strategic guidance', 'Independent advice to boards and shareholders on major financial decisions.'),
      ('Transformation and change', 'Support through growth, changes of ownership, uncertainty and new opportunities.')]),
    ('equity', 'Equity advisory', ST + 'fi/glass.jpg', 'Unconflicted insight on equity capital markets.',
     "We advise companies and shareholders on equity transactions including IPOs, private placements, rights issues and hybrid financings. We operate independently of underwriting banks, allowing us to focus solely on our clients' long-term strategic and valuation goals.",
     'Our team has deep experience in large-scale transactions across major global jurisdictions, ensuring the equity element of your capital strategy is well positioned and value-accretive.',
     [('Structuring and timing of equity issuances', 'Choosing the instrument, size and market window for an IPO, placement or rights issue.'),
      ('Public and private capital markets', 'Weighing a listing against private investors, and preparing for either route.'),
      ('Hybrid equity-debt solutions', 'Convertibles, preferred shares and other instruments that combine features of both.'),
      ('Alignment with long-term growth plans', 'Making sure each raise supports valuation and strategy, not only the immediate need.')]),
    ('ma', 'Mergers &amp; acquisitions', ST + 'fi/lines.jpg', 'Transaction leadership across the full M&amp;A lifecycle.',
     'We provide end-to-end M&amp;A advisory across buy-side, sell-side, joint ventures and public offers. Our team works across a broad range of industries and transaction sizes, always with a focus on value creation and deal certainty.',
     'Whether the opportunity is strategic or opportunistic, we support clients from deal sourcing through to closing with rigorous, independent guidance.',
     [('Mergers, acquisitions, divestitures and spin-offs', 'Buy-side and sell-side advice, from identifying targets or buyers to completion.'),
      ('Cross-border and complex deal structures', 'Transactions that span jurisdictions, currencies and regulatory regimes.'),
      ('Defence strategies and shareholder value', 'Advice to boards responding to unsolicited approaches, focused on maximising value.'),
      ('Rule 3 advisory under the UK Takeover Code', 'The independent advice a target board must obtain on an offer under Rule 3 of the Code.')]),
    ('restructuring', 'Restructuring &amp; special situations', 'assets/media/wwd-expertise.jpg', 'Guiding stakeholders through complexity and change.',
     'Our Financial Restructuring Group advises companies, boards, lenders and investors through challenging and transitional situations. From distressed assets to complex capital structure adjustments, we deliver value-maximising solutions with discretion and clarity.',
     'We work closely with sector teams and senior leadership on every mandate.',
     [('Capital structure redesign', 'Reshaping debt and equity to restore a sustainable balance sheet.'),
      ('Stakeholder negotiations', 'Building agreement between shareholders, lenders, creditors and management.'),
      ('Turnaround strategy and liquidity planning', 'Short-term cash control alongside a credible plan for recovery.'),
      ('Distressed M&amp;A and asset optimisation', 'Acquisitions, sales and disposals of assets under financial pressure.')]),
]
N = len(SERVICES)
bgs = ''.join(f'<img class="fa-bg{" is-on" if i == 0 else ""}" src="{img}" alt="" loading="{"eager" if i == 0 else "lazy"}">' for i, (k, t, img, *_r) in enumerate(SERVICES))
anchors = ''.join(f'<span class="fa-anchor" id="{k}"></span>' for k, *_r in SERVICES)
slides = ''
for i, (k, t, img, tag, desc, how, cover) in enumerate(SERVICES):
    items = ''.join(f'<li><span class="fa-ci">{a}</span><span class="fa-cd">{b}</span></li>' for a, b in cover)
    slides += (f'<div class="fa-slide{" has-wide" if len(cover) > 5 else ""}" role="tabpanel" id="fa-panel-{k}" aria-labelledby="fa-tab-{k}" data-k="{k}"{"" if i == 0 else " hidden"}>'
               f'<div class="fa-main"><div class="fa-tag">{tag}</div><h2 class="fa-t">{t}</h2><p class="fa-p">{desc}</p>'
               f'<div class="fa-how"><span>Our approach</span><p>{how}</p></div></div>'
               f'<div class="fa-cover{" fa-cover--2" if len(cover) > 5 else ""}"><div class="fa-cover-k">What we cover</div><ul>{items}</ul></div></div>')
tabs = ''.join(f'<button type="button" class="fa-tab" role="tab" id="fa-tab-{k}" aria-controls="fa-panel-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span class="fa-tab-n">{i + 1:02d}</span><span class="fa-tab-t">{t}</span><span class="fa-tab-bar" aria-hidden="true"></span></button>' for i, (k, t, *_r) in enumerate(SERVICES))
ARROW = '<svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="{d}" stroke="currentColor" stroke-width="1.4"/></svg>'
section = f"""<section id="services" class="fa" aria-roledescription="carousel" aria-label="Our services">
{anchors}<div class="fa-bgs" aria-hidden="true">{bgs}</div><div class="fa-shade" aria-hidden="true"></div>
<div class="fa-inner">
<div class="fa-top"><span class="fa-eb">Our services</span><span class="fa-count" aria-live="polite"><b>01</b> / {N:02d}</span></div>
<div class="fa-slides">{slides}</div>
<div class="fa-foot"><div class="fa-index" role="tablist" aria-label="Services">{tabs}</div><div class="fa-nav"><button type="button" class="fa-arrow" data-dir="-1" aria-label="Previous service">{ARROW.format(d='M12.5 4 6.5 10l6 6')}</button><button type="button" class="fa-arrow" data-dir="1" aria-label="Next service">{ARROW.format(d='m7.5 4 6 6-6 6')}</button></div></div>
</div>
</section>"""

a = s.index('<nav aria-label="Our services"')
how = re.search(r'<section id="how"[\s\S]*?</section>', s)
s = s[:a] + section + s[how.end():]
if 'assets/home.js' not in s:
    s = s.replace('<script src="assets/motion.js" defer></script>', '<script src="assets/motion.js" defer></script>\n<script src="assets/home.js" defer></script>')
assert 'portal/login.html" style="display: inline-flex; align-items: center; min-height: 44px' not in s
assert 'id="how"' not in s and 'aria-label="Our services" style' not in s
open(PATH, 'w', encoding='utf-8').write(s)
print('financial-advisory rebuilt')

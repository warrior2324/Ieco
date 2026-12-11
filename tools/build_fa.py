"""Financial advisory (4 Dec 2026, rev 2): white introduction, the five services one after another, why I'ECO.
Removes the 'Our services' bar, the client-login box and the 'How we work' timeline.
Copy follows I'ECO's published Financial Advisory page (iecoinfo.com/financial-advisory); the one-line
explanations of each 'What we cover' item are plain-English definitions of those services.
Usage: python3 tools/build_fa.py <original financial-advisory.html> financial-advisory.html"""
import re, sys
PATH = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
s = open(PATH, encoding='utf-8').read()   # PATH: the page before this rebuild (has the services bar)
ST = 'https://aaaztuoofxpjszksaqhz.supabase.co/storage/v1/object/public/site/'

SERVICES = [
    ('debt', 'Debt advisory', 'https://images.unsplash.com/photo-1550935982-405e9d635774?auto=format&fit=crop&w=1600&q=80', "Structuring smart debt capital for today's complex debt market.",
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
    ('strategic', 'Strategic finance', 'https://images.unsplash.com/photo-1431540015161-0bf868a2d407?auto=format&fit=crop&w=1600&q=80', 'Long-term vision meets tactical execution.',
     'We help companies address the core financial issues shaping their future. From capital structure optimisation to scenario planning, we provide board-level strategic guidance rooted in data, market intelligence and decades of deal experience.',
     'We focus on real-world, executable strategies that align with current capital markets and long-term business objectives, guiding clients through transformation, uncertainty and opportunity.',
     [('Capital structure optimisation', 'The balance of debt and equity that supports your strategy at a sustainable cost of capital.'),
      ('Scenario planning', 'Testing plans against market, interest-rate and currency scenarios before decisions are made.'),
      ('Board-level strategic guidance', 'Independent advice to boards and shareholders on major financial decisions.'),
      ('Transformation and change', 'Support through growth, changes of ownership, uncertainty and new opportunities.')]),
    ('equity', 'Equity advisory', 'https://images.unsplash.com/photo-1770461846516-b7e5993a8e4f?auto=format&fit=crop&w=1600&q=80', 'Unconflicted insight on equity capital markets.',
     "We advise companies and shareholders on equity transactions including IPOs, private placements, rights issues and hybrid financings. We operate independently of underwriting banks, allowing us to focus solely on our clients' long-term strategic and valuation goals.",
     'Our team has deep experience in large-scale transactions across major global jurisdictions, ensuring the equity element of your capital strategy is well positioned and value-accretive.',
     [('Structuring and timing of equity issuances', 'Choosing the instrument, size and market window for an IPO, placement or rights issue.'),
      ('Public and private capital markets', 'Weighing a listing against private investors, and preparing for either route.'),
      ('Hybrid equity-debt solutions', 'Convertibles, preferred shares and other instruments that combine features of both.'),
      ('Alignment with long-term growth plans', 'Making sure each raise supports valuation and strategy, not only the immediate need.')]),
    ('ma', 'Mergers &amp; acquisitions', 'https://images.unsplash.com/photo-1514971126075-758e7d825812?auto=format&fit=crop&w=1600&q=80', 'Transaction leadership across the full M&amp;A lifecycle.',
     'We provide end-to-end M&amp;A advisory across buy-side, sell-side, joint ventures and public offers. Our team works across a broad range of industries and transaction sizes, always with a focus on value creation and deal certainty.',
     'Whether the opportunity is strategic or opportunistic, we support clients from deal sourcing through to closing with rigorous, independent guidance.',
     [('Mergers, acquisitions, divestitures and spin-offs', 'Buy-side and sell-side advice, from identifying targets or buyers to completion.'),
      ('Cross-border and complex deal structures', 'Transactions that span jurisdictions, currencies and regulatory regimes.'),
      ('Defence strategies and shareholder value', 'Advice to boards responding to unsolicited approaches, focused on maximising value.'),
      ('Rule 3 advisory under the UK Takeover Code', 'The independent advice a target board must obtain on an offer under Rule 3 of the Code.')]),
    ('restructuring', 'Restructuring &amp; special situations', 'https://images.unsplash.com/photo-1599648918348-0633970195d5?auto=format&fit=crop&w=1600&q=80', 'Guiding stakeholders through complexity and change.',
     'Our Financial Restructuring Group advises companies, boards, lenders and investors through challenging and transitional situations. From distressed assets to complex capital structure adjustments, we deliver value-maximising solutions with discretion and clarity.',
     'We work closely with sector teams and senior leadership on every mandate.',
     [('Capital structure redesign', 'Reshaping debt and equity to restore a sustainable balance sheet.'),
      ('Stakeholder negotiations', 'Building agreement between shareholders, lenders, creditors and management.'),
      ('Turnaround strategy and liquidity planning', 'Short-term cash control alongside a credible plan for recovery.'),
      ('Distressed M&amp;A and asset optimisation', 'Acquisitions, sales and disposals of assets under financial pressure.')]),
]
N = len(SERVICES)
SERIF = "font-family: 'Cormorant Garamond', Georgia, serif"
def eyebrow(text, color):
    return (f'<div style="width: 72px; height: 1px; background: {color}"></div>'
            f'<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: {color}; font-weight: 600">{text}</div>')

# ---- white introduction, from the old site's 'Global impact' and 'Track record' ----
intro = f"""<section id="overview" class="fa-intro" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 56px 88px; align-items: start" class="fa-intro-grid">
<div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('Global impact', '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Lasting value through tangible outcomes</h2></div>
<div style="display: flex; flex-direction: column; gap: 20px; padding-top: 34px">
<p style="margin: 0; font-size: 18px; line-height: 1.7; color: #46544A">We are committed to empowering our partners by driving efficiency, unlocking growth and delivering results that matter. Drawing on insight from developed international markets, we apply proven strategies and structures tailored to each client's objectives.</p>
<p style="margin: 0; font-size: 18px; line-height: 1.7; color: #46544A">Our specialists bring depth of expertise, financial acumen and industry foresight, helping businesses maximise performance, navigate complexity and realise their long-term vision. We do not just advise: we build lasting value through strategic execution and close alignment with our partners' goals.</p>
</div>
<ul class="fa-stats">
<li><span class="fa-stat-n">1,300+</span><span class="fa-stat-t">Advisory cases</span><span class="fa-stat-d">Across industries and asset classes</span></li>
<li><span class="fa-stat-n">150+</span><span class="fa-stat-t">Clients</span><span class="fa-stat-d">Public, private and institutional</span></li>
<li><span class="fa-stat-n">30+</span><span class="fa-stat-t">Global locations</span><span class="fa-stat-d">Where we have delivered results</span></li>
</ul>
</div>
</section>"""

# ---- the five services, one after another, alternating green and white ----
services = ''
for i, (k, t, img, tag, desc, how, cover) in enumerate(SERVICES):
    dark = i % 2 == 0
    items = ''.join(f'<li><span class="svc-ci">{a}</span><span class="svc-cd">{b}</span></li>' for a, b in cover)
    services += f"""<section id="{k}" class="svc {'svc--dark' if dark else 'svc--light'}{' svc--flip' if i % 2 else ''}">
<div class="svc-in">
<div class="svc-top"><figure class="svc-fig"><img src="{img}" alt="" loading="{'eager' if i == 0 else 'lazy'}"></figure>
<div class="svc-txt"><div class="svc-n">{i + 1:02d} <span>/ {N:02d}</span></div><div class="svc-tag">{tag}</div><h2 class="svc-t">{t}</h2><p class="svc-p">{desc}</p><div class="svc-how"><span>Our approach</span><p>{how}</p></div></div></div>
<div class="svc-cover"><div class="svc-cover-k">What we cover</div><ul class="svc-grid{' svc-grid--4' if len(cover) > 5 else ''}">{items}</ul></div>
</div>
</section>"""

# ---- why I'ECO (white), from the old site ----
WHY = [('Strategic connectivity', 'We maintain deep, long-standing relationships with capital providers, institutional investors and global financial networks. Our reach spans key markets and emerging economies, so we can connect clients efficiently with the right partners, whether the need is private capital, structured finance or cross-border expertise.'),
       ('Expertise without compromise', 'Our team brings sector-specific knowledge and disciplined execution to every engagement. As a fully independent firm, we provide clear, conflict-free advice, always aligned with our clients\' best interests, from listed corporates to sovereign entities.'),
       ('Proven under pressure', 'In stable and high-stakes environments alike, we have a consistent record of guiding businesses, investors and shareholders through critical financial decisions, combining technical excellence with market judgement when it matters most.')]
why = f"""<section id="why" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 56px">
<div style="display: flex; flex-direction: column; gap: 14px; max-width: 720px">{eyebrow("Why I'ECO", '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Independent, connected and proven</h2></div>
<ul class="why">{''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in WHY)}</ul>
</div>
</section>"""

a = s.index('<nav aria-label="Our services"')
howm = re.search(r'<section id="how"[\s\S]*?</section>', s)
s = s[:a] + '\n\n'.join([intro, services, why]) + s[howm.end():]
# Engage joins the green footer
s = s.replace('<section id="connect" style="background: #F4F6F3">', '<section id="connect" class="closing" style="background: #001501; color: #FFFFFF">')
c0 = s.index('<section id="connect"'); c1 = s.index('</section>', c0)
c = s[c0:c1]
c = re.sub(r'(<h2 style="[^"]*?)color: #001501', r'\1color: #FFFFFF', c, count=1).replace('color: #46544A', 'color: #C5D1C7')
c = c.replace('background: #001501; color: #FFFFFF; text-decoration: none', 'background: #FFFFFF; color: #001501; text-decoration: none')
c = c.replace('border: 1px solid #001501; color: #001501; text-decoration: none', 'border: 1px solid #FFFFFF; color: #FFFFFF; text-decoration: none')
s = s[:c0] + c + s[c1:]
assert 'id="how"' not in s and 'aria-label="Our services" style' not in s and 'class="closing"' in s
assert 'portal/login.html" style="display: inline-flex; align-items: center; min-height: 44px' not in s
open(OUT, 'w', encoding='utf-8').write(s)
print('financial-advisory rebuilt')

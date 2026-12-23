"""Financial advisory: a higher-level hero title and a 'Why I'ECO' section with an interactive triad.
Usage: python3 tools/build_fa_why.py financial-advisory.html [en|ru]"""
import re, sys
PATH = sys.argv[1]; LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
s = open(PATH, encoding='utf-8').read()
if LANG == 'en':
    TITLE = 'Solutions for every capital decision'
    EB, H2 = "Why I'ECO", 'Independent, connected and proven'
    LEAD = 'Three qualities, held together. Where they meet is where our clients get the best result.'
    C = ['Connected', 'Independent', 'Proven']
    ITEMS_OLD = [('Strategic connectivity', "We maintain deep, long-standing relationships with capital providers, institutional investors and global financial networks. Our reach spans key markets and emerging economies, so we can connect clients efficiently with the right partners, whether the need is private capital, structured finance or cross-border expertise."),
             ('Expertise without compromise', "Our team brings sector-specific knowledge and disciplined execution to every engagement. As a fully independent firm, we provide clear, conflict-free advice, always aligned with our clients' best interests, from listed corporates to sovereign entities."),
             ('Proven under pressure', 'In stable and high-stakes environments alike, we have a consistent record of guiding businesses, investors and shareholders through critical financial decisions, combining technical excellence with market judgement when it matters most.')]
    ITEMS = [('Strategic connectivity', 'We have spent years building relationships with banks, development lenders, funds and family offices across the markets we cover. When you work with us, you are introduced to the people who make the lending decisions, not handed a list of names.'),
             ('Expertise without compromise', 'We are not part of any bank and we have no product to sell you. Our only interest is the outcome you are trying to reach, so our advice is direct and honest, even when it is not what you hoped to hear.'),
             ('Proven under pressure', 'We have guided institutions through volatile markets, tight credit and difficult negotiations. We keep the process moving, we keep you informed, and we stay alongside you until the funds arrive.')]
    STATS = [('172', 'executed projects'), ('6', 'sectors of focus'), ('$258M', 'arranged across our five latest transactions')]
else:
    TITLE = 'Решения для каждого решения о капитале'
    EB, H2 = 'Почему I\'ECO', 'Независимые, со связями, с проверенным опытом'
    LEAD = 'Три качества, объединённые вместе. Там, где они пересекаются, клиенты получают лучший результат.'
    C = ['Связи', 'Независимость', 'Опыт']
    ITEMS_OLD = [('Стратегические связи', 'Мы поддерживаем глубокие долгосрочные отношения с поставщиками капитала, институциональными инвесторами и глобальными финансовыми сетями. Наш охват включает ключевые и развивающиеся рынки, поэтому мы быстро связываем клиентов с нужными партнёрами, будь то частный капитал, структурное финансирование или трансграничная экспертиза.'),
             ('Экспертиза без компромиссов', 'Наша команда привносит в каждый проект отраслевые знания и дисциплинированное исполнение. Как полностью независимая компания, мы даём ясные советы без конфликта интересов, всегда в интересах клиента, от публичных компаний до суверенных структур.'),
             ('Проверено в сложных условиях', 'И в стабильной, и в напряжённой обстановке мы последовательно сопровождаем компании, инвесторов и акционеров в ключевых финансовых решениях, сочетая техническое мастерство с рыночным суждением, когда это важнее всего.')]
    ITEMS = [('Стратегические связи', 'Годами мы выстраивали отношения с банками, институтами развития, фондами и семейными офисами на рынках, где работаем. Работая с нами, вы знакомитесь с людьми, которые принимают решения о финансировании, а не получаете список имён.'),
             ('Экспертиза без компромиссов', 'Мы не входим ни в один банк и не продаём вам продукты. Нас интересует только результат, к которому вы стремитесь, поэтому наши советы прямые и честные, даже если это не то, что вы надеялись услышать.'),
             ('Проверено в сложных условиях', 'Мы сопровождали институты на волатильных рынках, в периоды сжатия кредита и в сложных переговорах. Мы поддерживаем темп процесса, держим вас в курсе и остаёмся рядом, пока средства не поступят.')]
    STATS = [('172', 'реализованные проекты'), ('6', 'приоритетных отраслей'), ('$258 млн', 'привлечено в пяти последних сделках')]
s = re.sub(r'(<h1[^>]*>)[^<]*(</h1>)', lambda m: m.group(1) + TITLE + m.group(2), s, count=1)
HINT = 'Select a circle to read more' if LANG == 'en' else 'Выберите круг, чтобы узнать больше'
svg = ('<svg class="tw-svg" viewBox="0 0 600 540" role="group" aria-label="' + H2 + '">'
       + ''.join(f'<g class="tw-c{" on" if i == 0 else ""}" data-i="{i}" role="button" tabindex="0" aria-controls="tw-d{i}" aria-label="{ITEMS[i][0]}"><circle cx="{x}" cy="{y}" r="168" pathLength="1"/><text x="{tx}" y="{ty}" text-anchor="middle">{C[i]}</text></g>'
                 for i, (x, y, tx, ty) in enumerate([(300, 184.7, 300, 105.9), (208, 344, 135.5, 390.9), (392, 344, 464.5, 390.9)]))
       + '<path class="tw-core" d="M300 203.4A168 168 0 0 1 375.7 334.6A168 168 0 0 1 224.3 334.6A168 168 0 0 1 300 203.4Z"/><text class="tw-mark" x="300" y="299.9" text-anchor="middle">I\'ECO</text></svg>')
tabs = ''.join(f'<button type="button" class="tw-tab" role="tab" data-i="{i}" id="tw-t{i}" aria-selected="{"true" if i == 0 else "false"}" aria-controls="tw-d{i}"><span class="tw-tab-k">{C[i]}</span><b>{a}</b></button>' for i, (a, b) in enumerate(ITEMS))
panels = ''.join(f'<p class="tw-d{" on" if i == 0 else ""}" role="tabpanel" id="tw-d{i}" aria-labelledby="tw-t{i}"{"" if i == 0 else " aria-hidden=\"true\""}>{b}</p>' for i, (a, b) in enumerate(ITEMS))
stats = ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in STATS)
sec = f"""<section id="why" class="tw-sec" style="background: #FFFFFF; color: #001501">
<div class="tw-in">
<div class="tw-head"><div style="width: 72px; height: 1px; background: #0F6B45"></div><div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #0F6B45; font-weight: 600">{EB}</div><h2 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">{H2}</h2><p style="margin: 0; font-size: 18px; line-height: 1.65; color: #46544A">{LEAD}</p></div>
<div class="tw">{svg}<p class="tw-hint">{HINT}</p>
<div class="tw-tabs" role="tablist">{tabs}</div>
<div class="tw-panel">{panels}</div></div>
<ul class="tw-stats">{stats}</ul>
</div>
</section>"""
a = s.index('<section id="why"'); b = s.index('</section>', a) + len('</section>')
s = s[:a] + sec + s[b:]
if 'assets/fa-why.js' not in s:
    s = s.replace('</body>', '<script src="assets/fa-why.js" defer></script>\n</body>' if not PATH.startswith('ru/') else '<script src="../assets/fa-why.js" defer></script>\n</body>')
s = s.replace('<ul hidden></ul>', '')
open(PATH, 'w', encoding='utf-8').write(s)
print('FA why built', LANG)

"""Connect, rebuilt (11 Dec 2026): one routed contact card for six audiences, each with its own details,
a "what happens next" line, the firm's contact information, and shortcuts to the other front doors.
Replaces everything from the route cards to the end of #form, in both the static copy and the template.
Usage: python3 tools/build_connect.py connect.html [en|ru]"""
import re, sys, html as H

PATH = sys.argv[1]; LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
UP = '../' if PATH.startswith('ru/') else ''
E = lambda x: H.escape(x, quote=True)

if LANG == 'en':
    t = dict(
        hero_p='Tell us who you are and what you need. Your enquiry goes straight to the team that handles it.',
        eb='Contact', h='Start a conversation', p='Every enquiry is read by a member of our team and treated as strictly confidential.',
        info=[('Email', '<a href="mailto:service@iecoholdings.com">service@iecoholdings.com</a>'), ('Telephone', '<a href="tel:+442080508008">+44 20 8050 8008</a>'),
              ('Office', '100 Bishopsgate<br>London EC2N 4AG<br>United Kingdom'), ('Hours', 'Monday to Friday<br>09:00 to 17:00 UK time')],
        reg='I\'ECO Holdings Ltd · Registered in England No. 12148367 · AMLS Registration No. XPML00000153193',
        tabs=('Send a message', 'Book a call'), who='Who are you?', next='What happens next',
        aud=[
            ('financial_institution', 'Bank or financial institution', 'Raising debt, capital or trade finance',
             'We review your institution against the lenders and investors we work with, then a relationship manager arranges an introductory call.',
             [('Type of institution', ['Commercial bank', 'Development bank', 'Microfinance institution (MFI)', 'Non-bank financial institution (NBFI)', 'Leasing or factoring company', 'Islamic bank', 'Other']),
              ('Total assets (USD)', ['Under $500M', '$500M to $5B', 'Over $5B', 'Not sure']),
              ('Financing sought', ['Senior loan', 'Subordinated debt / Tier 2 capital', 'Trade finance line', 'Syndicated loan', 'Bond / note issuance', 'Sustainability-linked financing', 'Other']),
              ('Amount', ['Under $10M', '$10M to $25M', '$25M to $50M', '$50M to $100M', 'Over $100M', 'To be determined'])]),
            ('lender_investor', 'Lender or investor', 'Seeking pre-screened opportunities',
             'We record your mandate and share opportunities that match it, with full information under a confidentiality agreement.',
             [('Type of investor', ['Commercial bank', 'Development finance institution', 'Private credit fund', 'Asset manager', 'Family office', 'Other']),
              ('Preferred instruments', ['Senior debt', 'Subordinated or mezzanine', 'Trade finance', 'Equity', 'Any']),
              ('Typical ticket', ['Under $5M', '$5M to $25M', '$25M to $100M', 'Over $100M']),
              ('Regions of interest', ['Africa', 'CIS and Central Asia', 'Middle East', 'Latin America', 'Asia', 'Global'])]),
            ('corporate_client', 'Company or sponsor', 'Seeking advice, capital or a transaction',
             'A senior adviser reviews your situation and comes back with an initial view on structure, timing and the capital available.',
             [('Service', ['Debt advisory', 'Equity capital markets', 'Mergers and acquisitions', 'Restructuring', 'Strategic advisory']),
              ('Sector', ['Mining', 'Infrastructure', 'Real estate', 'Commodities', 'Energy', 'Financial services', 'Other']),
              ('Amount', ['Under $10M', '$10M to $50M', '$50M to $250M', 'Over $250M', 'To be determined']),
              ('Timing', ['Within 3 months', '3 to 12 months', 'Exploring options'])]),
            ('seed_investor', 'Seed partner', 'Interested in VECTOR and I\'ECO Capital',
             'We send you the seed brief and arrange a call with the founding team to walk through the platform.',
             [('Type of investor', ['Angel investor', 'Family office', 'Venture capital', 'Strategic investor', 'Other']),
              ('Interest', ['The VECTOR platform', 'I\'ECO Capital', 'Both']),
              ('First step', ['Receive the seed brief', 'A call with the founders', 'A platform demonstration'])]),
            ('existing_client', 'Existing client', 'A question about your mandate',
             'Your relationship manager replies directly. For documents and progress, the client portal is always open.',
             [('Topic', ['My mandate', 'Documents and reporting', 'Portal access', 'Something else'])]),
            ('other', 'Something else', 'Press, partnerships and careers',
             'We read every message and pass it to the right person.', []),
        ],
        pick='Choose one', opt='Optional',
        bk_h='Book an introductory call', bk_s='30 minutes, by video or telephone, with a senior adviser', bk_uk='UK time', bk_av='Available times',
        bk_r='Reason for the call', bk_rs=['Raising finance for my institution', 'Lending to or investing alongside I\'ECO', 'Advice on a transaction', 'Seed partnership in VECTOR', 'My existing mandate', 'Something else'],
        bk_p='Anything we should prepare?',
        doors_eb='Other ways in', doors=[
            ('Eligibility check', 'For banks and financial institutions: a two-minute check against the lenders we work with.', 'index.html#check', 'Start the check'),
            ('Client portal', 'For clients: every document, deal step and report in one place.', 'portal/login.html', 'Client login'),
            ('Seed brief', 'For prospective partners: what VECTOR is, what we are looking for and what partners receive.', 'money-management.html#seed', 'Read the brief')],
    )
else:
    t = dict(
        hero_p='Расскажите, кто вы и что вам нужно. Ваше обращение сразу попадёт к команде, которая им занимается.',
        eb='Контакты', h='Начните разговор', p='Каждое обращение читает сотрудник нашей команды, и оно остаётся строго конфиденциальным.',
        info=[('Email', '<a href="mailto:service@iecoholdings.com">service@iecoholdings.com</a>'), ('Телефон', '<a href="tel:+442080508008">+44 20 8050 8008</a>'),
              ('Офис', '100 Bishopsgate<br>London EC2N 4AG<br>Великобритания'), ('Часы работы', 'С понедельника по пятницу<br>с 09:00 до 17:00 по Лондону')],
        reg='I\'ECO Holdings Ltd · Зарегистрирована в Англии, № 12148367 · Регистрационный номер AMLS XPML00000153193',
        tabs=('Отправить сообщение', 'Забронировать звонок'), who='Кто вы?', next='Что будет дальше',
        aud=[
            ('financial_institution', 'Банк или финансовый институт', 'Привлечение долга, капитала или торгового финансирования',
             'Мы сопоставим ваш институт с кредиторами и инвесторами, с которыми работаем, а затем менеджер назначит вводный звонок.',
             [('Тип института', ['Коммерческий банк', 'Банк развития', 'Микрофинансовая организация (МФО)', 'Небанковская финансовая организация', 'Лизинговая или факторинговая компания', 'Исламский банк', 'Другое']),
              ('Совокупные активы (USD)', ['До $500 млн', 'От $500 млн до $5 млрд', 'Более $5 млрд', 'Не уверен(-а)']),
              ('Требуемое финансирование', ['Старший кредит', 'Субординированный долг / капитал второго уровня', 'Линия торгового финансирования', 'Синдицированный кредит', 'Выпуск облигаций / нот', 'Финансирование с привязкой к ESG', 'Другое']),
              ('Сумма', ['До $10 млн', 'От $10 до $25 млн', 'От $25 до $50 млн', 'От $50 до $100 млн', 'Более $100 млн', 'Пока не определена'])]),
            ('lender_investor', 'Кредитор или инвестор', 'Поиск предварительно отобранных возможностей',
             'Мы зафиксируем ваш мандат и будем предлагать подходящие возможности с полной информацией в рамках соглашения о конфиденциальности.',
             [('Тип инвестора', ['Коммерческий банк', 'Институт финансирования развития', 'Фонд частного кредита', 'Управляющая компания', 'Семейный офис', 'Другое']),
              ('Предпочтительные инструменты', ['Старший долг', 'Субординированный или мезонинный долг', 'Торговое финансирование', 'Акционерный капитал', 'Любые']),
              ('Типичный размер участия', ['До $5 млн', 'От $5 до $25 млн', 'От $25 до $100 млн', 'Более $100 млн']),
              ('Интересующие регионы', ['Африка', 'СНГ и Центральная Азия', 'Ближний Восток', 'Латинская Америка', 'Азия', 'Весь мир'])]),
            ('corporate_client', 'Компания или спонсор', 'Поиск консультации, капитала или сделки',
             'Старший консультант изучит вашу ситуацию и вернётся с первоначальным взглядом на структуру, сроки и доступный капитал.',
             [('Услуга', ['Долговой консалтинг', 'Рынки акционерного капитала', 'Слияния и поглощения', 'Реструктуризация', 'Стратегический консалтинг']),
              ('Отрасль', ['Горнодобывающая промышленность', 'Инфраструктура', 'Недвижимость', 'Сырьевые товары', 'Энергетика', 'Финансовые услуги', 'Другое']),
              ('Сумма', ['До $10 млн', 'От $10 до $50 млн', 'От $50 до $250 млн', 'Более $250 млн', 'Пока не определена']),
              ('Сроки', ['В течение 3 месяцев', 'От 3 до 12 месяцев', 'Изучаем варианты'])]),
            ('seed_investor', 'Посевной партнёр', 'Интерес к VECTOR и I\'ECO Capital',
             'Мы направим вам посевной меморандум и организуем звонок с командой основателей, чтобы показать платформу.',
             [('Тип инвестора', ['Бизнес-ангел', 'Семейный офис', 'Венчурный фонд', 'Стратегический инвестор', 'Другое']),
              ('Интерес', ['Платформа VECTOR', 'I\'ECO Capital', 'Оба направления']),
              ('Первый шаг', ['Получить посевной меморандум', 'Звонок с основателями', 'Демонстрация платформы'])]),
            ('existing_client', 'Действующий клиент', 'Вопрос по вашему мандату',
             'Ваш персональный менеджер ответит напрямую. Документы и ход работы всегда доступны в клиентском портале.',
             [('Тема', ['Мой мандат', 'Документы и отчётность', 'Доступ к порталу', 'Другое'])]),
            ('other', 'Другое', 'Пресса, партнёрства и карьера',
             'Мы читаем каждое сообщение и передаём его нужному сотруднику.', []),
        ],
        pick='Выберите вариант', opt='Необязательно',
        bk_h='Забронировать вводный звонок', bk_s='30 минут, по видеосвязи или телефону, со старшим консультантом', bk_uk='по Лондону', bk_av='Свободное время',
        bk_r='Тема звонка', bk_rs=['Привлечение финансирования для моего института', 'Кредитование или инвестиции вместе с I\'ECO', 'Консультация по сделке', 'Посевное партнёрство в VECTOR', 'Мой текущий мандат', 'Другое'],
        bk_p='Что нам подготовить к звонку?',
        doors_eb='Другие способы связи', doors=[
            ('Проверка соответствия', 'Для банков и финансовых институтов: двухминутная проверка по критериям кредиторов, с которыми мы работаем.', 'index.html#check', 'Начать проверку'),
            ('Клиентский портал', 'Для клиентов: все документы, этапы сделки и отчёты в одном месте.', 'portal/login.html', 'Вход для клиентов'),
            ('Посевной меморандум', 'Для потенциальных партнёров: что такое VECTOR, кого мы ищем и что получают партнёры.', 'money-management.html#seed', 'Читать меморандум')],
    )

ICON = {
    'financial_institution': '<path d="M3 9.5 12 4l9 5.5M5 10v8m4.7-8v8m4.6-8v8M19 10v8M3 20h18"/>',
    'lender_investor': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v10M9.3 9.4c0-1.3 1.2-2 2.7-2s2.8.8 2.8 2.1c0 2.8-5.5 1.6-5.5 4.6 0 1.3 1.2 2.2 2.8 2.2s2.8-.8 2.8-2"/>',
    'corporate_client': '<path d="M4 20V8l6-3v15M10 20V10l10 3v7M3 20h18M7 10v.5M7 14v.5M14 15v.5M17 15v.5"/>',
    'seed_investor': '<path d="M12 20v-7M12 13c0-4 3-6.5 7-6.5 0 4-3 6.5-7 6.5ZM12 15c0-3-2.3-5-5.5-5 0 3 2.3 5 5.5 5Z"/>',
    'existing_client': '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
    'other': '<path d="M4 6h16v10H8l-4 4V6Z"/>',
}

tiles = ''.join(
    f'<label class="ca-t"><input type="radio" name="persona" value="{k}"{" checked" if i == 0 else ""} data-next="{E(nx)}">'
    f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg><b>{n}</b><span>{d}</span></label>'
    for i, (k, n, d, nx, _) in enumerate(t['aud']))
sets = ''
for k, n, d, nx, fields in t['aud']:
    if not fields:
        continue
    inner = ''
    for j, (lab, opts) in enumerate(fields):
        fid = f'cx-{k}-{j}'
        inner += (f'<div class="ef"><label for="{fid}">{lab} <span class="opt">{t["opt"]}</span></label>'
                  f'<select id="{fid}" data-detail="{E(lab)}"><option value="">{t["pick"]}</option>'
                  + ''.join(f'<option>{E(o)}</option>' for o in opts) + '</select></div>')
    sets += f'<fieldset class="ca-d" data-for="{k}"{"" if k == t["aud"][0][0] else " hidden"}><legend class="sr">{n}</legend><div class="ef-grid">{inner}</div></fieldset>'

info = ''.join(f'<li><span>{a}</span><div>{b}</div></li>' for a, b in t['info'])
doors = ''.join(f'<a class="ca-door" href="{UP if h.startswith("portal/") else ""}{h}"><b>{a}</b><span>{d}</span><em>{c}</em></a>' for a, d, h, c in t['doors'])

s = open(PATH, encoding='utf-8').read()


def rebuild(chunk):
    """chunk: the HTML from the route cards to the end of #form. Keeps the existing contact card's
    contact fields, booking block, consent and confirmation; swaps the persona select for the tiles."""
    card = re.search(r'<div class="cx-card">.*?</div>\s*</div>\s*</section>', chunk, re.S).group(0)
    card = card[:card.rindex('</div>')]; card = card[:card.rindex('</div>')]  # strip the two closing wrappers
    # tabs text
    card = re.sub(r'(data-mode="message"[^>]*>)[^<]*', lambda m: m.group(1) + t['tabs'][0], card)
    card = re.sub(r'(data-mode="booking"[^>]*>)[^<]*', lambda m: m.group(1) + t['tabs'][1], card)
    # drop the persona select
    card = re.sub(r'<div class="ef">\s*<label for="cx-persona">.*?</select>\s*<span class="ef-err" data-err="persona"></span>\s*</div>', '', card, flags=re.S)
    who = (f'<div class="ca-who"><div class="cx-k">{t["who"]}</div><div class="ca-ts" role="radiogroup" aria-label="{E(t["who"])}">{tiles}</div>'
           f'<span class="ef-err" data-err="persona"></span>'
           f'<p class="ca-next" aria-live="polite"><b>{t["next"]}</b><span>{t["aud"][0][3]}</span></p>{sets}</div>')
    # booking: a real calendar, placed straight after the audience tiles
    m = re.search(r'<div class="cx-book"[^>]*>.*?<div class="hp"', card, re.S)
    if m:
        card = card.replace(m.group(0), '<div class="hp"', 1)
    book = (f'<div class="cx-book" hidden><div class="cb-head"><b>{t["bk_h"]}</b><span>{t["bk_s"]}</span></div>'
            f'<div class="cb-grid"><div class="cb-cal"><div class="cb-ch"><b class="cx-month"></b><span>{t["bk_uk"]}</span></div><div class="cx-days" role="group" aria-label="{E(t["bk_h"])}"></div></div>'
            f'<div class="cb-times"><div class="cb-th"><span>{t["bk_av"]}</span><b class="cx-dayl"></b></div><div class="cx-times" role="group" aria-label="{E(t["bk_av"])}"></div></div></div>'
            f'<p class="cx-state" aria-live="polite" hidden></p><p class="cx-pick" aria-live="polite" hidden></p><span class="ef-err" data-err="slot"></span>'
            f'<div class="ef-grid"><div class="ef"><label for="cx-reason">{t["bk_r"]}</label><select id="cx-reason" data-detail="{E(t["bk_r"])}"><option value="">{t["pick"]}</option>'
            + ''.join(f'<option>{E(o)}</option>' for o in t['bk_rs']) +
            f'</select></div><div class="ef"><label for="cx-topic">{t["bk_p"]} <span class="opt">{t["opt"]}</span></label><input id="cx-topic" name="topic" type="text" maxlength="300"></div></div></div>')
    card = card.replace('<form class="cx-form" novalidate>', '<form class="cx-form" novalidate>' + who + book, 1)
    return f"""<section id="form" class="closing cx-sec ca-sec" style="background: #001501; color: #FFFFFF">
<div class="cx ca">
<div class="cx-intro ca-intro">
<div style="width: 72px; height: 1px; background: #20CE88"></div>
<div class="cx-eb">{t['eb']}</div>
<h2 class="cx-h">{t['h']}</h2>
<p class="cx-p">{t['p']}</p>
<ul class="ca-info">{info}</ul>
<p class="ca-reg">{t['reg']}</p>
</div>
{card}
</div>
</div>
</section>

<section class="ca-doors-sec" aria-label="{E(t['doors_eb'])}" style="background: #FFFFFF">
<div class="ca-doors-w"><div class="ca-doors-eb">{t['doors_eb']}</div><div class="ca-doors">{doors}</div></div>
</section>"""


count = 0
while True:
    a = s.find('<section aria-label="Choose your route"')
    if a < 0:
        a = s.find('<section aria-label="Выберите подходящий вариант"')
    if a < 0:
        a = s.find('<section id="form" class="closing cx-sec" style')
        if a < 0:
            break
    b = s.index('</section>', s.index('<section id="form"', a)) + len('</section>')
    s = s[:a] + rebuild(s[a:b]) + s[b:]
    count += 1
# hero line
s = re.sub(r'(<h1[^>]*>[^<]*</h1>\s*<p[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + t['hero_p'] + m.group(2), s)
open(PATH, 'w', encoding='utf-8').write(s)
print('connect built', LANG, count, 'copies')

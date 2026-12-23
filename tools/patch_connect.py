"""Connect page, 14 Dec: a calm first screen. The visitor chooses how to reach us; the form opens only then.
Contact details sit in a slim strip, and an investor FAQ closes the page. Works on the built page, once.
Usage: python3 tools/patch_connect.py connect.html en | python3 tools/patch_connect.py ru/connect.html ru"""
import re, sys
PATH, LANG = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'en')
UP = '../' if PATH.startswith('ru/') else ''
s = open(PATH, encoding='utf-8').read()
if 'cn-opts' in s:
    print('already patched', PATH); sys.exit(0)
EN = LANG == 'en'
S = {
    'h': 'How would you like to reach us?' if EN else 'Как вам удобнее связаться с нами?',
    'p': 'Choose whichever suits you. Every enquiry is read by a member of our team and treated as strictly confidential.' if EN else 'Выберите удобный способ. Каждое обращение читает сотрудник нашей команды, и оно остаётся строго конфиденциальным.',
    'o1': ('Send a message', 'Write to us, and the right person replies.') if EN else ('Написать сообщение', 'Напишите нам, и вам ответит нужный специалист.'),
    'o2': ('Book a call', 'Thirty minutes with a senior adviser, at a time you choose.') if EN else ('Назначить звонок', 'Тридцать минут со старшим консультантом в удобное для вас время.'),
    'o3': ('Email us', 'service@iecoholdings.com') if EN else ('Написать на почту', 'service@iecoholdings.com'),
    'more': 'Add details' if EN else 'Добавить детали', 'opt': 'Optional' if EN else 'Необязательно',
    'faq_eb': 'Questions' if EN else 'Вопросы', 'faq_h': 'Investor questions, answered' if EN else 'Ответы на вопросы инвесторов',
    'faq_p': 'The questions we are asked most often. If yours is not here, send us a message.' if EN else 'Вопросы, которые нам задают чаще всего. Если вашего здесь нет, напишите нам.',
}
FAQ_EN = [
    ('What does I\'ECO do?', 'I\'ECO Holdings is an independent financial advisory firm. We arrange debt and capital for banks and financial institutions, and advise companies and sponsors on debt, equity, mergers and acquisitions and restructuring, in emerging and frontier markets worldwide.'),
    ('Who do you work with?', 'Banks, asset managers and sovereign entities seeking funding; lenders and investors seeking pre-screened opportunities; and companies and sponsors in sectors such as mining, infrastructure, real estate, commodities and energy.'),
    ('What is I\'ECO Capital?', 'I\'ECO Capital is a global macro fund in formation. It has two desks: a futures desk trading CME micro futures on equity indices, interest rates, currencies, energy and metals, and a digital assets desk trading Bitcoin, Ether and Solana futures listed on CME. It does not currently manage third-party capital.'),
    ('Who can become a seed partner?', 'The seed partnership is directed only at investment professionals and certified high-net-worth or sophisticated investors. You register interest, we send the seed brief and arrange a call with the founding team, and the full terms are shared in writing under a confidentiality agreement.'),
    ('What do seed partners receive?', 'Founding terms, priority capacity as the fund grows, direct access to the team, a private client portal, early sight of the tools we build and independent reporting. Further benefits are discussed in confidence with each partner and recorded in the offering documents.'),
    ('How will investors’ assets be protected?', 'As planned for launch, assets will be held in segregated accounts with an independent custodian. An independent administrator will value the fund every month and an auditor will examine the accounts every year. The people who trade can place orders, but cannot move cash.'),
    ('What reporting will partners receive?', 'A capital account statement and NAV every month from the independent administrator, an investor letter every quarter and audited financial statements every year. Each one is also kept in your client portal.'),
    ('What is VECTOR?', 'VECTOR is the platform I\'ECO Capital runs on, built in-house. It brings research, risk control and a complete record of every decision into one environment, and it enforces the risk limits on every order. It is demonstrated to qualified partners in person.'),
    ('What is the client portal, and who can use it?', 'A private, secure place for each partner and client: deal progress, reporting and documents, your timeline and direct messaging with your contact. Access is by invitation only, using your own email address and a one-time code.'),
    ('Is my enquiry confidential?', 'Yes. Every enquiry is read by a member of our team and treated as strictly confidential. How we handle personal data is set out in our Privacy Policy.'),
    ('Where is I\'ECO based, and how is it registered?', 'I\'ECO Holdings Ltd is registered in England, No. 12148367, with its office at 100 Bishopsgate, London EC2N 4AG. Its anti-money-laundering supervision registration is No. XPML00000153193. Office hours are Monday to Friday, 09:00 to 17:00 UK time.'),
]
FAQ_RU = [
    ('Чем занимается I\'ECO?', 'I\'ECO Holdings является независимой финансовой консалтинговой компанией. Мы привлекаем долговое финансирование и капитал для банков и финансовых институтов, а также консультируем компании и спонсоров по вопросам долга, акционерного капитала, слияний и поглощений и реструктуризации на развивающихся рынках по всему миру.'),
    ('С кем вы работаете?', 'С банками, управляющими активами и суверенными структурами, которым нужно финансирование; с кредиторами и инвесторами, которые ищут предварительно отобранные возможности; с компаниями и спонсорами в таких отраслях, как горнодобывающая промышленность, инфраструктура, недвижимость, сырьевые товары и энергетика.'),
    ('Что такое I\'ECO Capital?', 'I\'ECO Capital представляет собой глобальный макрофонд на стадии формирования. У него два деска: фьючерсный деск торгует микрофьючерсами CME на фондовые индексы, процентные ставки, валюты, энергоносители и металлы, а деск цифровых активов торгует фьючерсами на биткоин, эфир и Solana, которые обращаются на CME. Сейчас фонд не управляет капиталом третьих лиц.'),
    ('Кто может стать посевным инвестором?', 'Посевное партнёрство адресовано только профессиональным инвесторам, а также сертифицированным состоятельным или опытным инвесторам. Вы регистрируете интерес, мы направляем краткое описание и согласуем звонок с командой основателей, а полные условия передаём письменно после подписания соглашения о конфиденциальности.'),
    ('Что получают посевные инвесторы?', 'Условия для основателей, приоритетный доступ к ёмкости фонда по мере его роста, прямой контакт с командой, закрытый клиентский портал, ранний доступ к инструментам, которые мы создаём, и независимую отчётность. Дополнительные преимущества обсуждаются с каждым партнёром конфиденциально и закрепляются в документах размещения.'),
    ('Как будут защищены активы инвесторов?', 'Согласно плану запуска, активы будут храниться на сегрегированных счетах у независимого кастодиана. Независимый администратор будет оценивать фонд каждый месяц, а аудитор проверять отчётность каждый год. Те, кто торгует, могут выставлять заявки, но не могут перемещать денежные средства.'),
    ('Какую отчётность будут получать партнёры?', 'Ежемесячно: выписку по счёту капитала и стоимость чистых активов от независимого администратора. Ежеквартально: письмо инвесторам. Ежегодно: аудированную финансовую отчётность. Все документы также хранятся в вашем клиентском портале.'),
    ('Что такое VECTOR?', 'VECTOR представляет собой платформу, на которой работает I\'ECO Capital. Её создала наша команда. Она объединяет исследования, контроль рисков и полную запись каждого решения в одной среде и применяет лимиты риска к каждой заявке. Мы показываем её квалифицированным партнёрам лично.'),
    ('Что такое клиентский портал и кто может им пользоваться?', 'Это закрытое защищённое пространство для каждого партнёра и клиента: ход сделок, отчётность и документы, ваш календарь и прямая переписка с вашим контактом. Доступ только по приглашению, по вашему адресу электронной почты и одноразовому коду.'),
    ('Конфиденциально ли моё обращение?', 'Да. Каждое обращение читает сотрудник нашей команды, и оно остаётся строго конфиденциальным. Порядок обработки персональных данных изложен в Политике конфиденциальности.'),
    ('Где находится I\'ECO и как она зарегистрирована?', 'I\'ECO Holdings Ltd зарегистрирована в Англии, № 12148367, офис: 100 Bishopsgate, London EC2N 4AG. Регистрационный номер в системе надзора за противодействием отмыванию денег: XPML00000153193. Мы работаем с понедельника по пятницу, с 09:00 до 17:00 по лондонскому времени.'),
]
FAQ = FAQ_EN if EN else FAQ_RU

def patch_form(sec, first):
    sec = re.sub(r'(<h2 class="cx-h"[^>]*>)[^<]*(</h2>)', lambda m: m.group(1) + S['h'] + m.group(2), sec, count=1)
    sec = re.sub(r'(<p class="cx-p"[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + S['p'] + m.group(2), sec, count=1)
    info, reg = re.search(r'<ul class="ca-info">.*?</ul>', sec, re.S).group(0), re.search(r'<p class="ca-reg">.*?</p>', sec, re.S).group(0)
    sec = sec.replace(info, '').replace(reg, '')
    opts = (f'<div class="cn-opts"><button type="button" class="cn-opt" data-open="message" aria-expanded="false"><b>{S["o1"][0]}</b><span>{S["o1"][1]}</span>{ARW}</button>'
            f'<button type="button" class="cn-opt" data-open="booking" aria-expanded="false"><b>{S["o2"][0]}</b><span>{S["o2"][1]}</span>{ARW}</button>'
            f'<a class="cn-opt" href="mailto:service@iecoholdings.com"><b>{S["o3"][0]}</b><span>{S["o3"][1]}</span>{ARW}</a></div>')
    assert '<div class="cx-card">' in sec
    sec = sec.replace('<div class="cx-card">', opts + '<div class="cx-card cn-card" hidden>', 1)
    first_fs = sec.index('<fieldset class="ca-d"')
    sec = sec[:first_fs] + f'<button type="button" class="cn-more" aria-expanded="false"><span class="cn-more-i" aria-hidden="true"></span>{S["more"]} <em>{S["opt"]}</em></button>' + sec[first_fs:]
    last = sec.rindex('</div>')
    return sec[:last] + f'<div class="cn-info">{info}{reg}</div>' + sec[last:]

ARW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
qa = ''.join(f'<details class="fq"><summary><span>{q}</span><i aria-hidden="true"></i></summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))
faq = f"""<section id="faq" class="fq-sec" style="background: #FFFFFF; color: #001501">
<div class="fq-in"><div class="fq-head"><div style="width: 72px; height: 1px; background: #0F6B45"></div><div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #0F6B45; font-weight: 600">{S['faq_eb']}</div><h2 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 48px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">{S['faq_h']}</h2><p style="margin: 0; font-size: 17px; line-height: 1.65; color: #46544A">{S['faq_p']}</p></div>
<div class="fq-list">{qa}</div></div>
</section>

"""
out, pos, n = '', 0, 0
while True:
    a = s.find('<section id="form"', pos)
    if a < 0: break
    b = s.index('</section>', a)
    out += s[pos:a] + patch_form(s[a:b], n == 0); pos = b; n += 1
s = out + s[pos:]
s = s.replace('<section class="ca-doors-sec"', faq + '<section class="ca-doors-sec"')
print('copies patched:', n)
if 'assets/connect.js' not in s:
    s = s.replace('</body>', f'<script src="{UP}assets/connect.js" defer></script>\n</body>')
open(PATH, 'w', encoding='utf-8').write(s)
print('connect patched', PATH)

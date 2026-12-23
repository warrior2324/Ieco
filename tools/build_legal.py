"""Privacy Policy and Terms and Conditions, in English and Russian.

    python3 tools/build_legal.py && python3 tools/finish.py

The pages borrow the header and footer of what-we-do.html, so the navigation stays in step with the
rest of the site. The wording below describes what the site actually does (its forms, the booking
calendar, the newsletter, the seed partner registration and the client portal) and should be read by
the firm's lawyer before launch: retention periods and regulatory statements are the firm's to confirm."""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATED = {'en': '14 December 2026', 'ru': '14 декабря 2026 г.'}
CO = "I\'ECO Holdings Ltd"

PRIVACY = {
'en': ('Privacy Policy', 'How I\'ECO Holdings collects, uses and protects personal information on this website, in its forms and in the client portal.', [
    ('Who we are', [
        f'{CO} (“I\'ECO”, “we”) is a company registered in England and Wales under number 12148367, with its registered office at 100 Bishopsgate, London EC2N 4AG, United Kingdom. I\'ECO is the controller of the personal information described in this policy.',
        'Questions about this policy, or requests to exercise your rights, can be sent to service@iecoholdings.com or by post to the address above.']),
    ('What we collect, and when', [
        'We collect only what you give us, plus the minimum technical information needed to run the site securely.',
        ['Enquiries and eligibility checks: your name, organisation, role, work email, telephone number, country, the type of institution you represent, the financing you are looking for and anything you write in your message.',
         'Call bookings: your name, email, the time you choose and the subject you want to discuss.',
         'Insight subscription: your email address, your language and the topics you ask to hear about.',
         'I\'ECO Capital seed partner registration: your name, organisation, work email, telephone number, country of residence, the type of investor you are, what you are interested in, and the investor category you confirm applies to you.',
         'Client portal: your sign-in email, your organisation’s profile, the documents and answers you upload, messages exchanged with our team and a record of activity on your account.',
         'Technical information: your IP address, browser type and the pages requested, kept in server logs for security and fault-finding.'],
        'We do not buy personal information, and we do not use advertising or tracking technology on this site.']),
    ('Why we use it, and our legal basis', [
        ['To answer your enquiry and assess whether we can help: our legitimate interest in responding to people who contact us, and steps taken at your request before entering into a contract.',
         'To arrange and hold a call you have booked: steps taken at your request.',
         'To send you Insight by email: your consent, which you can withdraw at any time using the link in any email or by writing to us.',
         'To register seed partner interest in I\'ECO Capital and confirm that communications about the fund reach only those entitled to receive them: our legal obligations under financial promotion rules, and our legitimate interest in engaging with professional investors.',
         'To take on and serve clients, including identity and anti-money-laundering checks: performance of our contract with you and our legal obligations.',
         'To keep the site and the portal secure: our legitimate interest in protecting our systems and our clients.'],
        'We do not use your information for automated decisions that have legal or similarly significant effects.']),
    ('Who we share it with', [
        'We share personal information only with those who need it to provide our services:',
        ['service providers who host the website, the database, file storage, sign-in and email delivery on our behalf, under contracts that require them to protect it and to act only on our instructions;',
         'our professional advisers, such as lawyers, auditors and insurers, where necessary;',
         'lenders, investors or fund service providers, but only as part of a mandate or subscription you have asked us to pursue, and only with your knowledge;',
         'regulators, courts and law enforcement where the law requires it.'],
        'We never sell personal information.']),
    ('Transfers outside the United Kingdom', [
        'Some of our service providers store or process information outside the United Kingdom. Where that happens we rely on a UK adequacy decision or on approved contractual safeguards, such as the International Data Transfer Agreement, so that your information keeps an equivalent level of protection.']),
    ('How long we keep it', [
        ['Enquiries, eligibility checks and call bookings that do not lead to an engagement: up to two years from our last contact.',
         'Insight subscriptions: until you unsubscribe.',
         'Seed partner registrations: for as long as discussions continue and up to two years afterwards, unless you become an investor.',
         'Client and investor records, including identity checks: for the duration of the relationship and for at least five years after it ends, as anti-money-laundering rules require.',
         'Server logs: up to twelve months.'],
        'After these periods the information is deleted or made anonymous.']),
    ('How we protect it', [
        'Information sent through this site is encrypted in transit. Access to our database is restricted by role, forms are processed on our servers rather than in your browser, and the client portal is available only to invited users who sign in. No system is perfectly secure, and if a breach affecting you were to occur we would tell you and the regulator as the law requires.']),
    ('Your rights', [
        'Under UK data protection law you can ask us to: confirm what we hold about you and give you a copy; correct it; delete it; restrict or object to how we use it; and move it to another provider. Where we rely on consent, you can withdraw it at any time.',
        'To exercise any of these rights, write to service@iecoholdings.com. We will reply within one month. If you are unhappy with our response you can complain to the Information Commissioner’s Office at ico.org.uk.']),
    ('Cookies and similar storage', [
        'The public pages of this site do not set advertising or analytics cookies. We count page visits with a privacy-friendly statistics service from our hosting provider, which uses no cookies and does not identify or follow individual visitors. The client portal stores a sign-in token in your browser so that you stay signed in; it is removed when you sign out. Our hosting provider may set strictly necessary cookies for security.']),
    ('Changes to this policy', [
        'We will update this page when our practices change, and the date below will show when it was last revised. Material changes will be notified to clients and subscribers by email.']),
]),
'ru': ('Политика конфиденциальности', 'Как I\'ECO Holdings собирает, использует и защищает персональные данные на этом сайте, в формах и в клиентском портале.', [
    ('Кто мы', [
        f'{CO} («I\'ECO», «мы») является компанией, зарегистрированной в Англии и Уэльсе под номером 12148367, с зарегистрированным офисом по адресу: 100 Bishopsgate, London EC2N 4AG, Великобритания. I\'ECO является оператором (контролёром) персональных данных, описанных в этой политике.',
        'Вопросы по этой политике и запросы о реализации ваших прав можно направлять на service@iecoholdings.com или почтой по указанному адресу.']),
    ('Какие данные мы собираем и когда', [
        'Мы собираем только то, что вы сами нам сообщаете, а также минимум технической информации, необходимой для безопасной работы сайта.',
        ['Обращения и проверка соответствия: ваше имя, организация, должность, рабочий email, телефон, страна, тип организации, которую вы представляете, параметры искомого финансирования и текст вашего сообщения.',
         'Запись на звонок: ваше имя, email, выбранное время и тема разговора.',
         'Подписка на аналитику: ваш email, язык и интересующие вас темы.',
         'Регистрация посевных партнёров I\'ECO Capital: ваше имя, организация, рабочий email, телефон, страна проживания, тип инвестора, предмет интереса и категория инвестора, которую вы подтверждаете.',
         'Клиентский портал: email для входа, профиль вашей организации, загруженные документы и ответы, переписка с нашей командой и журнал действий в вашей учётной записи.',
         'Техническая информация: IP-адрес, тип браузера и запрошенные страницы; хранится в журналах сервера для целей безопасности и устранения неполадок.'],
        'Мы не покупаем персональные данные и не используем на этом сайте рекламные или отслеживающие технологии.']),
    ('Зачем мы используем данные и на каком основании', [
        ['Чтобы ответить на ваше обращение и оценить, можем ли мы помочь: наш законный интерес отвечать тем, кто к нам обращается, и действия по вашему запросу до заключения договора.',
         'Чтобы организовать и провести звонок, на который вы записались: действия по вашему запросу.',
         'Чтобы направлять вам аналитику по email: ваше согласие, которое можно отозвать в любой момент по ссылке в любом письме или написав нам.',
         'Чтобы зарегистрировать интерес посевных партнёров к I\'ECO Capital и убедиться, что сообщения о фонде получают только те, кто вправе их получать: наши юридические обязанности по правилам о финансовой рекламе и наш законный интерес взаимодействовать с профессиональными инвесторами.',
         'Чтобы принимать и обслуживать клиентов, включая проверку личности и процедуры противодействия отмыванию денег: исполнение договора с вами и наши юридические обязанности.',
         'Чтобы обеспечивать безопасность сайта и портала: наш законный интерес защищать наши системы и наших клиентов.'],
        'Мы не используем ваши данные для автоматизированных решений, имеющих юридические или сопоставимые по значимости последствия.']),
    ('Кому мы передаём данные', [
        'Мы передаём персональные данные только тем, кому они необходимы для оказания наших услуг:',
        ['поставщикам услуг, которые по нашему поручению обеспечивают хостинг сайта, базу данных, хранение файлов, вход в систему и доставку писем, на основании договоров, обязывающих их защищать данные и действовать только по нашим указаниям;',
         'нашим профессиональным консультантам, таким как юристы, аудиторы и страховщики, когда это необходимо;',
         'кредиторам, инвесторам или сервисным компаниям фонда, но только в рамках мандата или подписки, о которых вы нас попросили, и только с вашего ведома;',
         'регуляторам, судам и правоохранительным органам, когда этого требует закон.'],
        'Мы никогда не продаём персональные данные.']),
    ('Передача данных за пределы Великобритании', [
        'Некоторые наши поставщики услуг хранят или обрабатывают данные за пределами Великобритании. В таких случаях мы опираемся на решение Великобритании об адекватности защиты либо на утверждённые договорные гарантии, такие как International Data Transfer Agreement, чтобы ваши данные сохраняли равноценный уровень защиты.']),
    ('Как долго мы храним данные', [
        ['Обращения, проверки соответствия и записи на звонок, не приведшие к сотрудничеству: до двух лет с момента последнего контакта.',
         'Подписка на аналитику: до тех пор, пока вы не отпишетесь.',
         'Регистрации посевных партнёров: пока продолжаются переговоры и до двух лет после их завершения, если вы не стали инвестором.',
         'Данные клиентов и инвесторов, включая проверку личности: в течение всего срока отношений и не менее пяти лет после их окончания, как требуют правила противодействия отмыванию денег.',
         'Журналы сервера: до двенадцати месяцев.'],
        'По истечении этих сроков данные удаляются или обезличиваются.']),
    ('Как мы защищаем данные', [
        'Данные, отправляемые через этот сайт, шифруются при передаче. Доступ к нашей базе данных ограничен по ролям, формы обрабатываются на наших серверах, а не в вашем браузере, а клиентский портал доступен только приглашённым пользователям после входа. Ни одна система не защищена абсолютно, и если произойдёт утечка, затрагивающая вас, мы сообщим вам и регулятору в порядке, установленном законом.']),
    ('Ваши права', [
        'Согласно законодательству Великобритании о защите данных вы вправе попросить нас: подтвердить, какие данные о вас мы храним, и предоставить их копию; исправить их; удалить их; ограничить их использование или возразить против него; передать их другому поставщику. Если мы опираемся на согласие, вы можете отозвать его в любой момент.',
        'Чтобы воспользоваться этими правами, напишите на service@iecoholdings.com. Мы ответим в течение одного месяца. Если наш ответ вас не устроит, вы можете подать жалобу в Управление Комиссара по информации Великобритании (Information Commissioner’s Office) на сайте ico.org.uk.']),
    ('Файлы cookie и аналогичные технологии', [
        'Публичные страницы сайта не устанавливают рекламные или аналитические файлы cookie. Мы считаем посещения страниц с помощью сервиса статистики нашего хостинг-провайдера, который не использует файлы cookie и не идентифицирует и не отслеживает отдельных посетителей. Клиентский портал сохраняет в вашем браузере токен входа, чтобы вам не приходилось входить повторно; он удаляется при выходе. Наш хостинг-провайдер может устанавливать строго необходимые файлы cookie в целях безопасности.']),
    ('Изменения этой политики', [
        'Мы будем обновлять эту страницу при изменении нашей практики; дата ниже показывает, когда она была пересмотрена в последний раз. О существенных изменениях мы сообщим клиентам и подписчикам по email.']),
]),
}

TERMS = {
'en': ('Terms and Conditions', 'The terms on which I\'ECO Holdings makes this website, its forms and its client portal available.', [
    ('About these terms', [
        f'This website is operated by {CO}, a company registered in England and Wales under number 12148367, with its registered office at 100 Bishopsgate, London EC2N 4AG (AMLS Registration No. XPML00000153193). By using the site you accept these terms. If you do not accept them, please do not use the site.']),
    ('Information only', [
        'The content of this site is general information about I\'ECO and its services. It is not legal, tax, investment or financial advice, and you should not rely on it in place of advice from a qualified professional. We take care to keep the site accurate and current, but we give no warranty that it is complete or free from error.']),
    ('No offer', [
        'Nothing on this site is an offer, invitation or solicitation to buy or sell any security or other investment, or to enter into any transaction. Any engagement with I\'ECO is governed solely by a written agreement signed by both parties.']),
    ('I\'ECO Capital', [
        'I\'ECO Capital is in formation and does not currently manage third-party capital. The I\'ECO Capital pages describe a fund that is being established; its structure, service providers and timing are plans and may change.',
        'Those pages are directed only at investment professionals and at certified high-net-worth or sophisticated investors, and only in jurisdictions where such communications are lawful. They are not directed at retail investors. Any investment will be made solely on the basis of the fund’s offering documents, and capital invested in a fund is at risk.']),
    ('Forms, bookings and subscriptions', [
        'When you use a form, book a call or subscribe to Insight, you confirm that the information you give is accurate and that you are entitled to give it. Submitting a form does not create a client relationship: that begins only when an engagement letter or subscription document is signed. How we handle your information is set out in our Privacy Policy.']),
    ('Client portal', [
        'The client portal is available by invitation only. You are responsible for keeping your sign-in details secure, for the accuracy of the information and documents you upload, and for telling us promptly if you believe your account has been accessed by someone else. Information in the portal is confidential and is provided for your use alone.']),
    ('Insight', [
        'Insight articles are market commentary, written as at the date shown. They are not investment research or recommendations, and views may change without notice.']),
    ('Intellectual property', [
        'The site, its text, design, graphics and software, including the VECTOR name and platform, belong to I\'ECO or its licensors. You may view and print pages for your own reference. You may not copy, republish or use the content commercially without our written permission.']),
    ('Links and third-party services', [
        'Where the site links to, or relies on, services operated by others, we are not responsible for their content, availability or privacy practices.']),
    ('Our liability', [
        'To the extent permitted by law, I\'ECO is not liable for any loss arising from use of, or reliance on, this site, or from its being unavailable. Nothing in these terms excludes or limits liability that cannot be excluded or limited under English law, including liability for fraud or for death or personal injury caused by negligence.']),
    ('Changes', [
        'We may change the site and these terms at any time. The date below shows when these terms were last revised.']),
    ('Governing law', [
        'These terms are governed by the law of England and Wales, and the courts of England and Wales have exclusive jurisdiction over any dispute arising from them or from use of the site.',
        'Questions about these terms can be sent to service@iecoholdings.com.']),
]),
'ru': ('Условия использования', 'Условия, на которых I\'ECO Holdings предоставляет доступ к этому сайту, его формам и клиентскому порталу.', [
    ('Об этих условиях', [
        f'Этот сайт принадлежит {CO}, компании, зарегистрированной в Англии и Уэльсе под номером 12148367, с зарегистрированным офисом по адресу: 100 Bishopsgate, London EC2N 4AG (регистрационный номер AMLS XPML00000153193). Используя сайт, вы принимаете эти условия. Если вы с ними не согласны, пожалуйста, не используйте сайт.']),
    ('Только информация', [
        'Содержание сайта представляет собой общую информацию об I\'ECO и её услугах. Оно не является юридической, налоговой, инвестиционной или финансовой консультацией, и на него не следует полагаться вместо консультации квалифицированного специалиста. Мы стремимся поддерживать сайт точным и актуальным, однако не гарантируем его полноту и отсутствие ошибок.']),
    ('Отсутствие оферты', [
        'Ничто на этом сайте не является офертой, приглашением или предложением купить или продать какие-либо ценные бумаги или иные инвестиции либо заключить какую-либо сделку. Любое сотрудничество с I\'ECO регулируется исключительно письменным соглашением, подписанным обеими сторонами.']),
    ('I\'ECO Capital', [
        'I\'ECO Capital находится на этапе формирования и в настоящее время не управляет капиталом третьих лиц. Страницы I\'ECO Capital описывают создаваемый фонд; его структура, сервисные компании и сроки являются планами и могут измениться.',
        'Эти страницы адресованы только инвестиционным профессионалам и сертифицированным состоятельным или квалифицированным инвесторам и только в тех юрисдикциях, где такие сообщения законны. Они не адресованы розничным инвесторам. Любые инвестиции осуществляются исключительно на основании документов фонда, а вложенный в фонд капитал подвержен риску.']),
    ('Формы, запись на звонок и подписка', [
        'Используя форму, записываясь на звонок или подписываясь на аналитику, вы подтверждаете, что предоставленные сведения точны и что вы вправе их предоставлять. Отправка формы не создаёт клиентских отношений: они возникают только после подписания письма о сотрудничестве или документа о подписке. Порядок обращения с вашими данными изложен в нашей Политике конфиденциальности.']),
    ('Клиентский портал', [
        'Клиентский портал доступен только по приглашению. Вы отвечаете за сохранность своих данных для входа, за точность загружаемых сведений и документов и за то, чтобы незамедлительно сообщить нам, если считаете, что к вашей учётной записи получил доступ кто-то другой. Информация в портале конфиденциальна и предназначена только для вас.']),
    ('Аналитика', [
        'Аналитические статьи представляют собой рыночные комментарии, актуальные на указанную дату. Они не являются инвестиционным исследованием или рекомендацией, и изложенные взгляды могут меняться без уведомления.']),
    ('Интеллектуальная собственность', [
        'Сайт, его тексты, дизайн, графика и программное обеспечение, включая название и платформу VECTOR, принадлежат I\'ECO или её лицензиарам. Вы можете просматривать и распечатывать страницы для собственных нужд. Копирование, повторная публикация и коммерческое использование материалов без нашего письменного разрешения не допускаются.']),
    ('Ссылки и сторонние сервисы', [
        'Если сайт ссылается на сервисы третьих лиц или использует их, мы не отвечаем за их содержание, доступность и практику обращения с данными.']),
    ('Наша ответственность', [
        'В пределах, допустимых законом, I\'ECO не несёт ответственности за убытки, возникшие вследствие использования сайта, опоры на него или его недоступности. Ничто в этих условиях не исключает и не ограничивает ответственность, которую нельзя исключить или ограничить по английскому праву, включая ответственность за мошенничество, а также за смерть или вред здоровью, причинённые по неосторожности.']),
    ('Изменения', [
        'Мы можем изменять сайт и эти условия в любое время. Дата ниже показывает, когда условия были пересмотрены в последний раз.']),
    ('Применимое право', [
        'Эти условия регулируются правом Англии и Уэльса, и суды Англии и Уэльса обладают исключительной юрисдикцией в отношении любых споров, возникающих из них или из использования сайта.',
        'Вопросы по этим условиям можно направлять на service@iecoholdings.com.']),
]),
}
LAB = {'en': ('Legal', 'Last updated', 'On this page'), 'ru': ('Правовая информация', 'Последнее обновление', 'На этой странице')}


def page(lang, slug, doc):
    title, lead, secs = doc
    src = 'what-we-do.html' if lang == 'en' else 'ru/what-we-do.html'
    s = open(os.path.join(ROOT, src), encoding='utf-8').read()
    a = s.index('<section id="top"'); a = s.rfind('<main', 0, a) if '<main' in s[:a] else a
    b = s.index('</main>') if '</main>' in s else s.index('<footer')
    top, tail = s[:a], s[b:]
    # the borrowed shell: its own title, no "current page" in the menu, language links to this page
    top = re.sub(r'<title>[^<]*</title>', f"<title>I'ECO Holdings | {html.escape(title)}</title>", top, count=1)
    plain = re.search(r'<a href="financial-advisory\.html"[^>]*style="([^"]*)"', top)
    top = re.sub(r'(<a href="what-we-do\.html") aria-current="page" style="[^"]*"', lambda m: f'{m.group(1)} style="{plain.group(1)}"' if plain else m.group(1), top)
    hd = top.index('<header'); top = top[:hd] + top[hd:].replace('what-we-do.html"', f'{slug}.html"', 3).replace(f'href="{slug}.html" style', 'href="what-we-do.html" style', 1)
    tail = re.sub(r'<script src="[^"]*(home|contact)\.js" defer></script>\n?', '', tail)
    L = LAB[lang]
    toc = ''.join(f'<li><a href="#s{i + 1}">{html.escape(h)}</a></li>' for i, (h, _) in enumerate(secs))
    body = ''
    for i, (h, items) in enumerate(secs):
        inner = ''.join('<ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in it) + '</ul>' if isinstance(it, list) else f'<p>{html.escape(it)}</p>' for it in items)
        body += f'<section id="s{i + 1}"><h2><span>{i + 1:02d}</span>{html.escape(h)}</h2>{inner}</section>'
    main = f"""<main id="main">
<section id="top" class="hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 168px 32px 80px; display: flex; flex-direction: column; gap: 22px">
<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">{L[0]}</div>
<h1 class="lg-h1" style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 84px; line-height: 1.02; font-weight: 400; letter-spacing: -0.01em">{html.escape(title)}</h1>
<p style="margin: 0; max-width: 720px; font-size: 20px; line-height: 1.65; color: #DCE5DD">{html.escape(lead)}</p>
</div>
</section>
<section class="lg-sec">
<div class="lg">
<nav class="lg-toc" aria-label="{L[2]}"><b>{L[2]}</b><ol>{toc}</ol><p class="lg-upd">{L[1]}: {UPDATED[lang]}</p></nav>
<article class="lg-body">{body}<p class="lg-upd">{L[1]}: {UPDATED[lang]}</p></article>
</div>
</section>
"""
    out = os.path.join(ROOT, ('ru/' if lang == 'ru' else '') + slug + '.html')
    open(out, 'w', encoding='utf-8').write(top.rstrip('\n') + '\n' + main + tail)
    return out


if __name__ == '__main__':
    for lang in ('en', 'ru'):
        print(os.path.relpath(page(lang, 'privacy-policy', PRIVACY[lang]), ROOT), os.path.relpath(page(lang, 'terms-and-conditions', TERMS[lang]), ROOT))

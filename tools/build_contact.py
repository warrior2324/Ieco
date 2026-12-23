"""Contact sheet (7 Dec 2026): replaces the closing 'Engage with I'ECO' block on every page (and the
Connect page's old, unconnected form) with one card: send a message, or book an introductory call.
Usage: python3 tools/build_contact.py   (run from the site root; safe to run again)"""
import re, glob

TXT = {
 'en': dict(eb='Contact', h='Engage with I\'ECO',
   p='Send us a message or book an introductory call with a relationship manager. All information is treated as strictly confidential.',
   k1='General enquiries', k2='Telephone', k3='Office', office='100 Bishopsgate, London EC2N 4AG',
   tab1='Send a message', tab2='Book a call', first='First name', last='Last name', email='Work email', company='Organisation',
   phone='Phone', opt='Optional', persona='I am', personas=[('financial_institution', 'A bank or financial institution'), ('lender_investor', 'A lender or investor'), ('existing_client', 'An existing client'), ('other', 'Other')],
   choose='Select', msg='Message', msgph='How can we help?', day='Choose a day', time='Choose a time', uk='UK time', topic='What would you like to discuss?',
   consent='I agree that I\'ECO may use these details to respond to me, in line with the', privacy='Privacy Policy', send='Send message', again='Send another'),
 'ru': dict(eb='Контакты', h='Связаться с I\'ECO',
   p='Напишите нам или забронируйте вводный звонок с менеджером. Вся информация строго конфиденциальна.',
   k1='Общие вопросы', k2='Телефон', k3='Офис', office='100 Bishopsgate, London EC2N 4AG',
   tab1='Написать', tab2='Забронировать звонок', first='Имя', last='Фамилия', email='Рабочий email', company='Организация',
   phone='Телефон', opt='Необязательно', persona='Я представляю', personas=[('financial_institution', 'Банк или финансовый институт'), ('lender_investor', 'Кредитора или инвестора'), ('existing_client', 'Действующего клиента'), ('other', 'Другое')],
   choose='Выберите', msg='Сообщение', msgph='Чем мы можем помочь?', day='Выберите день', time='Выберите время', uk='время Лондона', topic='Что вы хотели бы обсудить?',
   consent='Я согласен, что I\'ECO может использовать эти данные для ответа мне в соответствии с', privacy='Политикой конфиденциальности', send='Отправить сообщение', again='Отправить ещё одно'),
}

def card(lang, sid='connect'):
    t = TXT[lang]
    def inp(n, label, typ='text', req=True, ac=''):
        mark = ' <span class="req" aria-hidden="true">*</span>' if req else f' <span class="opt">{t["opt"]}</span>'
        return (f'<div class="ef"><label for="cx-{n}">{label}{mark}</label><input id="cx-{n}" name="{n}" type="{typ}"'
                + (f' autocomplete="{ac}"' if ac else '') + (' required aria-required="true"' if req else '')
                + f' maxlength="300"><span class="ef-err" data-err="{n}"></span></div>')
    personas = ''.join(f'<option value="{v}">{l}</option>' for v, l in t['personas'])
    return f"""<section id="{sid}" class="closing cx-sec" style="background: #001501; color: #FFFFFF">
<div class="cx">
<div class="cx-intro">
<div style="width: 72px; height: 1px; background: #20CE88"></div>
<div class="cx-eb">{t['eb']}</div>
<h2 class="cx-h">{t['h']}</h2>
<p class="cx-p">{t['p']}</p>
<ul class="cx-details">
<li><span>{t['k1']}</span><a href="mailto:service@iecoholdings.com">service@iecoholdings.com</a></li>
<li><span>{t['k2']}</span><a href="tel:+442080508008">+44 20 8050 8008</a></li>
<li><span>{t['k3']}</span>{t['office']}</li>
</ul>
</div>
<div class="cx-card"><span id="book" class="cx-anchor"></span>
<div class="cx-tabs" role="tablist" aria-label="{t['h']}"><button type="button" class="cx-tab" role="tab" data-mode="message" aria-selected="true">{t['tab1']}</button><button type="button" class="cx-tab" role="tab" data-mode="booking" aria-selected="false" tabindex="-1">{t['tab2']}</button><span class="cx-tab-ink" aria-hidden="true"></span></div>
<form class="cx-form" novalidate>
<div class="ef-grid">{inp('first_name', t['first'], ac='given-name')}{inp('last_name', t['last'], ac='family-name')}{inp('email', t['email'], 'email', ac='email')}{inp('company', t['company'], ac='organization')}{inp('phone', t['phone'], 'tel', False, 'tel')}<div class="ef"><label for="cx-persona">{t['persona']} <span class="req" aria-hidden="true">*</span></label><select id="cx-persona" name="persona" required aria-required="true"><option value="">{t['choose']}</option>{personas}</select><span class="ef-err" data-err="persona"></span></div></div>
<div class="cx-msg"><div class="ef"><label for="cx-message">{t['msg']} <span class="req" aria-hidden="true">*</span></label><textarea id="cx-message" name="message" rows="4" maxlength="3000" placeholder="{t['msgph']}"></textarea><span class="ef-err" data-err="message"></span></div></div>
<div class="cx-book" hidden>
<div class="cx-k">{t['day']}</div><div class="cx-days" role="group" aria-label="{t['day']}"></div>
<div class="cx-k">{t['time']} <span>{t['uk']}</span></div><div class="cx-times" role="group" aria-label="{t['time']}"></div>
<p class="cx-state" aria-live="polite" hidden></p>
<p class="cx-pick" aria-live="polite" hidden></p><span class="ef-err" data-err="slot"></span>
<div class="ef"><label for="cx-topic">{t['topic']} <span class="opt">{t['opt']}</span></label><input id="cx-topic" name="topic" type="text" maxlength="300"></div>
</div>
<div class="hp" aria-hidden="true"><label for="cx-website">Website</label><input id="cx-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<label class="consent"><input type="checkbox" name="consent" required><span>{t['consent']} <a href="https://www.iecoholdings.com/privacy-policy" target="_blank" rel="noopener">{t['privacy']}</a>.</span></label>
<span class="ef-err" data-err="consent"></span>
<div class="form-error" role="alert" hidden></div>
<button type="submit" class="submit cx-submit">{t['send']}</button>
</form>
<div class="cx-done" hidden tabindex="-1"><div class="done-mark" aria-hidden="true"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div><h3 class="cx-done-t done-t"></h3><p class="cx-done-p done-p"></p><p class="cx-done-ref done-ref"></p><button type="button" class="cx-again">{t['again']}</button></div>
</div>
</div>
</section>"""

PAGES = {f: 'en' for f in ['index.html', 'what-we-do.html', 'financial-advisory.html', 'money-management.html', 'insight.html'] + glob.glob('insight/*.html')}
PAGES.update({f: 'ru' for f in ['ru/index.html', 'ru/what-we-do.html', 'ru/financial-advisory.html', 'ru/money-management.html', 'ru/insight.html']})
CONNECT = {'connect.html': 'en', 'ru/connect.html': 'ru'}

def add_script(s, path):
    pre = '../' if '/' in path else ''
    tag = f'<script src="{pre}assets/contact.js" defer></script>'
    if 'assets/contact.js' in s: return s
    return s.replace('</body>', tag + '\n</body>', 1)

for path, lang in {**PAGES, **CONNECT}.items():
    s = open(path, encoding='utf-8').read()
    sid = 'form' if path in CONNECT else 'connect'
    pat = re.compile(r'<section id="%s"[\s\S]*?</section>' % sid)
    n = len(pat.findall(s))
    if not n:
        print('no closing block in', path); continue
    s = pat.sub(lambda m: card(lang, sid), s)
    s = add_script(s, path)
    open(path, 'w', encoding='utf-8').write(s)
    print(f'{path}: {n} block(s)')

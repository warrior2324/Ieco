"""Shared helpers for the VECTOR page build (third edition).

Every visible string goes through T(). In English T returns the text unchanged; in Russian it looks the
text up in tools/i18n_ru.json. Missing strings are collected so the dictionary can be completed."""
import json, os, html

LANG = 'en'
_RU = {}
MISSING = []
_P = os.path.join(os.path.dirname(__file__), 'i18n_ru.json')


def set_lang(lang):
    global LANG, _RU
    LANG = lang
    if lang == 'ru' and os.path.exists(_P):
        _RU = json.load(open(_P, encoding='utf-8'))


def T(s):
    if LANG == 'en':
        return s
    if s in _RU and _RU[s]:
        return _RU[s]
    if s not in MISSING:
        MISSING.append(s)
    return s


def A(s):
    """Translated text, escaped for use inside an attribute."""
    return html.escape(T(s), quote=True)


def eb(text, dark=False):
    c = '#20CE88' if dark else '#0F6B45'
    return f'<div class="vx-eb" style="color: {c}"><span style="background: {c}"></span>{T(text)}</div>'


def h2(text, dark=False, cls=''):
    return f'<h2 class="vx-h2 {cls}" style="color: {"#FFFFFF" if dark else "#001501"}">{T(text)}</h2>'


TICK = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 6.2 5 8.6 9.6 3.6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
CURSOR = '<div class="vp-cursor"><svg viewBox="0 0 20 22"><path d="M2 2 2 18 6.4 14 9.4 20.5 12.2 19.2 9.3 12.9 15.4 12.9Z" fill="#FFFFFF" stroke="#0B1310" stroke-width="1.3" stroke-linejoin="round"/></svg><i></i></div>'


def money(v, d=2, sign=True):
    s = f'{abs(v):,.{d}f}'
    if not sign:
        return '$' + s
    return ('+' if v >= 0 else '−') + '$' + s


def num(v, d):
    return f'{v:,.{d}f}'

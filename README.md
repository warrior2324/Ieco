# I'ECO Holdings — сайт и клиентский портал

Статический сайт: обычные HTML, CSS и JavaScript. Сборка и установка не нужны.

## Запуск на localhost

Дважды щёлкните `start.command`. Откроется http://localhost:8080.
Если macOS не даёт открыть файл: в Терминале выполните

    cd "$HOME/Desktop/Website /ieco-website-atmosphere" && bash start.command

Остановить сервер: Ctrl+C в окне Терминала.

## Структура

    index.html                 главная
    what-we-do.html            What we do
    financial-advisory.html    Financial advisory
    money-management.html      I'ECO Capital (фонд на этапе формирования)
    insight.html               Insight
    connect.html               Connect
    insight/                   девять статей (отдельные страницы)
    ru/                        те же шесть страниц на русском
    portal/login.html          вход для клиентов (3 шага)
    portal/dashboard.html      кабинет клиента
    portal/profile.html        анкета, разделы 01–02
    portal/documents.html      разделы 03–05 и отправка
    assets/site.css            общие стили
    assets/news/               иллюстрации к статьям
    assets/runtime.js          скрипт интерактивных страниц
    assets/motion.js           плавное появление блоков и поведение шапки
    assets/fonts/              шрифты Cormorant Garamond и IBM Plex Sans (лежат в папке, интернет не нужен)

Оформление каждого блока записано прямо в HTML (атрибут style). Тексты можно править в любом редакторе.
На интерактивных страницах (главная, Insight, Connect, вход, анкета) текст есть в файле дважды:
в блоке `<div id="app">` и в блоке `<template id="page-template">`. Правьте оба.

## Что ещё не готово к публикации

1. Портал работает в демо-режиме. Вход не проверяет почту, ответы анкеты не сохраняются,
   файлы не загружаются. Нужен сервер: авторизация, база данных, хранилище файлов.
2. Формы на сайте (Connect, подписка, проверка соответствия) никуда не отправляют данные.
3. Заглушки в квадратных скобках: страница Money management, сроки шагов, темы статей.
4. Нет страниц отдельных статей, Privacy Policy и Terms & Conditions.
5. Клиентский портал только на английском.

## Обновление от 12 декабря 2026

Список выше («Что ещё не готово») частично устарел: формы отправляют данные в Supabase, статьи есть,
страница I'ECO Capital собрана. Актуальные задачи ведутся в переписке с Claude.

### Как пересобрать страницы

    python3 tools/build_capital.py money-management.html en      # страница I'ECO Capital
    python3 tools/build_capital.py ru/money-management.html ru   # она же на русском (тексты в tools/i18n_ru.json)
    python3 tools/build_legal.py                                 # Политика конфиденциальности и Условия (EN и RU)
    python3 tools/finish.py                                      # запускать после любой сборки

`tools/finish.py` безопасно запускать сколько угодно раз. Он проставляет на всех страницах описание,
canonical, hreflang, иконку и теги для соцсетей, добавляет ссылку «Перейти к содержанию» и область
`<main>`, включает отложенную загрузку картинок и пишет `robots.txt`, `sitemap.xml` и `404.html`.
Адрес будущего сайта задаётся одной строкой `SITE` в начале файла.

### Что лежит в запасе для будущего сайта VECTOR

    assets/vector.js, assets/vector-demo.css     скрипт и стили демо (на сайт не выкладываются)
    tools/vx_platform.py, vx_portal.py, vx_cutaway.py, vx_building.py, vx_sections.py, build_vector.py

### Что не попадает на сайт

Папки `tools/` и `supabase/`, этот файл и `start.command` исключены из публикации в `.vercelignore`.
Адрес предпросмотра `*.vercel.app` закрыт от поисковиков заголовком в `vercel.json`; на основном домене
этого ограничения нет.

### 13 декабря 2026

`tools/finish.py` теперь также убирает косые черты из видимого текста (исходная формулировка остаётся
в `value` у пунктов списков, чтобы совпадать со списками на сервере), ставит «Client portal» в шапке и
направляет юридические ссылки на собственные страницы сайта. Страница I'ECO Capital на телефоне получает
отдельный рисунок здания, который помещается в экран без горизонтальной прокрутки.

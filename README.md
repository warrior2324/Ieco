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
    money-management.html      Money management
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

<div align="center">

<img src="docs/weave.svg" alt="WeaveOS" width="180">

# WeaveOS

<br>

**Оформление KDE Plasma 6 с автоматической сменой темы и обоев по солнцу.**<br>
Светлая и тёмная темы, плавающий док и четыре рабочих стола.<br>
На экране блокировки продолжается тот же пейзаж.

<br>

[Галерея](#галерея) · [Как это работает](#как-это-работает) · [MouseTouch](#mousetouch) · [Установка](docs/INSTALL.md) · [Под капотом](#под-капотом) · [Источники](#источники-и-доработки)

<sub>WeaveOS · a solar desktop for KDE Plasma</sub>

</div>

---

## Галерея

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/dark.webp">
  <img src="docs/screenshots/day.webp" alt="WeaveOS с верхней панелью и плавающим доком" width="100%">
</picture>

| [WeaveOS Light](docs/screenshots/day.webp) | [WeaveOS Dark](docs/screenshots/dark.webp) |
| :---: | :---: |
| [![Светлая палитра окон](docs/screenshots/colors-light.webp)](docs/screenshots/colors-light.webp) | [![Тёмная палитра окон](docs/screenshots/colors-dark.webp)](docs/screenshots/colors-dark.webp) |
| [![Дневной экран блокировки](docs/screenshots/lock-day.webp)](docs/screenshots/lock-day.webp) | [![Ночной экран блокировки](docs/screenshots/lock-dark.webp)](docs/screenshots/lock-dark.webp) |

Снимки сделаны в отдельном сеансе Plasma при разрешении 1920 × 1080 и масштабе 125%. Для сравнения дневной и ночной кадры включены вручную.

## Как это работает

Время заката меняется в течение года. WeaveOS раз в минуту рассчитывает высоту солнца по дате, времени и координатам. На рассвете появляется первый свет, вечером песок окрашивается в оранжевый, а после сумерек в небе видно северное сияние.

<table>
<tr>
<td width="20%"><img src="docs/0.jpg" alt="Сумерки перед восходом"></td>
<td width="20%"><img src="docs/2.jpg" alt="Утренний свет"></td>
<td width="20%"><img src="docs/3.jpg" alt="Дневное небо"></td>
<td width="20%"><img src="docs/4.jpg" alt="Низкое солнце"></td>
<td width="20%"><img src="docs/5.jpg" alt="Северное сияние"></td>
</tr>
<tr align="center"><td>Рассвет</td><td>Утро</td><td>День</td><td>Закат</td><td>Ночь</td></tr>
</table>

Координаты можно задать в настройках дня и ночи KDE. Если включено автоматическое определение, служба обоев использует опорный город системного часового пояса из базы IANA. В больших часовых поясах эта оценка может заметно отличаться от вашего города. [Как указать точное местоположение →](docs/INSTALL.md#местоположение)

Тему окон переключает KDE. У обоев пять фаз, поэтому в сумерках фон может смениться раньше или позже палитры. Рабочий стол и экран блокировки всегда получают один кадр из набора Desert Sands.

## Оформление

| Компонент | WeaveOS Light | WeaveOS Dark |
| --- | --- | --- |
| Панели и виджеты | Edna-Light | Edna |
| Палитра окон | Breeze Light | Breeze Dark |
| Значки приложений | WeaveOS-Light | WeaveOS-Dark |
| Курсор | Moga Black | Moga White |

На верхней панели находятся глобальное меню, часы, системный лоток и поиск. Внизу — плавающий док высотой 60 логических пикселей. Он скрывается при пересечении с окном. Слева расположены меню и сетка рабочих столов 2 × 2, справа — загрузки.

В доке закреплены Brave, Telegram, ChatGPT, T3 Code, Nexus Desktop, Tabby и Zed. При установке раскладка подбирает доступные приложения из [списка замен](plasma/look-and-feel/WeaveOS%20%7C%20Dark/contents/layouts/org.kde.plasma.desktop-layout.js). Если подходящего приложения нет, место пропускается.

## MouseTouch

[Профиль Magic Mouse](mousetouch/config.toml) сохраняет прокрутку одним пальцем. Два пальца сдвигают сетку рабочих столов под курсором.

| Жест | Куда переходит Plasma | Сочетание |
| --- | --- | --- |
| ← | Вправо | Meta + Ctrl + → |
| → | Влево | Meta + Ctrl + ← |
| ↑ | Вниз | Meta + Ctrl + ↓ |
| ↓ | Вверх | Meta + Ctrl + ↑ |

[Подключить MouseTouch →](docs/INSTALL.md#mousetouch)

## Под капотом

- [Солнечное расписание](bin/solar_wallpaper.py) использует [формулы NOAA](https://gml.noaa.gov/grad/solcalc/solareqns.PDF), учитывает знак долготы, високосные годы и полярные широты. Все вычисления идут в UTC.
- [Служба обоев](systemd/timewall.service) обновляет Active Blur через [Plasma Shell](bin/set-active-blur-wallpaper). [WeaveOS Solar](plasma/wallpapers/org.weaveos.solar) отслеживает текущий кадр даже при открытом экране блокировки.
- [Генератор значков](bin/weave-icons) выравнивает видимые границы с учётом прозрачных полей. Plasma масштабирует их под панель. [Служба наблюдения](systemd/weave-icons.path) отслеживает установку и удаление приложений.
- [Настройка Plasma](bin/configure-plasma) назначает обе темы, включает автоматическую смену и создаёт сетку 2 × 2 в профиле с одним рабочим столом.

## Источники и доработки

| Источник | Что использовано и что изменилось |
| --- | --- |
| [KDE Plasma Workspace](https://invent.kde.org/plasma/plasma-workspace) и [Breeze](https://invent.kde.org/plasma/breeze) | Локальные профили WeaveOS объединяют оформление окон, панелей, курсоров и значков. Убрана дополнительная служба, перезаписывавшая параметры GTK. Цвета и предпочтение светлой или тёмной темы передаёт KDE. |
| [Edna 3.6](https://store.kde.org/p/1117813/) и [Edna-Light 2.2](https://store.kde.org/p/1528962/) · jomada | Восстановлен отсутствовавший тёмный стиль. Оба стиля включены в [desktoptheme](plasma/desktoptheme) со своими палитрами. |
| [Moga](https://store.kde.org/p/2296782/) · Moyash | Включены два комплекта курсоров. Для светлого фона выбран чёрный курсор, для тёмного — белый. |
| [Active Blur v3.5.2](https://github.com/bouteillerAlan/blurredwallpaper/tree/v3.5.2/a2n.blur) · Alan Bouteiller | [Плагин](plasma/wallpapers/a2n.blur) совпадает с версией автора. Управление со стороны службы добавлено отдельным скриптом. |
| [Timewall 2.1.0](https://github.com/bcyran/timewall) · bcyran | Из кэша Timewall взяты распакованные кадры. Вместо запуска демона по меткам времени HEIC служба запускает локальный расчёт солнечных фаз. Бинарный файл Timewall для запуска не требуется. |
| [Desert Sands](wallpapers/Desert%20Sands.heic) | Сохранён исходный HEIC. Из шести кадров два ночных совпадают побайтно, поэтому для работы достаточно пяти PNG. Одноимённая работа [Louis Coyle](https://dribbble.com/shots/16805445-Desert-Sands-Dynamic-Wallpaper) указана для сверки. Происхождение именно этой копии HEIC не подтверждено. |
| [MouseTouch](https://github.com/Devace-93/mousetouch) · Devace-93 | Используется штатный драйвер Magic Mouse. В WeaveOS добавлены четыре жеста для переходов по сетке KWin. |

Профили подготовлены на Fedora KDE. В репозитории сохранены настройки оформления, исходные ресурсы и снимки чистого сеанса. Установленные приложения и содержимое рабочего стола в комплект не входят.

Сторонние материалы сохраняют условия их авторов. В комплекте Active Blur сохранены [лицензия](plasma/wallpapers/LICENSE) и [авторы](plasma/wallpapers/AUTHORS). Разрешение на дальнейшее распространение Desert Sands не подтверждено.

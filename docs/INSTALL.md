# Установка WeaveOS

Проверено на Fedora 45 с KDE Plasma 6.8.4 и Wayland. Нужны Breeze, интеграция GTK с KDE, Python 3, tzdata, PyGObject, Pycairo, GTK 3, Qt 6 и пользовательский systemd. На Fedora дополнительные пакеты можно установить так.

```bash
sudo dnf install python3-gobject python3-cairo gtk3 qt6-qttools tzdata
```

Команды ниже выполняются в сеансе Plasma из корня репозитория. Они рассчитаны на стандартные каталоги пользователя. Перед обновлением сохраните одноимённые темы, скрипты, службы и файлы `~/.config/{kdeglobals,kscreenlockerrc,kwinrc,plasmashellrc,plasma-org.kde.plasma.desktop-appletsrc}`.

## Местоположение

В параметрах системы KDE найдите настройки смены дня и ночи. Для точного совпадения выберите определение по местоположению, отключите автоматический поиск и укажите широту и долготу в десятичных градусах. К югу от экватора и к западу от Гринвича значения отрицательные. KDE и служба обоев прочитают одни координаты из `knighttimerc`.

При автоматическом определении KDE использует собственную геолокацию. Служба обоев берёт приближённые координаты из `zone.tab` по ссылке `/etc/localtime`. Для UTC, нестандартных часовых поясов и систем без этой ссылки задайте координаты вручную. Часовой пояс компьютера и настройки системных часов WeaveOS не меняет.

```bash
python3 bin/solar_wallpaper.py --check-location
```

## Темы, значки и обои

```bash
mkdir -p ~/.local/share/plasma/{look-and-feel,desktoptheme,wallpapers} ~/.local/share/icons
cp -R plasma/look-and-feel/WeaveOS* ~/.local/share/plasma/look-and-feel/
cp -R plasma/desktoptheme/Edna* ~/.local/share/plasma/desktoptheme/
cp -R plasma/wallpapers/{a2n.blur,org.weaveos.solar} ~/.local/share/plasma/wallpapers/
cp -R icons/Moga-* ~/.local/share/icons/
mkdir -p ~/.local/share/timewall ~/.local/bin ~/.config/systemd/user
cp -R wallpapers/desert-sands ~/.local/share/timewall/
install -m 755 bin/{set-active-blur-wallpaper,solar_wallpaper.py,weave-icons} ~/.local/bin/
install -m 644 systemd/{timewall.service,weave-icons.service,weave-icons.path} ~/.config/systemd/user/
~/.local/bin/weave-icons
systemctl --user daemon-reload
systemctl --user enable --now weave-icons.path timewall.service
bin/configure-plasma
```

При обновлении проверьте `systemctl --user cat timewall.service`. Старые переопределения команды запуска могут иметь приоритет. После обновления уже работающей службы выполните `systemctl --user restart timewall.service`. Старт отложен на 15 секунд, чтобы дождаться оболочки Plasma.

Вид обоев на рабочем столе задаёт Active Blur, для снимков выбран радиус 20. На экране блокировки используется WeaveOS Solar. Время блокировки и запрос пароля остаются без изменений.

Значки создаются локально в `~/.local/share/icons/WeaveOS-Light` и `WeaveOS-Dark`. При установке приложений генератор запускается снова. Для ручной пересборки выполните `systemctl --user start weave-icons.service`. Прямые пути в поле `Icon=`, встроенные значки окон и собственные значки трея могут обходить тему. Для таких ярлыков поместите исходник в каталог приложений темы hicolor и укажите в поле Icon его имя без расширения. Для Nexus Desktop используется имя `nexus-desktop-dev`.

## Панели и рабочие столы

Скрипт сохраняет существующие панели. Если рабочий стол один, он добавляет ещё три и выставляет два ряда. Существующую сетку из нескольких столов можно настроить в разделе «Виртуальные рабочие столы».

Чтобы получить док и верхнюю панель со снимков, выберите WeaveOS в глобальных темах и один раз примените раскладку рабочего стола. **Это заменит текущие панели и виджеты.** Затем повторно выполните `bin/configure-plasma`, чтобы вернуть автоматическую смену темы. При смене палитры раскладка не пересоздаётся.

На снимках используются Inter 10, JetBrains Mono 10, курсор 32 и масштаб 125%. Названия приложений и их замены перечислены в раскладке. Для отображения меню приложения в верхней панели приложения должны поддерживать глобальное меню.

## MouseTouch

Для Apple Magic Mouse установите [MouseTouch](https://github.com/Devace-93/mousetouch/releases) по инструкции автора. Проверенная версия — 0.1.18. В KWin проверьте сочетания Meta + Ctrl + стрелка для перехода на соседний рабочий стол. Сохраните существующий профиль перед заменой.

```bash
mkdir -p ~/.config/mousetouch
install -m 644 mousetouch/config.toml ~/.config/mousetouch/config.toml
systemctl --user enable mousetouch.service
systemctl --user restart mousetouch.service
systemctl --user status mousetouch.service
```

## Проверка и отключение

```bash
python3 -m unittest discover -s tests
systemctl --user status timewall.service weave-icons.path
journalctl --user -u timewall.service -n 10
readlink ~/.local/share/timewall/current/*.png
kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage
kreadconfig6 --file kscreenlockerrc --group Greeter --key WallpaperPlugin
```

Чтобы отключить синхронизацию, выберите обычные обои рабочего стола и экрана блокировки, отключите автоматическую смену глобальной темы и выполните `systemctl --user disable --now timewall.service weave-icons.path`. Если подключали MouseTouch, верните предыдущий профиль и перезапустите службу.

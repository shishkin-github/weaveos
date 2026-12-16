# Установка на Fedora KDE

Эталонная система — Fedora 45, Plasma 6.8.4, Wayland. Нужны Python 3 с базой часовых поясов, systemd в пользовательском сеансе, `kwriteconfig6`, `qdbus-qt6`, Breeze и модуль интеграции GTK с KDE. Для совпадения с исходным рабочим столом выберите Inter 10, JetBrains Mono 10 и размер курсора 32.

Команды выполняются из корня репозитория в сеансе Plasma. Они рассчитаны на новый профиль. Если уже есть одноимённые темы, скрипты или служба, предварительно сохраните их вместе с `~/.config/kdeglobals`, `~/.config/knighttimerc` и `~/.config/plasma-org.kde.plasma.desktop-appletsrc`. На исходном ноутбуке всё уже работает.

## 1. Темы и обои

```bash
mkdir -p ~/.local/share/plasma/{look-and-feel,desktoptheme,wallpapers} ~/.local/share/icons
cp -R plasma/look-and-feel/WeaveOS* ~/.local/share/plasma/look-and-feel/
cp -R plasma/desktoptheme/Edna* ~/.local/share/plasma/desktoptheme/
cp -R plasma/wallpapers/a2n.blur ~/.local/share/plasma/wallpapers/
cp -R icons/Moga-* ~/.local/share/icons/
mkdir -p ~/.local/share/timewall ~/.local/bin ~/.config/systemd/user
cp -R wallpapers/desert-sands ~/.local/share/timewall/
install -m 755 bin/set-active-blur-wallpaper bin/moscow-wallpaper.py ~/.local/bin/
install -m 644 systemd/timewall.service ~/.config/systemd/user/
```

Если Plasma не видит новый плагин, выйдите из сеанса и войдите снова. В настройках обоев выберите Active Blur, радиус 20. Служба меняет изображение на всех рабочих столах.

## 2. Смена темы и кадров

```bash
bin/configure-plasma
systemctl --user daemon-reload
systemctl --user enable --now timewall.service
```

Для существующей службы проверьте `systemctl --user cat timewall.service`. В репозитории задержка старта и запуск Python уже собраны в одном файле. Переносить старые override.conf и solar.conf не требуется. После обновления запущенной службы выполните `systemctl --user restart timewall.service`.

В параметрах системы проверьте, что включено автоматическое переключение глобальных тем. Ручной выбор глобальной темы может отключить автоматику. Вернуть её можно повторным запуском `bin/configure-plasma`.

## 3. Панели по желанию

Чтобы сохранить существующие панели, оставьте отключённым применение раскладки рабочего стола. Чтобы восстановить обе панели из профиля WeaveOS, выберите его в разделе глобальных тем и примените раскладку однократно **после резервного копирования**. Plasma заменит текущие панели и виджеты. Затем снова включите автоматику. Для отсутствующих приложений замените ярлыки в доке.

## Проверка

```bash
timedatectl show -p Timezone -p NTPSynchronized
systemctl --user status timewall.service
journalctl --user -u timewall.service -n 10
kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage
plasma-apply-desktoptheme --list-themes
```

Координаты отвечают за освещение. Часы системы настраиваются отдельно. Для московского профиля используйте `Europe/Moscow` и включённую сетевую синхронизацию. Системные параметры Chrony скрипт не меняет.

Чтобы остановить смену обоев, выполните `systemctl --user disable --now timewall.service` и выберите обычные обои. Для остановки смены тем отключите автоматический режим KDE и выберите нужную тему.

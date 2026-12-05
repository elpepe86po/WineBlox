# RobloxLinux / WineBlox

[English](README.en.md) | [Español](README.md) | **Русский**

**Запуск официального клиента Roblox Player для Windows на Linux (Wine) — без Android-сборки, без патчей бинарников и без обхода Hyperion.**

> **Статус (2026-12):** официальная установка работает; **запуск Player блокируется Hyperion** (`STATUS_FATAL_APP_EXIT`). Проект точно документирует этот барьер и готов к запуску, если Roblox изменит политику.  
> **Studio** (Windows) сегодня работает через [Vinegar](https://github.com/vinegarhq/vinegar) или [TuxBlox](https://github.com/tuxblox/tuxblox).

## Возможности

- Установка **только с официальных CDN Roblox** (`setup.rbxcdn.com`)
- Изолированный Wine-префикс (без root)
- Проверка зависимостей (Wine, Vulkan, NTSync, Wayland/Hyprland)
- Честная диагностика блокировки **Hyperion** (секция PE `.byfron`)
- CLI + **GUI GTK4/libadwaita** (для Hyprland)
- Юнит-тесты без сети

## Структура

```
RobloxLinux/
├── docs/
│   ├── FASE1-investigacion.md
│   └── FASE2-evaluacion.md
├── src/robloxlinux/
├── packaging/
├── scripts/
├── tests/
├── README.md          # Español
├── README.en.md       # English
├── README.ru.md       # Русский
├── LICENSE
└── .gitignore
```

## Требования

- x86_64, GPU с Vulkan (рекомендуется AMD/RADV)
- `wine` в PATH
- Опционально: `winetricks` (fonts, vcrun2022, DXVK)
- Hyprland/Wayland или X11

## Установка (под пользователем, без root)

```bash
git clone <repo>
cd RobloxLinux
./scripts/install-user.sh
robloxlinux doctor
```

## Использование

```bash
robloxlinux doctor     # зависимости
robloxlinux install    # префикс + официальный установщик
robloxlinux launch     # запуск и диагностика
robloxlinux status     # состояние PE / .byfron
robloxlinux recheck    # официальная версия vs установленная
robloxlinux gui        # графический интерфейс
```

## Тесты

```bash
python3 -m unittest discover -s tests -v
```

## Документация

| Документ | Содержание |
|---|---|
| [FASE1-investigacion.md](docs/FASE1-investigacion.md) | Windows-клиент, Wine, Hyperion, проекты, графика |
| [FASE2-evaluacion.md](docs/FASE2-evaluacion.md) | Что работает, что нет, риски, путь к разблокировке |

## Ограничения

- Без отключения/обхода/патчей Hyperion
- Без изменения бинарников Roblox
- Только официальные CDN Roblox
- Без раскрытия cookies и учётных данных
- Без изменения конфигурации Hyprland

## Препятствие (кратко)

**Hyperion** внутри `RobloxPlayerBeta.exe` обнаруживает Wine и прерывает процесс.  
Чтобы это заработало, **Roblox должна сделать Hyperion совместимым с Wine**. Задокументированного обхода нет (2026); здесь он не реализуется.

## Лицензия

MIT — см. [LICENSE](LICENSE).  
Roblox — товарный знак Roblox Corporation; проект не аффилирован с Roblox.

---
title: "Сборка из исходников"
---

# Сборка из исходников {#building-from-source}

## Устройство слоёв расширений {#understanding-overlays}

ForgeU1 изменяет заводскую прошивку Snapmaker с помощью слоёв расширений. Каждый слой может выполнять одну или несколько задач:

- Добавлять патчи к существующим файлам прошивки.
- Копировать дополнительные файлы в корневую файловую систему прошивки.
- Запускать скрипты для установки компонентов при сборке.
- Включать функции без изменений исходного кода базовой прошивки.

Каждый слой самодостаточен. Номер определяет порядок применения. Такая структура позволяет:
- включать и выключать функции, добавляя и исключая слои;
- добавлять собственные изменения без конфликтов.

О внешних компонентах см. [Интеграции сторонних компонентов](design/third_party.md).

Об API внешних считывателей RFID и схеме назначения см. [Поддержка внешних считывателей RFID](design/filament_detect.md).

О функциях, зависящих от системной платы, см. [Ревизии принтера](design/printer_versions.md).

## Что потребуется {#prerequisites}

- Git с поддержкой подмодулей.
- Docker с запущенной фоновой службой.

Скрипт `./dev.sh` собирает и запускает контейнер Debian Trixie с инструментами сборки и кросс-компиляторами ARM64, которые нужны для сборки прошивки. Полноценная система Debian для ARM64 при этом не запускается.

В Windows используйте WSL2 с интеграцией Docker Desktop. Храните рабочую копию в файловой системе Linux внутри WSL, например `~/src`. Скрипт `./dev.sh` проверяет тип файловой системы рабочей копии и останавливается до запуска Docker, если в WSL смонтирована файловая система Windows (`drvfs` или `9p`). Перенесите репозиторий в файловую систему Linux внутри WSL и повторите команду. Git извлекает текстовые файлы с окончаниями строк LF, включая скрипты без расширения. Перед созданием образа squashfs сборка останавливается, если в подготовленном скрипте строка shebang заканчивается CRLF или если сканирование файловой системы не удаётся завершить.

## Репозиторий исходного кода {#source-repository}

Собирайте прошивку из [репозитория ForgeU1](https://github.com/bloodf/ForgeU1). Сайт Next.js для Vercel использует `web/` и размещается на [forgeu1.vercel.app](https://forgeu1.vercel.app). Встроенный раздел **Справка и документация** на принтере собирается из `docs/` с помощью `scripts/build_docs_bundle.py`.

### Использование зеркала Codeberg {#using-codeberg-mirror}

Чтобы получать зависимости `paxx12` для камеры и экрана с [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), настройте замену префикса URL `paxx12` в Git.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Эта глобальная настройка действует на все репозитории, которые используют указанный префикс.

## Быстрый старт {#quick-start}

Соберите инструменты и скачайте прошивку:

```bash
./dev.sh make tools
./dev.sh make firmware
```

Сборка проверяет загрузки по закреплённым значениям SHA256. Файл в кэше заменяется, только если новый файл прошёл проверку.

Соберите профиль ForgeU1 `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Процессы выпуска задают в `FIRMWARE_SOURCE_URL` URL репозитория, в котором запущены, и сохраняют его в `/etc/FIRMWARE_SOURCE_URL` в образе. В других сборках этого файла нет.

Откройте командную оболочку в среде разработки:

```bash
./dev.sh bash
```

## Тесты {#tests}

Запустите тесты загрузок и кэша без скачивания заводской прошивки:

```bash
./dev.sh make test-downloads
```

Запустите полный набор тестов:

```bash
./dev.sh make test
```

Полная проверка тестирует загрузки, кэш и защитные проверки сборки, собирает инструменты прошивки и проверяет побайтовое совпадение закреплённого заводского образа после распаковки и повторной упаковки. Если образа в кэше нет, он скачивается. Защитные тесты проверяют отказ при неподходящей файловой системе WSL и обнаружение CRLF в строках shebang подготовленных файлов.

CI для запроса на слияние запускает этот набор проверок перед сборкой текущих профилей rolling. Новый запуск для того же запроса отменяет предыдущий. Запуски для разных запросов независимы.

## Моды {#mods}

Аргумент `PROFILE` разбирается по схеме `<firmware>[-<mod>]*`: одно обязательное имя прошивки, затем любое число необязательных имён модов через `-`. Имя прошивки определяет набор оверлеев из `overlays/firmware-<firmware>/`, а каждое имя мода добавляет оверлеи из `overlays/mods/<mod>/`. Моды можно свободно комбинировать, например `extended-devel`, `extended-qemu` или `extended-devel-qemu`.

Чтобы вывести список доступных прошивок и модов, выполните `make mods`.

Правила именования и добавления собственного мода описаны в разделе [Моды](mods.md).

## Оверлеи {#overlays}

Оверлеи сгруппированы по области применения и модам сборки. Номер каждого оверлея определяет порядок его применения внутри категории.

### Категории оверлеев {#overlay-categories}

- **common/** — основные изменения для всех сборок прошивки
- **firmware-\<name\>/** — изменения для конкретной прошивки, например `firmware-extended/`
- **mods/\<name\>/** — необязательные оверлеи, которые можно комбинировать, добавляя `-<name>` к `PROFILE`, например `mods/devel/`

## Параметры сборки {#build-options}

- `extended-devel` — добавляет оверлеи мода `devel` из `overlays/mods/devel/`
  - Например, `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` — добавляет оверлеи мода `qemu` из `overlays/mods/qemu/` (горячее подключение eth0 и сопоставление virtio-touch через hwdb для среды разработки QEMU)
  - Например, `./dev.sh make build PROFILE=extended-qemu`
  - В профилях QEMU для SquashFS используется gzip, поскольку заданная версия ядра эмулятора не может монтировать образы Zstandard. В профилях для принтера по-прежнему используется Zstandard.
  - QEMU сохраняет время хоста, полученное от виртуальных часов, чтобы браузер принимал новые сеансы входа.
- `extended-afc` — **экспериментальный мод, входит в выпуски ForgeU1.** Добавляет оверлеи мода `afc` из `overlays/mods/afc/` с полноценным [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) для физических устройств AFC (хабов, буферов и управления каналами) по шине CAN. См. [Экспериментальный мод AFC](#experimental-afc-mod) ниже.
  - Например, `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` — **экспериментальный мод, входит в выпуски ForgeU1.** Добавляет сопровождаемый мод `multiace` из `overlays/mods/multiace/` для поддержки Anycubic ACE. Это отдельный профиль, независимый от `extended-afc`.
  - Например, `./dev.sh make build PROFILE=extended-multiace`

### Возможности мода для разработки {#devel-mod-features}

В прошивке, собранной с модом `devel`, доступны дополнительные инструменты разработки:

**Менеджер пакетов Entware**

> Entware считается компонентом с очень низким уровнем доверия
> и может быть удалён в любой момент без предупреждения.

Мод для разработки поддерживает Entware для установки дополнительных пакетов. После загрузки прошивки инициализируйте Entware:

```bash
entware-ctrl init
```

Команда настраивает среду Entware в `/userdata/extended/entware` и устанавливает начальный набор пакетов.

Другие команды entware-ctrl:

- `entware-ctrl start` — активировать Entware (смонтировать /opt)
- `entware-ctrl stop` — деактивировать Entware (размонтировать /opt)
- `entware-ctrl nuke` — полностью удалить Entware

После инициализации используйте `opkg` для установки пакетов из репозитория Entware.

### Экспериментальный мод AFC {#experimental-afc-mod}

> **Экспериментальный мод**: ForgeU1 не сопровождает мод `afc` (см.
> [Моды](mods.md#rules)). Он может перестать работать или быть удалён в любой момент
> без предупреждения. Он входит в выпуски ForgeU1 как необязательный профиль
> и остаётся выключенным в настройках прошивки, пока вы его явно не включите.

В обычную сборку `extended` входит [заглушка AFC Lite](afc-lite.md), которая обеспечивает совместимость только на уровне отчётов о состоянии. Мод `afc` добавляет **полноценный** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) для физических устройств AFC (хабов, буферов и управления каналами), подключённых по шине CAN. Мод выполняет следующие действия:

- При сборке клонирует исходный репозиторий `AFC-Klipper-Add-On` в
  `/home/lava/AFC-Klipper-Add-On`.
- Добавляет правила udev, которые запускают встроенный контроллер шины CAN на скорости 1 Мбит/с для связи с внешними
  микроконтроллерами AFC. Схема подключения и порядок прошивки микроконтроллеров описаны в [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md).
- Изменяет обработчик метаданных G-code в Moonraker и обработку экструдеров в Klipper
  для совместимости с виртуальными экструдерами каналов AFC.
- Добавляет переключатель **Включить плагин AFC-Klipper-Add-On** в разделе
  **Интеграции** настроек прошивки в Fluidd/Mainsail. Переключатель запускает установщик AFC-Klipper-Add-On, который подключает дополнение к Klipper. Он выключен по умолчанию даже в сборках `extended-afc`. AFC Lite и полноценное дополнение взаимоисключающие. При включении полноценного дополнения конфигурация AFC Lite удаляется. Включить AFC Lite при работающем дополнении нельзя. Сначала выключите дополнение.

### Структура каталогов {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Структура оверлея {#overlay-structure}

Каждый каталог оверлея может содержать:

- `patches/` — патчи для извлечённой прошивки
- `root/` — файлы для копирования в корневую файловую систему прошивки
- `scripts/` — скрипты, выполняемые во время сборки прошивки
- `pre-scripts/` — скрипты, выполняемые до основной сборки

### Порядок применения {#application-order}

Оверлеи применяются в следующем порядке:

1. Все оверлеи из `common/` (по возрастанию номера)
1. Оверлеи выбранной прошивки из `firmware-${firmware}/` (по возрастанию номера)
1. Оверлеи модов из `mods/${mod}/` (по возрастанию номера), для каждого `-${mod}` из `PROFILE` в указанном порядке

### Перенос патчей из основного репозитория Klipper {#integrating-upstream-klipper-patches}

Оверлей `11-patch-klipper` в `firmware-extended/` переносит коммиты из основного репозитория Klipper. Чтобы добавить патчи:

1. **Скачайте коммит с GitHub в виде патча:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   Чтобы получить любой коммит GitHub в виде патча, добавьте `.patch` к URL коммита.

2. **Укажите в имени порядковый префикс и хеш коммита:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Поместите патч в каталог оверлея, соответствующий целевому пути:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   Каталог `patches/` соответствует корню прошивки, поэтому `patches/home/lava/klipper/` применяет патчи к `/home/lava/klipper/`, где установлен Klipper.

4. **Удалите из патча неприменимые фрагменты:**
   В исходных коммитах часто есть `docs/` и изменения конфигурации, которые сюда не относятся. Удалите эти фрагменты и оставьте только изменения кода Python в `klippy/`.

5. **Опишите изменения в README оверлея:**
   Добавьте в `11-patch-klipper/README.md` ссылки на исходные коммиты.

## Структура проекта {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Настройка {#configuration}

Базовую прошивку и ядро можно настроить в `vars.mk`.

## Извлечение прошивки {#extract-firmware}

Чтобы извлечь и изучить базовую прошивку:

```bash
./dev.sh make extract
```

Результат: `tmp/extracted-<version>/` (`FIRMWARE_VERSION` из `vars.mk`)

## Обновление прошивки {#upgrade-firmware}

Чтобы собрать прошивку и сразу установить её на подключённый принтер:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Пример:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

По умолчанию скрипт использует `snapmaker` в качестве пароля SSH. Чтобы указать другой пароль:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Выпуск версий {#release-process}

Для выпуска версий проект использует GitHub Actions и семантическое версионирование (`vMAJOR.MINOR.PATCH`):

1. Добавьте раздел выпуска в [CHANGELOG.md](../CHANGELOG.md) или запустите `scripts/generate_changelog.py` для классификации коммитов с предыдущего тега SemVer
2. Отправьте тег версии, например `v1.0.0`, в `main` или запустите `.github/workflows/release.yaml` вручную
3. Собираются профили ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), модульные слои и манифест приложений
4. Примечания к выпуску группируются по категориям и публикуются в GitHub Releases вместе с контрольными суммами

## Инструменты {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` — инструмент для работы с пакетами прошивки Android
- `img_maker` — создание образов Rockchip
- `img_unpack` — распаковка образов Rockchip
- `mkkrnlimg` — создание образов ядра

### upfile {#upfile}

Утилита для распаковки прошивки из файлов обновления Snapmaker.

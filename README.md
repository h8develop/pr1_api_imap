# Yandex Mail IMAP Reader

Небольшая CLI-утилита на Python для **чтения писем из Яндекс.Почты через IMAP**.  
Показывает тему, отправителя, дату и превью текста. Поддерживает фильтры (непрочитанные, период, отправитель), выбор папки и экспорт в CSV.

---

## Возможности

- Подключение к Яндекс.Почте по **IMAPS** (`imap.yandex.ru:993`)
- Вывод последних писем из выбранной папки (по умолчанию `INBOX`)
- Фильтры:
  - `--unseen` — только непрочитанные
  - `--days N` — письма за последние N дней
  - `--since YYYY-MM-DD` — письма не старше указанной даты
  - `--from sender@example.com` — фильтр по отправителю
- `--limit` — сколько последних писем показать (по умолчанию 20)
- `--csv` — экспорт результата в CSV
- `--mailbox` — выбор папки IMAP (например, «INBOX», «Рассылки»)

---

## Требования

- Python 3.10+
- Включённый IMAP в Яндекс.Почте
- **Пароль приложения** (создаётся в Яндекс ID → Безопасность → Пароли приложений)

---

## Установка

Откройте папку проекта в терминале.


 (cmd)
```cmd
py -m venv .venv
.\.venv\Scripts\activate.bat
python -m pip install -U pip
pip install -r requirements.txt

Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
pip install -r requirements.txt

Конфигурация


## Активация окружения

После создания окружения `venv` его нужно активировать, чтобы все пакеты ставились и использовались внутри проекта.

### Windows (cmd)
```cmd
.\.venv\Scripts\activate.bat

Linux / macOS (bash/zsh)
source .venv/bin/activate

После успешной активации в начале строки терминала появится (.venv).
Чтобы выйти из окружения:

deactivate


Перед запуском задайте переменные окружения:


Windows (cmd)
set YANDEX_EMAIL=you@yandex.ru
set YANDEX_APP_PASSWORD=пароль_приложения

PowerShell
$env:YANDEX_EMAIL="you@yandex.ru"
$env:YANDEX_APP_PASSWORD="пароль_приложения"

Linux / macOS
export YANDEX_EMAIL="you@yandex.ru"
export YANDEX_APP_PASSWORD="пароль_приложения"

Запуск

Базовый запуск (последние 20 писем из INBOX):

python yandex_imap_reader.py

# непрочитанные за последние 7 дней
python yandex_imap_reader.py --unseen --days 7

# письма с 1 сентября 2025 (перекрывает --days)
python yandex_imap_reader.py --since 2025-09-01

# письма от конкретного отправителя
python yandex_imap_reader.py --from boss@company.ru --limit 50

# другая папка (например, «Рассылки»)
python yandex_imap_reader.py --mailbox "Рассылки" --days 30

# экспорт в CSV
python yandex_imap_reader.py --days 30 --csv inbox_last30.csv


--limit N            Сколько писем показать (по умолчанию 20)
--days N             Письма за N последних дней
--since YYYY-MM-DD   Письма с указанной даты (перекрывает --days)
--from EMAIL         Фильтр по отправителю
--unseen             Только непрочитанные
--csv FILE.csv       Сохранить результат в CSV
--mailbox NAME       Папка IMAP (по умолчанию INBOX)

Запуск:
папки 
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!python list_folders.py

письма 
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!python yandex_imap_reader.py


Возможные ошибки

AUTHENTICATIONFAILED / LOGIN failed — неверный пароль приложения или IMAP не включён.

Нет писем по фильтру — проверьте без параметров или увеличьте --days.

Кракозябры в тексте — редкие письма с экзотической кодировкой.

PowerShell не активирует venv — используйте Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned.
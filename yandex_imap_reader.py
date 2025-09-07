import os
import re
import csv
import argparse
import email
from email.header import decode_header, make_header
from datetime import datetime, timedelta, date
from imapclient import IMAPClient

IMAP_HOST = "imap.yandex.ru"
IMAP_PORT = 993
MAILBOX = "INBOX"

MONTHS_EN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

def imap_date(d: date) -> str:
    # IMAP ожидает английские сокращения месяцев, независимо от локали
    return f"{d.day:02d}-{MONTHS_EN[d.month-1]}-{d.year}"

def dh(s: str | None) -> str:
    if not s:
        return ""
    try:
        return str(make_header(decode_header(s)))
    except Exception:
        return s

def strip_html(html: str) -> str:
    # очень простой «обезвреживатель» HTML → текст
    text = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = re.sub(r"[ \t\r\n]+", " ", text)
    return text.strip()

def get_first_text(msg) -> str:
    if msg.is_multipart():
        # 1) text/plain в приоритете
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True) or b""
                charset = part.get_content_charset() or "utf-8"
                try:
                    return payload.decode(charset, errors="replace")
                except Exception:
                    return payload.decode("utf-8", errors="replace")
        # 2) fallback на text/html
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True) or b""
                charset = part.get_content_charset() or "utf-8"
                try:
                    html = payload.decode(charset, errors="replace")
                except Exception:
                    html = payload.decode("utf-8", errors="replace")
                return strip_html(html)
    else:
        if msg.get_content_type().startswith("text/"):
            payload = msg.get_payload(decode=True) or b""
            charset = msg.get_content_charset() or "utf-8"
            try:
                return payload.decode(charset, errors="replace")
            except Exception:
                return payload.decode("utf-8", errors="replace")
    return ""

def build_search_criteria(days: int | None, unseen: bool, since: str | None, query_from: str | None) -> list:
    crit = []
    if unseen:
        crit.append("UNSEEN")
    if query_from:
        crit += ["FROM", query_from]
    if days is not None and days > 0:
        crit += ["SINCE", imap_date(date.today() - timedelta(days=days))]
    if since:
        # если явно задан since=YYYY-MM-DD, он перекрывает days
        y,m,d = map(int, since.split("-"))
        crit += ["SINCE", imap_date(date(y,m,d))]
    if not crit:
        crit = ["ALL"]
    return crit

def fetch_messages(user: str, app_password: str, limit: int, criteria: list, mailbox: str = "INBOX") -> list[dict]:
    with IMAPClient(host=IMAP_HOST, port=IMAP_PORT, ssl=True) as client:
        client.login(user, app_password)
        client.select_folder(mailbox)
        uids = client.search(criteria)
        if not uids:
            return []
        uids_sorted = sorted(uids, reverse=True)[:limit]
        fetched = client.fetch(uids_sorted, ["RFC822"])
        rows = []
        # выводим по дате убыв.
        for uid in sorted(fetched.keys(), reverse=True):
            raw = fetched[uid][b"RFC822"]
            msg = email.message_from_bytes(raw)
            subject = dh(msg.get("Subject"))
            from_ = dh(msg.get("From"))
            date_hdr = dh(msg.get("Date"))
            text = get_first_text(msg).replace("\r", "").strip()
            preview = (text[:200] + "…") if len(text) > 200 else text
            rows.append({
                "uid": uid,
                "subject": subject,
                "from": from_,
                "date": date_hdr,
                "preview": preview
            })
        return rows

def main():
    ap = argparse.ArgumentParser(description="Яндекс.Почта IMAP: чтение входящих (темы/отправители/дата/превью)")
    ap.add_argument("--limit", type=int, default=20, help="сколько последних писем показать")
    ap.add_argument("--days", type=int, help="фильтр: за N последних дней")
    ap.add_argument("--since", type=str, help="фильтр: с даты YYYY-MM-DD (перекрывает --days)")
    ap.add_argument("--from", dest="from_", type=str, help="фильтр по отправителю (email)")
    ap.add_argument("--unseen", action="store_true", help="только непрочитанные")
    ap.add_argument("--csv", type=str, help="сохранить результат в CSV-файл")
    ap.add_argument("--mailbox", type=str, default="INBOX", help="ящик/папка IMAP (по умолч. INBOX)")
    args = ap.parse_args()

    user = os.environ.get("YANDEX_EMAIL")
    pwd  = os.environ.get("YANDEX_APP_PASSWORD")
    if not user or not pwd:
        raise SystemExit("Перед запуском установите переменные окружения YANDEX_EMAIL и YANDEX_APP_PASSWORD.")

    criteria = build_search_criteria(args.days, args.unseen, args.since, args.from_)
    try:
        rows = fetch_messages(user, pwd, args.limit, criteria, mailbox=args.mailbox)
    except Exception as e:
        raise SystemExit(f"Ошибка IMAP/логина: {e}")

  
    MAILBOX = args.mailbox

    criteria = build_search_criteria(args.days, args.unseen, args.since, args.from_)
    try:
        rows = fetch_messages(user, pwd, args.limit, criteria)
    except Exception as e:
        raise SystemExit(f"Ошибка IMAP/логина: {e}")

    if not rows:
        print("Писем по заданному фильтру не найдено.")
        return

    for r in rows:
        print(f"UID {r['uid']}")
        print(f"  Тема: {r['subject']}")
        print(f"  От:   {r['from']}")
        print(f"  Дата: {r['date']}")
        print(f"  Текст: {r['preview']}\n")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["uid","subject","from","date","preview"])
            w.writeheader()
            w.writerows(rows)
        print(f"Сохранено в {args.csv}")

if __name__ == "__main__":
    main()

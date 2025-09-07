import os
from imapclient import IMAPClient

IMAP_HOST="imap.yandex.ru"; IMAP_PORT=993
user=os.environ["YANDEX_EMAIL"]; pwd=os.environ["YANDEX_APP_PASSWORD"]

with IMAPClient(IMAP_HOST, IMAP_PORT, ssl=True) as c:
    c.login(user, pwd)
    for flags, delim, name in c.list_folders():
        print(name.decode() if isinstance(name, bytes) else name)

import re
import urllib.request

SITI = {
    "PlayStation Direct": "https://www.playstation.com/it-it/consoles/ps5/shop-all/",
    "Unieuro": "https://www.unieuro.it",
    "Euronics": "https://www.euronics.it",
    "MediaWorld": "https://www.mediaworld.it",
    "GameStop": "https://www.gamestop.it",
    "Comet": "https://www.comet.it",
}

for nome, url in SITI.items():
    richiesta = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(richiesta, timeout=20) as r:
            html = r.read().decode("utf-8", "ignore")
            titolo = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            print(nome, r.status, len(html), titolo.group(1).strip() if titolo else "-")
    except Exception as errore:
        print(nome, "ERRORE:", errore)

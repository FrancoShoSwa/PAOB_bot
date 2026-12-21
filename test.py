import json
import re
import urllib.request

with open("link.txt", encoding="utf-8") as f:
    PRODOTTI = [riga.strip() for riga in f if riga.strip().startswith("http")]

def offerte(nodo):
    if isinstance(nodo, dict):
        if "price" in nodo or "lowPrice" in nodo:
            yield nodo
        for valore in nodo.values():
            yield from offerte(valore)
    elif isinstance(nodo, list):
        for valore in nodo:
            yield from offerte(valore)

for url in PRODOTTI:
    try:
        richiesta = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(richiesta, timeout=20) as r:
            html = r.read().decode("utf-8", "ignore")
        blocchi = re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", html, re.S | re.I)
        trovate = False
        for blocco in blocchi:
            try:
                dati = json.loads(blocco)
            except ValueError:
                continue
            for o in offerte(dati):
                trovate = True
                print(url, o.get("price", o.get("lowPrice")), o.get("availability", "?"))
        if not trovate:
            print(url, "nessun dato strutturato")
    except Exception as errore:
        print(url, "ERRORE:", errore)

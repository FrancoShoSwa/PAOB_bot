import html, json, os, re, urllib.parse, urllib.request

PREZZO_MAX = 300
FILE_STATO = "stato.json"

with open("link.txt", encoding="utf-8") as f:
    PRODOTTI = [riga.strip() for riga in f if riga.strip().startswith("http")]
    
def offerte(nodo):
    if isinstance(nodo, dict):
        if "price" in nodo or "lowPrice" in nodo:
            yield nodo
        for v in nodo.values():
            yield from offerte(v)
    elif isinstance(nodo, list):
        for v in nodo:
            yield from offerte(v)

def controlla(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        pagina = r.read().decode("utf-8", "ignore")
    trovate = []
    for blocco in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", pagina, re.S | re.I):
        try:
            trovate += list(offerte(json.loads(blocco)))
        except ValueError:
            pass
    if not trovate:
        raise ValueError("nessun dato strutturato")
    prezzi = [float(o.get("price", o.get("lowPrice"))) for o in trovate
              if str(o.get("availability", "")).endswith("InStock")]
    t = re.search(r"<title[^>]*>(.*?)</title>", pagina, re.S | re.I)
    testo = html.unescape(pagina).lower().replace("’", "'")
    print("DEBUG", [o.get("availability") for o in trovate], testo.count("non disponibile per l'acquisto"), testo.count("aggiungi al carrello"))
    if "playstation.com" in url and "non disponibile per l'acquisto" in testo:
        prezzi = []
    titolo = html.unescape(t.group(1).strip()) if t else "PS5"
    return titolo, min(prezzi, default=None)

def invia(testo):
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_TOKEN']}/sendMessage"
    dati = urllib.parse.urlencode({"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": testo}).encode()
    urllib.request.urlopen(url, data=dati, timeout=20).close()

try:
    with open(FILE_STATO) as f:
        stato = json.load(f)
except FileNotFoundError:
    stato = {}

errori = 0
lista = list(dict.fromkeys(PRODOTTI))
for url in lista:
    try:
        titolo, prezzo = controlla(url)
        print(prezzo, url)
        if prezzo is not None and prezzo <= PREZZO_MAX:
            if url not in stato or prezzo < stato[url]:
                invia(f"🎮 Disponibile a {prezzo:.2f} €\n{titolo}\n{url}")
            stato[url] = prezzo
        else:
            stato.pop(url, None)
    except Exception as e:
        errori += 1
        print("ERRORE", url, e)

with open(FILE_STATO, "w") as f:
    json.dump(stato, f, indent=2)

if errori == len(lista):
    raise SystemExit("Tutti i controlli sono falliti")

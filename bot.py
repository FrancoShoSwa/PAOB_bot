import html, json, os, re, urllib.parse, urllib.request

PREZZO_MAX = 700
FILE_STATO = "stato.json"

PRODOTTI = [
    "https://www.playstation.com/it-it/ps5/1-tb-disc/product/PSD001-PSDE01929_59-PS5CONSOLEHB2OYE/",
    "https://www.playstation.com/it-it/ps5/1-tb-disc/product/two-dualsense-wireless-controllers-bundle/",
    "https://www.playstation.com/it-it/ps5/1-tb-disc/product/ea-sports-fc-26-bundle/",
    "https://www.playstation.com/it-it/ps5/1-tb-disc/product/fortnite-flowering-chaos-bundle/",
    "https://www.playstation.com/it-it/ps5/certified-refurbished-ps5-slim/product/PSD001-PSDE00233_59-PS5GRADEDCLIZSLE/",
    "https://www.playstation.com/it-it/ps5/certified-refurbished-ps5-slim-digital-edition/product/PSD001-PSDE00234_23-PS5GRADEDDMBTOTE/",
    "https://www.playstation.com/it-it/ps5/certified-refurbished/product/PSD001-PSDE01840_63-PS5GRADEDCEC7XZE/",
    "https://www.playstation.com/it-it/ps5/playstation-digital-edition-console-model-group-slim/product/playstation-5-digital-edition-two-dualsense-wireless-controllers-bundle/",
    "https://www.playstation.com/it-it/ps5/digital-edition-825-gb/product/digital-edition-825-gb-two-dualsense-bundle/",
    "https://www.playstation.com/it-it/ps5/digital-edition-825-gb/product/PSD001-PSDE01916_79-PS5DIGITALKKBAEE/",
    "https://www.playstation.com/it-it/ps5/digital-edition-825-gb/product/ea-sports-fc-26-bundle/",
    "https://www.playstation.com/it-it/ps5/digital-edition-825-gb/product/digital-edition-825-gb-two-dualsense-bundle/",
    
    "https://www.euronics.it/gaming/playstation-5/console-ps5/sony-computer---bundle-console-playstation%C2%AE5-1-tb---due-controller/252013400.html",
    "https://www.euronics.it/gaming/playstation-5/console-ps5/sony-computer---bundle-console-ps5%C2%AE---cobalt-star-di-fortnite%C2%AE-white/242016626.html",
    "https://www.euronics.it/gaming/playstation-5/console-ps5/sony-computer---bundle-ps5%C2%AE-edizione-digitale---cobalt-star-di-for-white/242016627.html",
    "https://www.euronics.it/gaming/playstation-5/console-ps5/sony-computer---ps5-standard-d-dualsense-white/242001594.html",
    "https://www.euronics.it/gaming/playstation-5/console-ps5/sony-computer---playstation-5-digital-edition-%28model-group---slim%29/232012944.html",
    "https://www.euronics.it/gaming/playstation-5/console-ps5/sony-computer---console-playstation-5-%28model-group---slim%29/232012886.html",
    
]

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

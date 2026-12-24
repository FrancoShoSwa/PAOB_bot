import html, json, os, re, time, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

PREZZO_MAX = 700

with open("link.txt", encoding="utf-8") as f:
    # dict.fromkeys elimina i link doppi mantenendo l'ordine
    PRODOTTI = list(dict.fromkeys(riga.strip() for riga in f if riga.strip().startswith("http")))

def offerte(nodo):
    if isinstance(nodo, dict):
        if "price" in nodo or "lowPrice" in nodo:
            yield nodo
        for v in nodo.values():
            yield from offerte(v)
    elif isinstance(nodo, list):
        for v in nodo:
            yield from offerte(v)

def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for tentativo in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            if tentativo == 2:
                raise
            time.sleep(3)

def controlla(url):
    pagina = scarica(url)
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
    testo = html.unescape(pagina).lower()
    if "playstation.com" in url and "aggiungi al carrello" not in testo:
        prezzi = []
    t = re.search(r"<title[^>]*>(.*?)</title>", pagina, re.S | re.I)
    titolo = html.unescape(t.group(1).strip()) if t else "PS5"
    return titolo, min(prezzi, default=None)

def invia(messaggio):
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_TOKEN']}/sendMessage"
    dati = urllib.parse.urlencode({"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": messaggio}).encode()
    for tentativo in range(3):
        try:
            urllib.request.urlopen(url, data=dati, timeout=20).close()
            return True
        except Exception as e:
            print("Invio Telegram fallito:", e)
            if tentativo < 2:
                time.sleep(5)
    return False

try:
    with open("stato.json") as f:
        stato = json.load(f)
except (FileNotFoundError, ValueError):
    stato = {}

errori = []
for url in PRODOTTI:
    try:
        titolo, prezzo = controlla(url)
        print(prezzo, url)
        if prezzo is None or prezzo > PREZZO_MAX:
            stato.pop(url, None)
            continue
        voce = stato.get(url)
        if not isinstance(voce, dict):
            voce = {"inviati": 0, "ultimo": 0}
        if voce["inviati"] < 3 and time.time() - voce["ultimo"] >= 9 * 60:
            if invia(f"🎮 Disponibile a {prezzo:.2f} €\n{titolo}\n{url}"):
                stato[url] = {"inviati": voce["inviati"] + 1, "ultimo": time.time()}
    except Exception as e:
        errori.append(url)
        print("ERRORE", url, e)

if set(errori) - set(stato.get("errori", [])):
    n = len(errori)
    frase = "link non è leggibile" if n == 1 else "link non sono leggibili"
    if invia(f"⚠️ {n} {frase}: controlla il log su GitHub"):
        stato["errori"] = errori
else:
    stato["errori"] = errori

adesso = datetime.now(ZoneInfo("Europe/Rome"))
if adesso.hour >= 9 and stato.get("vivo") != str(adesso.date()):
    letti = len(PRODOTTI) - len(errori)
    if invia(f"✅ Il bot è attivo: letti {letti} link su {len(PRODOTTI)}"):
        stato["vivo"] = str(adesso.date())

with open("stato.json", "w") as f:
    json.dump(stato, f, indent=2)

import json
import re
import urllib.request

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

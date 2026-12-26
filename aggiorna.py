"""Aggiunge a videos.json i nuovi video e le nuove live del canale.
Lo esegue GitHub da solo: non serve lanciarlo a mano."""
import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

CANALE = "UCBk4ZiLfXSFv4s_b3lnT2kA"
FEED = "https://www.youtube.com/feeds/videos.xml?playlist_id="
PLAYLIST = [
    "UULF" + CANALE[2:],                    # video lunghi (senza Short)
    "UULV" + CANALE[2:],                    # live
    "PL8v8kar5pSH4WBip3ySivXgOY6Jabqbj7",   # podcast "Chiacchiere sui GDR"
]
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def scarica(url, attese=(0, 10, 30, 60)):
    """YouTube a volte risponde con un errore temporaneo: riprova con calma."""
    for i, attesa in enumerate(attese):
        time.sleep(attesa)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "gdrunplugged.github.io (aggiornamento elenco video)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as err:
            print("tentativo", i + 1, err)
            if i == len(attese) - 1:
                raise


def leggi(xml):
    for e in ET.fromstring(xml).findall("a:entry", NS):
        if e.findtext("yt:channelId", CANALE, NS) not in (CANALE, CANALE[2:]):
            continue
        yield {
            "id": e.findtext("yt:videoId", namespaces=NS),
            "titolo": e.findtext("a:title", namespaces=NS),
            "data": e.findtext("a:published", namespaces=NS),
            "data_certa": True,
        }


def unisci(video, nuovi):
    per_id = {v["id"]: v for v in video}
    for n in nuovi:
        if n["id"] and n["titolo"]:
            per_id[n["id"]] = {**per_id.get(n["id"], {}), **n}
    return sorted(per_id.values(), key=lambda v: v["data"], reverse=True)


def main():
    with open("videos.json", encoding="utf-8") as f:
        video = json.load(f)
    letti = 0
    for p in PLAYLIST:
        try:
            nuovi = list(leggi(scarica(FEED + p)))
            video = unisci(video, nuovi)
            letti += 1
            print(p, len(nuovi), "video")
        except Exception as err:
            print("::warning::Elenco non letto:", p, err)
    if not letti:
        print("::warning::YouTube non ha risposto: il sito resta com'era, si riprova al prossimo giro.")
        return
    with open("videos.json", "w", encoding="utf-8") as f:
        json.dump(video, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())

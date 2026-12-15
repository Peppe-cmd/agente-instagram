
import re
from camoufox.sync_api import Camoufox


class AutomazioneWeb:

    def __init__(self):
        self.browser = None
        self.page = None
        self.camoufox = None

    def avvia(self):
        self.camoufox = Camoufox(headless=False)
        self.browser = self.camoufox.__enter__()
        self.page = self.browser.new_page()
        print("[CAMOUFOX] Browser avviato")

    def apri_pagina(self, url):
        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )
        print(f"[CAMOUFOX] Pagina aperta: {url}")
        return self.page.title()

    def leggi_contenuto(self):
        return self.page.locator("body").inner_text()

    def estrai_dati_profilo(self):
        self.page.wait_for_timeout(5000)

        dati = {}

        selettori = {
            "titolo": "meta[property='og:title']",
            "descrizione": "meta[property='og:description']",
            "descrizione_standard": "meta[name='description']"
        }

        for nome, selettore in selettori.items():
            elemento = self.page.locator(selettore)

            if elemento.count() > 0:
                dati[nome] = elemento.first.get_attribute("content")
            else:
                dati[nome] = None

        return dati

    def estrai_link_post(self, username):
        print("[INSTAGRAM] Ricerca dei post pubblici...")
        self.page.wait_for_timeout(3000)

       
        link_post = self.page.locator(
            "a[href*='/p/'], a[href*='/reel/']"
        ).evaluate_all("""
            (elementi, username) => {
                const link = elementi.map(a => a.href);

                return [...new Set(link)].filter(url => {
                    const parti = new URL(url).pathname
                        .split('/')
                        .filter(Boolean);

                    return (
                        parti.length >= 2 &&
                        parti[0] === username &&
                        ['p', 'reel'].includes(parti[1])
                    );
                });
            }
        """, username)


        print(f"[INSTAGRAM] Post individuati: {len(link_post)}")
        return link_post [:4]

   
    def estrai_like_post(self, link_post):

        risultati = []

        for numero, url in enumerate(link_post, start=1):

            print(
                f"\n[INSTAGRAM] Analisi post "
                f"{numero}/{len(link_post)}"
            )

            try:
                self.page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                self.page.wait_for_timeout(3000)

                descrizione = self.page.locator(
                    "meta[property='og:description']"
                )

                testo = ""

                if descrizione.count() > 0:
                    testo = (
                        descrizione.first.get_attribute("content") or ""
                    )

                corrispondenza_like = re.search(
                    r'([\d.,]+[KMB]?)\s+likes?',
                    testo,
                    re.IGNORECASE
                )

                corrispondenza_commenti = re.search(
                    r'([\d.,]+[KMB]?)\s+comments?',
                    testo,
                    re.IGNORECASE
                )

                like = (
                    corrispondenza_like.group(1)
                    if corrispondenza_like
                    else None
                )

                commenti = (
                    corrispondenza_commenti.group(1)
                    if corrispondenza_commenti
                    else None
                )

                risultati.append({
                    "url": url,
                    "like": like,
                    "commenti": commenti,
                    "descrizione": testo,
                    "disponibile": like is not None
                })

                print(f"[INSTAGRAM] Like: {like or 'Non disponibili'}")
                print(
                    f"[INSTAGRAM] Commenti: "
                    f"{commenti or 'Non disponibili'}"
                )

            except Exception as errore:

                

                print(f"[ERRORE] {errore}")

        return risultati

    def chiudi(self):
        if self.camoufox:
            self.camoufox.__exit__(None, None, None)
            self.camoufox = None
            self.browser = None
            self.page = None
            print("[CAMOUFOX] Browser chiuso")

from datetime import datetime
from pathlib import Path
import csv
import re

def salva_log(username, titolo, dati, risultati_like):

    cartella_log = Path("logs")
    cartella_log.mkdir(exist_ok=True)

    data_ora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    nome_file = f"log_{username}_{data_ora}.txt"
    percorso = cartella_log / nome_file

    with open(percorso, "w", encoding="utf-8") as file:

        file.write("=" * 50 + "\n")
        file.write("       REPORT ESTRAZIONE INSTAGRAM\n")
        file.write("=" * 50 + "\n\n")

        file.write(f"Profilo analizzato: @{username}\n")
        file.write(f"Data estrazione: {datetime.now()}\n")
        file.write(f"Titolo: {titolo}\n\n")

        file.write("-" * 50 + "\n")
        file.write("DATI PUBBLICI DEL PROFILO\n")
        file.write("-" * 50 + "\n")

        for nome, valore in dati.items():
            file.write(f"{nome}: {valore}\n")

        file.write("\n" + "-" * 50 + "\n")
        file.write("ANALISI DEI POST\n")
        file.write("-" * 50 + "\n")

        for numero, risultato in enumerate(
            risultati_like, start=1
        ):

            file.write(f"\nPOST {numero}\n")
            file.write(f"URL: {risultato['url']}\n")
            file.write(
                f"Like: {risultato['like'] or 'Non disponibili'}\n"
            )
            file.write(
                f"Commenti: {risultato['commenti'] or 'Non disponibili'}\n"
            )

        file.write("\n" + "=" * 50 + "\n")
        file.write("FINE REPORT\n")
        file.write("=" * 50 + "\n")

    print(f"\n[LOG] Report salvato: {percorso}")

    return percorso

from automazione import AutomazioneWeb


def main():

    username = input(
        "Quale profilo Instagram vuoi analizzare? "
    ).strip().lstrip("@")

    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
        print("[ERRORE] Nome profilo non valido.")
        return

    browser = AutomazioneWeb()

    try:
        browser.avvia()

        url = f"https://www.instagram.com/{username}/"

        titolo = browser.apri_pagina(url)

        print("\n[TITOLO]")
        print(titolo)

        print("\n[DATI PUBBLICI DEL PROFILO]")

        dati = browser.estrai_dati_profilo()

        for nome, valore in dati.items():
            print(f"{nome}: {valore}")

        print("\n[POST PUBBLICI]")

        post = browser.estrai_link_post(username)

        for numero, link in enumerate(post, start=1):
            print(f"Post {numero}: {link}")

        print("\n[LIKE DEI POST]")

        risultati_like = browser.estrai_like_post(post)

      
        for risultato in risultati_like:
            print(f"\nPost: {risultato['url']}")
            print(f"Like: {risultato['like'] or 'Non disponibili'}")
            print(f"Commenti: {risultato['commenti'] or 'Non disponibili'}")
        nome_file = f"rapporto_instagram_{username}.csv"
        salva_log(
            username,
            titolo,
            dati,
            risultati_like
        )
        with open(
            nome_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            scrittore = csv.writer(file, delimiter=";")

            scrittore.writerow(["TIPO", "URL", "DATO", "VALORE"])

            for nome, valore in dati.items():
                scrittore.writerow([
                    "PROFILO",
                    url,
                    nome,
                    valore
                ])

            for risultato in risultati_like:
                scrittore.writerow([
                    "POST",
                    risultato["url"],
                    "LIKE",
                    risultato["like"] or "Non disponibili"
                ])

        print(f"\n[REPORT] File creato: {nome_file}")

        input("\nPremi INVIO per chiudere il browser...")

    except Exception as errore:
        print(f"[ERRORE] {errore}")

    finally:
        browser.chiudi()


if __name__ == "__main__":
    main()




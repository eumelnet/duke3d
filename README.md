# Duke Nukem 3D 1.3D im Browser

Einzelspieler mit deutscher Startseite und englischem Originalspiel. Die drei Episoden laufen mit EDuke32 als WebAssembly. Benötigt wird die eigene DOS-Vollversion 1.3D mit genau 26.524.524 Byte, keine Atomic Edition oder Shareware.

## Schnellstart

Im Projektverzeichnis mit Python 3.12:

```sh
python3 import_duke3d.py /mnt/d/GAMES/DUKE3D
python3 build.py
python3 start.py
```

[Lokal spielen](http://127.0.0.1:8087/) → Hauptmenü oder Episode und Level wählen → **Spiel starten**. Der Direkteinstieg verwendet Schwierigkeit 2. Für andere Schwierigkeiten das Hauptmenü nutzen.

Der Import prüft Kopf, Pflichtdateien, Startkarten und SHA-256 und kopiert nur `DUKE3D.GRP` nach `data/`. Alternativ ohne Import im Browser auswählen (kein Upload) oder `DUKE3D_DATA=/mnt/d/GAMES/DUKE3D PORT=8087 python3 start.py` nutzen. Die Dateiauswahl gilt bis zum Neuladen. Der Browser benötigt localhost oder HTTPS für die Prüfung.

Der Build läuft unabhängig vom Import. Beim ersten Start ohne `dist/index.html` baut der Server automatisch. Downloads werden nach SHA-256 geprüft und in `.cache/` abgelegt. Nach Änderungen `python3 build.py` wiederholen. Für den Spielbetrieb sind danach keine externen Dienste erforderlich.

## Steuerung und Spielstände

Klick ins Bild aktiviert Mausfang und Ton. Maus nach vorne oder hinten schieben zum Laufen, nach links oder rechts zum Drehen. Für vertikales Zielen das Häkchen auf der Startseite setzen oder im Spiel unter **Options → Mouse Setup → Vertical aiming** auf **Yes** stellen. **No** schaltet zurück zum Laufen.

| Taste | Aktion |
| --- | --- |
| ↑ / ↓ oder W / S | Vorwärts / rückwärts laufen |
| ← / → | Links / rechts drehen |
| Komma / Punkt | Seitwärts nach links / rechts gehen |
| Leertaste oder E | Türen öffnen, Schalter bedienen, nach dem Tod neu starten |
| A | Springen |
| Z | Ducken |
| Linke oder rechte Strg-Taste, linke Maustaste | Feuern |
| Esc | Menü öffnen oder Maus freigeben |

Vollbild über die Schaltfläche oben rechts. [Getesteter Cheat](CHEAT.md).

F2 → neuen Eintrag wählen → Namen bestätigen. F3 → Spielstand auswählen und bestätigen. Die `saveNNNN.esv` liegen in IndexedDB pro Browserprofil, Protokoll, Host und Port. Website-Daten löschen entfernt die Spielstände. DOS-Spielstände und Einstellungen werden nicht importiert. Die Spiegelung übernimmt abgeschlossene Schreibvorgänge, keine Löschungen im Spielmenü. Änderungen an der Tastaturbelegung sind nur für die Sitzung gültig.

## Docker und Kubernetes

```sh
docker build -t duke3d-web:local .
docker run --rm -p 127.0.0.1:8087:8080 -v "$PWD/data:/usr/share/nginx/html/data:ro" duke3d-web:local
```

Vorher lokalen Python-Server beenden. Das Image enthält keine GRP. Ohne Mount die lokale Auswahl verwenden. Der [Workflow](.github/workflows/docker.yml) veröffentlicht bei Push auf main oder v*-Tags unter `ghcr.io/<owner>/<repository>`. PRs und manuelle Starts prüfen nur.

Das [Manifest](k8s/deployment.yaml) plant `duke3d-web` im Namespace `spiele` mit `local-path`, PVC `duke3d-data` (DUKE3D.GRP im Stamm), Nginx-Ingress, OAuth und TLS über `letsencrypt` für `duke3d.b.eumel.de`. `ghcr.io/eumelnet/duke3d:latest` ist ein Platzhalter. Vor einem Rollout tatsächlichen Repositorynamen, veröffentlichten Tag oder Digest, DNS und Clusterkontext prüfen.

## Quellen und Lizenzen

[DigitalCyberSoft/eduke32-wasm v0.2.4](https://github.com/DigitalCyberSoft/eduke32-wasm/tree/37b56eefaf8125eaa853c417512019cc7ad94b81) liefert die JS- und WASM-Laufzeit. Die Upstream-Archive enthalten auch Shareware, die der Build ausschließt. Die Startseite verlinkt `source.tar.gz` mit Engine-Quellen, Buildskripten, Anpassungen und Lizenztexten (insbesondere `package/common/gpl-2.0.txt` und `package/common/buildlic.txt`). Für Build gelten eigene Lizenzbedingungen. Die Spieldaten unterliegen ihren eigenen Rechten.

`build.py` entfernt den Emscripten-Datenvorlader. Der Launcher schreibt die geprüfte GRP ins virtuelle Dateisystem. Zwei versionsgebundene Änderungen in `ReadSaveGameHeaders_Internal` verwenden vorreservierte Listen für die vierstelligen Spielstandnummern statt der im Browser abstürzenden Speicherneuzuweisungen. Die Speicheradressen in `index.html` gelten nur für dieses geprüfte WASM. Bei Enginewechsel Anpassung und Speicher-/Ladetest wiederholen.

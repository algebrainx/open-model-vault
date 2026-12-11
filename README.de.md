# Open Model Vault

**Ein Katalog offener Modelle plus ein kleines Werkzeug zum Herunterladen, Prüfen und Sichern, damit du behältst, worauf du dich verlässt, auch wenn sich eine Plattform ändert.**

[🇬🇧 English](README.md) · 🇩🇪 Deutsch

## Die Idee

Modellgewichte sind viel zu groß für ein Git-Repo (GitHub lehnt Dateien über 100 MB ab; ein 7B-Modell hat bei 4 Bit etwa 4,5 GB, ein 70B-Modell etwa 40 GB). Dieses Repo enthält deshalb **keine** Gewichte, sondern:

1. **Einen Katalog** ([docs/catalog.md](docs/catalog.md)) mit Lizenz, Größe und Speicherbedarf je Modell.
2. **Einen Downloader**, der erst die Dateiliste zeigt, dann mit Fortsetzen lädt, Spiegel-Server nutzt und SHA-256-Prüfsummen kontrolliert.
3. **Eine Prüfung**, die deinen Backup-Ordner später gegen `SHA256SUMS` testet (kompatibel mit `sha256sum -c`).
4. **Einen Passt-es-Check** für deine Grafikkarte oder deinen RAM.

Das Backup liegt auf **deiner** Platte: externe Festplatte oder NAS. Nur Standardbibliothek, kein `pip install`.

## Schnellstart

```bash
git clone https://github.com/algebrainx/open-model-vault && cd open-model-vault
python -m vault list
python -m vault search apache                 # Modelle per Stichwort finden
python -m vault fit --memory 8                  # was passt in 8 GB (4 Bit)
python -m vault pull qwen2.5-7b-instruct        # zeigt Dateien und Gesamtgröße, lädt noch NICHTS
python -m vault pull qwen2.5-7b-instruct --yes --out /mnt/backup/models
python -m vault verify /mnt/backup/models/Qwen__Qwen2.5-7B-Instruct
```

- `pull` zeigt immer zuerst die Gesamtgröße und startet erst mit `--yes`. Prüfe vorher Speicherplatz und **Lizenz**.
- Gesperrte Modelle (Llama, Gemma) brauchen eine akzeptierte Lizenz auf der Quellseite und `HF_TOKEN`.
- Spiegel-Server: `--endpoint` mehrfach angeben. Abgebrochene Downloads werden fortgesetzt, Dateien mit falscher Prüfsumme gelöscht.

## Backup-Tipps

- Zwei Kopien auf zwei Medien (zum Beispiel externe SSD und NAS), bei wichtigen Modellen eine dritte außer Haus.
- Gewichte **und** Tokenizer/Config sichern.
- `vault verify` alle paar Monate laufen lassen.
- Die Lizenz jedes Modells neben die Dateien legen.

## Ehrliche Grenzen

- Der Start-Katalog hat zehn bekannte Modelle, die ich sicher beschreiben konnte. Er behauptet **nicht**, die "besten" zu enthalten, das ändert sich ständig. Neue Modelle trägst du in `data/models.json` ein.
- Größen im Katalog sind **Schätzungen**. Echte Größen und Prüfsummen kommen beim Download von der Quelle.
- Prüfsummen erkennen Beschädigung, keinen bösartigen Upload.
- Ob du ein Modell kopieren oder weitergeben darfst, hängt von der Lizenz ab. Das Werkzeug lädt für **deinen eigenen** Gebrauch. Keine Rechtsberatung.

## Lizenz

MIT für den Code. Jedes Modell hat seine eigene Lizenz.

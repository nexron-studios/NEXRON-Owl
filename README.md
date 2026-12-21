<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/readme-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/brand/readme-banner-light.svg">
  <img src="docs/brand/readme-banner-dark.svg" alt="Owl by NEXRON Studios: Your Claude Code quota, the PC and the music, on one small screen" width="100%">
</picture>

<br><br>

<img src="https://img.shields.io/badge/Raspberry_Pi-7%22_kiosk-7ab8ee?style=flat-square&labelColor=07090d&logo=raspberrypi&logoColor=f4f6fa" alt="Raspberry Pi 7-inch kiosk">
<img src="https://img.shields.io/badge/Tauri-desktop-7ab8ee?style=flat-square&labelColor=07090d&logo=tauri&logoColor=f4f6fa" alt="Tauri desktop app">
<img src="https://img.shields.io/badge/Vue-3-7ab8ee?style=flat-square&labelColor=07090d&logo=vuedotjs&logoColor=f4f6fa" alt="Vue 3">
<img src="https://img.shields.io/badge/FastAPI-local_only-7ab8ee?style=flat-square&labelColor=07090d&logo=fastapi&logoColor=f4f6fa" alt="FastAPI, local only">
<img src="https://img.shields.io/badge/Spotify-cover_colours-7ab8ee?style=flat-square&labelColor=07090d&logo=spotify&logoColor=f4f6fa" alt="Spotify, colours from the cover">
<img src="https://img.shields.io/badge/license-MIT-7ab8ee?style=flat-square&labelColor=07090d" alt="MIT license">

</div>

<br>

**Owl** ist ein Dashboard für ein kleines Touchdisplay neben dem Monitor. Es
zeigt, wie viel von den Kontingenten für **Claude Code** und **Codex** noch
übrig ist, was der PC gerade leistet und welcher Titel läuft. Ein lokaler
FastAPI-Dienst liest alles aus Dateien und Schnittstellen, die ohnehin auf dem
Rechner liegen. Das Vue-Frontend spricht nur mit diesem Dienst, nie direkt mit
einem Anbieter und nie mit einem Token.

|  |  |
| --- | --- |
| 🦉 **Kontingent** | Restkontingent je Claude-Login mit Reset-Countdown und Tarif, Codex als Stand in der Kopfzeile. |
| 🖥️ **PC** | Auslastung von CPU, GPU und Arbeitsspeicher, dazu Temperatur und Leistung der Grafikkarte. |
| 🎵 **Musik** | Der laufende Spotify-Titel mit Steuerung; der Hintergrund nimmt die Farben des Covers an. |

![Owl auf dem 7"-Panel: Uhr und Wetter, PC-Auslastung, Spotify-Player und zwei Claude-Kacheln](docs/screenshots/dashboard.webp)

```mermaid
%%{init: {"theme": "base", "themeVariables": {"background": "#07090d", "primaryColor": "#151a22", "primaryTextColor": "#f4f6fa", "primaryBorderColor": "#2b5a8a", "lineColor": "#7ab8ee", "secondaryColor": "#151a22", "tertiaryColor": "#151a22"}}}%%
flowchart LR
  ui["Vue-Oberfläche<br/>1024 × 600"] -- "/api" --> api["FastAPI<br/>nur 127.0.0.1"]
  api --> quota["OAuth-Usage-Endpunkte<br/>Restkontingent, Reset"]
  api --> logs["~/.claude · ~/.codex<br/>JSONL-Logs"]
  api --> pc["psutil · nvidia-smi<br/>CPU, GPU, RAM"]
  api --> media["Windows-Mediensteuerung<br/>Titel, Cover, Steuerung"]
  classDef brand fill:#7ab8ee,stroke:#7ab8ee,color:#07090d
  class api brand
```

Zielgerät ist ein 7"-Touchdisplay mit 1024 × 600, am Pi oder als eigenes
Fenster neben dem Windows-Desktop. Größere Fenster zeigen dieselbe Anordnung,
zentriert und auf 1280 × 800 begrenzt.

## Schnellstart

```bash
git clone https://github.com/nexron-studios/nexron-TokenScope.git
cd nexron-TokenScope
./start.sh        # Windows: .\start.ps1
```

Voraussetzungen: **Python 3.10+**, **Node.js 22+** und mindestens eine
angemeldete CLI (Claude Code oder Codex). Der Player braucht Windows (er liest
die Mediensteuerung des Systems), die GPU-Werte eine NVIDIA-Karte; fehlt eins,
zeigt die Fläche das an, der Rest läuft weiter. Der erste Lauf richtet venv,
npm-Pakete und Frontend-Build selbst ein und dauert ein paar Minuten; jeder
weitere startet in Sekunden. Danach läuft alles unter
<http://127.0.0.1:8787/> – **ein Prozess, ein Port**. Beenden mit
<kbd>Strg</kbd>+<kbd>C</kbd>.

| Option | Wirkung |
| --- | --- |
| `-Dev` / `--dev` | zusätzlich Vite-Dev-Server mit Hot-Reload auf Port 5173 |
| `-NoBrowser` | Browser nicht automatisch öffnen |
| `-Port 9000` / `NEXRON_TOKENSCOPE_PORT=9000` | anderer Port |
| `-Desktop` (nur `start.ps1`) | statt im Browser im eigenen Fenster im Vollbild |
| `-Monitor smallest` / `4` / `DISPLAY4` (nur `start.ps1`) | auf welchem Bildschirm das Fenster aufgeht |
| `-ListMonitors` (nur `start.ps1`) | zeigt die Bildschirme mit ihrer Nummer |
| `--kiosk` (nur `start.sh`) | Chromium danach im Vollbild starten |

Direkteinstieg in eine Ansicht über den Hash: `#verbrauch`, `#einstellungen`.

### Ohne Anmeldedaten ansehen

```bash
NEXRON_TOKENSCOPE_DEMO_MODE=1 ./start.sh
```

Unter PowerShell: `$env:NEXRON_TOKENSCOPE_DEMO_MODE = 1; .\start.ps1`. Die
Werte sind dann simuliert und in der Oberfläche als **Demo** gekennzeichnet.

### Läuft es?

```bash
curl http://127.0.0.1:8787/api/health
```

`sources` zeigt, welche der vier Quellen gefunden wurden. Steht dort überall
`false`, hat der Dienst die CLI-Dateien nicht gefunden – dann helfen die
`NEXRON_TOKENSCOPE_*_PATH`-Variablen aus der [Konfiguration](#konfiguration).
Dieselbe Übersicht steht in der Oberfläche unter **Einstellungen → Dienst**.

<details>
<summary>Von Hand, ohne Skript</summary>

```bash
cd backend
python3 -m venv .venv                  # Windows: py -m venv .venv
.venv/bin/pip install -r requirements.txt
PYTHONPATH=. .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8787
```

```bash
cd frontend && npm install
npm run build          # dist/ – wird vom Backend ausgeliefert
npm run dev            # http://127.0.0.1:5173, /api wird auf 8787 geproxyt
```

`npm run dev` startet nur das Frontend; das Backend muss daneben laufen, sonst
meldet die Oberfläche *Kein Backend erreichbar*. Wer am Backend arbeitet, hängt
`--reload` an den uvicorn-Aufruf – die Startskripte tun das bewusst nicht, weil
das Panel im Dauerbetrieb keinen Dateiwächter braucht.

</details>

## Woher die Daten kommen

| Frage | Quelle | Robustheit |
| --- | --- | --- |
| Wie viel Kontingent ist noch übrig, wann ist Reset? | OAuth-Usage-Endpunkt | undokumentiert, kann sich ändern |
| Wie viel habe ich diese Woche pro Projekt/Modell verbraucht? | lokale JSONL-Logs | reines Dateisystem, kein Auth, kein Netz |
| Was, wenn der Endpunkt ausfällt? | frische `rate_limits` aus den Codex-Rollout-Logs | aktuelle Momentaufnahme eines aktiven Chats; ältere Werte werden verworfen |

**Tokens** werden bei jedem Poll frisch eingelesen, weil die CLIs sie laufend
erneuern: Keychain-Eintrag `Claude Code-credentials` (macOS) bzw.
`~/.claude/.credentials.json`, für Codex `~/.codex/auth.json`.

Einen abgelaufenen Token erneuert der Dienst **nie selbst** – er liest keinen
`refresh_token` und schreibt nichts in die Credentials. Erneuern darf nur, wer
den Token ausgestellt hat. Also stößt er die CLI mit einem kurzen, nicht
interaktiven Kommando an (`claude doctor`) und prüft am nächsten Abruf, ob
das geholfen hat; das Ergebnis steht als `cli.refresh_recovered` bzw.
`cli.refresh_ineffective` im Log. Höchstens ein Versuch alle fünf Minuten.
Ändert sich die Credential-Datei, wird sofort neu abgefragt, statt das Intervall
abzuwarten – wer die CLI ohnehin von Hand startet, sieht den frischen Stand also
binnen Sekunden.

**Endpunkte** sind `api.anthropic.com/api/oauth/usage` und
`chatgpt.com/backend-api/wham/usage` – derselbe, den die Codex-CLI für `/usage`
fragt. Der ältere `…/backend-api/codex/usage` ist seit September 2026 von
Cloudflare dicht (403 mit HTML-Seite, auch mit gültigem Token). Beide URLs
lassen sich über `NEXRON_TOKENSCOPE_CLAUDE_USAGE_URL` bzw. `…_CODEX_USAGE_URL`
nachziehen – ändert ein Anbieter seine Route, reicht eine Zeile in der `.env`.

Die **JSONL-Auswertung** streamt zeilenweise, cacht je Datei über
`mtime`/`size` und dedupliziert: Claude über `message.id` + `requestId`, Codex
über Differenzen der kumulativen `total_token_usage` statt über Summen. Beim
Abruf wird nur die laufende Sitzung neu gelesen, nicht die ganze Historie.

### Wenn ein Abruf scheitert

Ein einzelner fehlgeschlagener Poll leert keine Kachel: Der Dienst behält den
letzten geglückten Abruf, liefert ihn mit `stale: true` plus `warning` weiter,
und die Oberfläche zeigt **Letzter Stand** samt Grund und ursprünglichem
Zeitstempel. Beim nächsten geglückten Abruf löst sich das von allein. Meldet ein Anbieter `429`, pausiert der Dienst genau
diesen Anbieter – so lange wie `Retry-After` verlangt, sonst 5 Minuten
(maximal 30).

Jeder Anbieter wird einzeln abgesichert abgefragt: Ein kaputter Endpunkt leert
genau eine Kachel, nie das ganze Dashboard. Der `status` sagt, warum
(`auth_missing`, `auth_expired`, `unauthorized`, `rate_limited`, `unreachable`,
`unexpected_shape`), der `source`, woher der Wert stammt (`api`, `logs`, `cli`,
`demo`).

## API

| Route | Zweck |
| --- | --- |
| `GET /api/usage` | aktueller Cache; `?refresh=true` erzwingt einen Poll |
| `GET /api/logs/summary?days=7&group_by=day\|project\|model\|provider` | Auswertung der JSONL-Logs samt Kennzahlen (`insights`) |
| `GET /api/weather` | Wetter am Standort, oder `null` wenn abgeschaltet |
| `GET /api/system` | CPU-, GPU- (über `nvidia-smi`) und Speicherauslastung des PCs |
| `GET /api/media` | was gerade läuft (Windows-Mediensteuerung, Spotify bevorzugt), oder `session: null` |
| `GET /api/media/cover` | Cover des laufenden Titels; `404`, wenn es keins gibt |
| `POST /api/media/control` | `{"action": "play_pause" \| "next" \| "previous" \| "toggle_shuffle"}` |
| `GET /api/batteries` | AirPods (links, rechts, Case) aus ihrer Bluetooth-Werbung und der iPhone-Akku aus Windows; die Schlüssel liest Owl aus der `config.json` des NEXRON-Akku-Widgets |
| `GET /api/health` | Diagnose: gefundene Quellen, letzter Poll, Bindung |

Schema und Beispielantworten stehen interaktiv unter
<http://127.0.0.1:8787/docs>.

## Oberfläche

Das Layout ist auf **1024 × 600** ausgelegt: Die Seite selbst scrollt nie, nur
einzelne Flächen im Inneren. Touch-Ziele sind mindestens 44 px groß, statt
nativer Dropdowns kommen segmentierte Schalter zum Einsatz, denn ein `<select>`
ist auf einem kapazitiven 7"-Panel kaum treffsicher bedienbar. Zustände
(*Reichlich* / *Wird knapp* / *Kritisch*) tragen immer Symbol **und** Text, nie
nur Farbe. Die Flächen sind aus Glas: Sie lassen den Hintergrund durchscheinen,
und der färbt sich nach dem laufenden Titel.

Drei Ansichten, umgeschaltet oben rechts:

- **Übersicht**, aufgeteilt in sechs Bereiche:
  - **Uhr und Wetter**: groß lesbar aus zwei Metern; das Wetter fehlt, solange
    der Dienst nicht erreichbar ist.
  - **PC**: drei Ringe für CPU, GPU und Arbeitsspeicher. Ab 90 % Last oder
    85 °C wird der Ring gelb. Ohne NVIDIA-Karte steht dort *keine NVIDIA-Karte*.
  - **Player**: Cover, Titel, Fortschritt und Steuerung (Zurück, Play/Pause,
    Weiter, Zufall). Spielt nichts, zeigt er den zuletzt gehörten Titel.
  - **Claude-Kacheln**: eine je Login, mit Tarif (*Pro*, *Max 5×*, *Max 20×*),
    Restkontingent je Fenster und Reset-Countdown.
  - **Akkus**: AirPods links, rechts und Case plus das iPhone, je als Ring.
    Ab 20 % wird der Ring rot, ein Blitz zeigt das Laden. Liegen die AirPods im
    geschlossenen Case, steht dort der letzte Stand. Owl liest dieselbe
    `config.json` wie das NEXRON-Akku-Widget; fehlen dort die Schlüssel, sagt
    die Karte, was einzutragen ist.
  - **Kopfzeile**: Anbieterstatus, Codex als kurzer Stand (*40 % · Stand vor
    3 Min.* oder *abgemeldet*). Fällt der Dienst aus, wird daraus ein roter
    Knopf für einen neuen Versuch.
- **Verbrauch**: Kennzahlen, Wochenraster und Token aus den JSONL-Logs,
  gruppiert nach Projekt, Modell oder Tag.
- **Einstellungen**: Anzeige (Nachtmodus, Wetter, Sprache, Fenstergröße,
  sichtbare Logins), Daten (Abholintervall), Dienst (gefundene Quellen, letzter
  Poll, Bindung).

**Die Hintergrundfarbe kommt aus dem Cover.** Das Frontend zeichnet das Cover
auf 32 × 32 Pixel, sortiert die Pixel nach Farbton und gewichtet kräftige,
helle Töne stärker. Die stärkste Farbe und eine zweite, deutlich andere, färben
die Lichtflecken hinter dem Glas. Spielt nichts oder ist der Dienst weg, wird
der Hintergrund gedimmt. Die Rechnung steht in
[`frontend/src/utils/coverAmbient.ts`](frontend/src/utils/coverAmbient.ts).

**Fenstergröße** setzt das Fenster der Desktop-Hülle auf 1024 × 640, 1280 × 800
oder 1600 × 1000. Im Browser ist die Stufe nur gespeichert, dort bestimmt der
Browser die Größe. Läuft das Fenster im Vollbild, führt eine Auswahl heraus; ein
Kiosk-Start im Vollbild bleibt davon unberührt.

![Verbrauchsansicht mit Kennzahlen, Wochenraster und Auswertung der JSONL-Logs](docs/screenshots/verbrauch.webp)

![Einstellungen mit vertikaler Bereichsleiste](docs/screenshots/einstellungen.webp)

Projektnamen werden über beide Quellen hinweg vereinheitlicht: Claude legt
Ordner mit slugifiziertem Pfad an (`c--me-dev-projects-nexron-tokenscope`),
Codex nennt das echte Arbeitsverzeichnis (`nexron-TokenScope`). Ohne
Normalisierung stünde dasselbe Projekt zweimal in der Auswertung. Modell-IDs
werden nur nach bekannten Mustern gekürzt (`claude-opus-4-5-20251101` →
*Opus 4.5*); was nicht passt, steht unverändert da.

In jeder Claude-Kachel läuft **Clawd** mit. Er zeigt den Zustand mit (Störung,
Drosselung, knappes Kontingent) und wird sonst nach Tageszeit gewichtet
gezogen. Die Clips liegen in
[`frontend/src/assets/animations/`](frontend/src/assets/animations/), die
Zuordnung samt Laufzeiten in
[`frontend/src/theme/mascot.ts`](frontend/src/theme/mascot.ts): **Tauschst du
eine Datei, passe die Laufzeit mit an.** Bei `prefers-reduced-motion` entfällt
der Begleiter ganz. Die Sprites stehen unter **AGPL-3.0**, nicht unter MIT,
siehe [Lizenz](#lizenz).

## Konfiguration

Alles über Umgebungsvariablen mit dem Präfix `NEXRON_TOKENSCOPE_` oder über
`backend/.env` (Vorlage: [`backend/.env.example`](backend/.env.example)).
**Keine Tokens eintragen** – die kommen bei jedem Poll aus den CLI-Dateien.

| Variable | Vorgabe | Zweck |
| --- | --- | --- |
| `NEXRON_TOKENSCOPE_HOST` / `NEXRON_TOKENSCOPE_PORT` | `127.0.0.1` / `8787` | Bindung. Alles außer Loopback macht die Tokens im Netz nutzbar. |
| `NEXRON_TOKENSCOPE_POLL_INTERVAL_SECONDS` | `60` | Abstand zwischen zwei Abfragen |
| `NEXRON_TOKENSCOPE_DEMO_MODE` | `0` | Simulierte Werte ohne Credentials |
| `NEXRON_TOKENSCOPE_MAX_BRIDGE_MINUTES` | `30` | wie frisch ein Codex-Log sein muss, um als aktueller statt letzter Stand zu gelten |
| `NEXRON_TOKENSCOPE_CLAUDE_CLI_REFRESH_COMMAND` | `["claude","doctor"]` | Kommando, das bei abgelaufenem Token die CLI anstößt. Leere Liste schaltet es ab. |
| `NEXRON_TOKENSCOPE_CODEX_CLI_REFRESH_COMMAND` | `[]` | dasselbe für Codex – bewusst leer, siehe unten |
| `NEXRON_TOKENSCOPE_CLI_REFRESH_MIN_INTERVAL_SECONDS` | `300` | Mindestabstand zwischen zwei Anstößen je Login |
| `NEXRON_TOKENSCOPE_CLAUDE_USAGE_URL` / `…_CODEX_USAGE_URL` | Anbieter-Routen | nachziehbar, wenn sich eine Route ändert |
| `NEXRON_TOKENSCOPE_CLAUDE_CONFIG_DIRS` | `[]` → `~/.claude` + jedes `~/.claude-*` mit Login | Claude-Konfigurationsordner (`CLAUDE_CONFIG_DIR`), je Account eine Kachel. Ordner mit derselben Account-ID werden zusammengefasst; der Ordnername ohne `.claude-` ist der Anzeigename. Neue Logins erscheinen nach einem Neustart des Backends. |
| `NEXRON_TOKENSCOPE_CODEX_AUTH_PATH` / `…_CODEX_SESSIONS_DIR` | `~/.codex/auth.json` / `~/.codex/sessions` | abweichender Ort von Anmeldedaten und Sitzungslogs |
| `NEXRON_TOKENSCOPE_CODEX_LOG_FALLBACK` | `1` | `rate_limits` aus den Rollout-Logs, wenn die API schweigt |
| `NEXRON_TOKENSCOPE_CODEX_CLI_FALLBACK` | `0` | zusätzlich `npx codex-check --json` versuchen |
| `NEXRON_TOKENSCOPE_CLAUDE_ENABLED` / `…_CODEX_ENABLED` | `1` | Anbieter serverseitig abschalten |
| `NEXRON_TOKENSCOPE_WEATHER_ENABLED` | `1` | Wetter neben der Uhr. `0` unterbindet auch die Ortung. |
| `NEXRON_TOKENSCOPE_BATTERIES_ENABLED` | `1` | Akku-Karte. `0` startet keinen Bluetooth-Scan. |
| `NEXRON_TOKENSCOPE_AIRPODS_CONFIG_PATH` | `%APPDATA%\com.nexron.batterywidget\config.json` | woher die AirPods-Schlüssel und die ausgeblendeten Geräte kommen |
| `NEXRON_TOKENSCOPE_WEATHER_LATITUDE` / `…_LONGITUDE` / `…_PLACE` | leer | fester Ort statt IP-Ortung |
| `NEXRON_TOKENSCOPE_WEATHER_TTL_SECONDS` | `900` | wie lange ein Wetterbericht gilt (mindestens 600) |

## Wenn etwas nicht geht

**Einstellungen → Dienst** zeigt, welche Quellen gefunden wurden, wann zuletzt
gepollt wurde und ob der Dienst wirklich nur auf Loopback hört. Dieselben
Angaben liefert `GET /api/health`.

| Symptom | Ursache | Abhilfe |
| --- | --- | --- |
| Beide Kacheln bleiben leer | Keine CLI angemeldet – es gibt nichts zu lesen | Claude Code bzw. Codex einmal starten und anmelden |
| *py … / npm … nicht gefunden* | Python oder Node fehlen im `PATH` | Python 3.10+ und Node.js 22+ installieren, Terminal neu öffnen |
| *Token wurde abgelehnt* (`unauthorized`) | Der Endpunkt lehnt den Token ab, und es gibt keine frischen lokalen Werte | CLI einmal starten; frische Codex-`rate_limits` aus einem aktiven Chat werden verwendet, alte Logdaten nicht |
| *Anbieter drosselt gerade* (`rate_limited`) | Zu viele Anfragen | Der Dienst pausiert automatisch; dauerhaft `…_POLL_INTERVAL_SECONDS` erhöhen |
| *Keine Anmeldedaten gefunden* (`auth_missing`) | Pfad weicht ab, oder die CLI schreibt die Datei gerade neu | Pfad über `NEXRON_TOKENSCOPE_*_PATH` setzen; bei Token-Refresh löst es sich beim nächsten Poll |
| *Token abgelaufen* (`auth_expired`) | Der Zugriffstoken ist abgelaufen – typisch nach dem Hochfahren, er gilt nur wenige Stunden | Der Dienst stößt die Claude-CLI selbst an und schreibt ins Log, ob es geholfen hat (`cli.refresh_recovered` / `cli.refresh_ineffective`). Steht dort dauerhaft `ineffective`, die CLI einmal von Hand starten und ein anderes Kommando setzen |
| *Format hat sich geändert* (`unexpected_shape`) | Der Endpunkt liefert neue Feldnamen | URL prüfen; die JSONL-Auswertung läuft davon unberührt weiter |
| *Kein Backend erreichbar* | Backend läuft nicht oder auf anderem Port | Backend starten; im Dev-Betrieb `VITE_BACKEND_URL` setzen |

## Dauerbetrieb

<details>
<summary>Desktop-Fenster auf einem eigenen Bildschirm (Windows)</summary>

```powershell
.\start.ps1 -Desktop -Monitor smallest
```

Unter [`desktop/`](desktop/) liegt eine schlanke
[Tauri](https://tauri.app)-Hülle. Sie rendert nichts eigenes: Sie startet bei
Bedarf das Backend und zeigt dessen Oberfläche im Vollbild. Läuft der Dienst
schon, hängt sie sich an ihn an.

Die Reihenfolge der Bildschirme legt Windows fest und ändert sich beim An- und
Abstecken – robuster als eine Nummer sind `smallest` / `largest` oder ein Stück
des Gerätenamens (`-Monitor DISPLAY4`). `.\start.ps1 -ListMonitors` zeigt alle.

Der erste Lauf baut die Hülle mit `cargo`; das dauert einige Minuten und
braucht [Rust](https://rustup.rs). <kbd>F11</kbd> schaltet den Vollbildmodus
um, <kbd>Esc</kbd> führt heraus, <kbd>Alt</kbd>+<kbd>F4</kbd> beendet.

Die gebaute `nexron-tokenscope-desktop.exe` lässt sich auch direkt verknüpfen
(Argumente `--monitor`, `--port`, `--windowed`, `--on-top`, `--root`,
`--no-backend`, `--list-monitors`; jeweils auch als
`NEXRON_TOKENSCOPE_DESKTOP_*`-Variable). Sie baut das Frontend nicht selbst –
nach Änderungen unter `frontend/src` einmal `npm run build` laufen lassen. Ihr
Startverlauf steht in
`%LOCALAPPDATA%\com.nexron.tokenscope\logs\desktop.log`.

</details>

<details>
<summary>Auf dem Pi, als systemd-Dienst</summary>

```bash
./start.sh --kiosk
```

```ini
[Unit]
Description=NEXRON-TokenScope (lokal)
After=network.target

[Service]
User=pi
WorkingDirectory=/home/pi/nexron-TokenScope
ExecStart=/home/pi/nexron-TokenScope/start.sh
Restart=on-failure

[Install]
WantedBy=default.target
```

Ablegen unter `~/.config/systemd/user/nexron-tokenscope.service`, dann
`systemctl --user enable --now nexron-tokenscope`.

</details>

## Sicherheit

> [!WARNING]
> Die gelesenen Tokens sind vollwertige Account-Credentials. Nichts davon
> gehört auf einen öffentlichen Server oder ins Repository.

- Der Dienst bindet standardmäßig auf `127.0.0.1`. Ein anderer Wert wird beim
  Start als Warnung geloggt und in den Einstellungen sichtbar gemacht.
- Tokens werden nie gespeichert, nie geloggt und nie an das Frontend gegeben.
  `Credential.__repr__` ist redigiert, Fehlermeldungen werden vor dem Loggen
  von Tokenmaterial befreit.
- `.env` ist gitignored.
- Das Frontend speichert ausschließlich Anzeigeoptionen unter
  `nexron-tokenscope:settings` im Local Storage.
- **Das Wetter ist die einzige Abfrage, die über die Anbieter hinausgeht.**
  Sie ortet über die öffentliche IP (`ipapi.co`) und holt die Werte von
  Open-Meteo – beides ohne Schlüssel, beides ohne Bezug zum Konto. Wer das
  nicht will, schaltet es in den Einstellungen ab oder setzt
  `NEXRON_TOKENSCOPE_WEATHER_ENABLED=false`; dann unterbleibt auch die Ortung.
  Ein fester Ort ohne jede Ortung geht über
  `…_WEATHER_LATITUDE` / `…_WEATHER_LONGITUDE` / `…_WEATHER_PLACE`.

## Struktur

```text
backend/app/
├── config.py           Einstellungen (NEXRON_TOKENSCOPE_*)
├── credentials.py      Token frisch einlesen, redigiert
├── normalize.py        toleranter Parser für unbekannte Feldnamen
├── poller.py           Poll-Schleife, Cache, Fehlerisolierung
├── system_stats.py     CPU-, GPU- und Speicherlast
├── media.py            Windows-Mediensteuerung (Spotify)
├── api.py · main.py    /api/* · App, Lifespan, statisches Frontend
├── providers/          base · claude_api · codex_api · demo
└── logs/               records · claude_jsonl · codex_jsonl · aggregate

frontend/src/
├── api/                Client + Typen des eigenen Backends
├── theme/              brands · models · mascot
├── composables/        useUsage · useMedia · useCoverAmbient · useSystemStats · …
├── utils/              coverAmbient · quota · systemGauges · mediaPosition (je mit Spec)
├── components/         AppHeader · ProviderCard · AmbientBackdrop · dashboard/ · …
├── views/              Dashboard · Logs · Settings
└── assets/             main.css · logos/ · animations/

docs/brand/             Banner-Generator, banner.json, glyph.svg
desktop/scripts/        make-icons.mjs: App-Icons aus der Eule
```

## Einschränkung

Beide Usage-Endpunkte sind undokumentiert und können sich jederzeit ändern.
Der Parser ist darauf ausgelegt: Er sucht Prozent- und Reset-Felder unter
mehreren gängigen Namen, akzeptiert ISO-Zeitstempel wie Unix-Sekunden und
meldet `unexpected_shape` statt zu raten. Die JSONL-Auswertung bleibt davon
unberührt – sie liest nur Dateien.

Die Codex-Route ist die unsicherste Annahme im Projekt: Ein abgelaufener Token
und eine falsche Route antworten beide mit `401`, das lässt sich von außen
nicht unterscheiden. Solange das offen ist, trägt die Kachel den Wert aus den
Rollout-Logs und weist ihn als solchen aus.

## Lizenz

Der Code steht unter MIT – siehe [LICENSE](LICENSE).

**Nicht der Ordner `frontend/src/assets/animations/`.** Die Clawd- und
Cloudling-Sprites stammen aus
[clawd-on-desk](https://github.com/rullerzhou-afk/clawd-on-desk) und stehen
unter AGPL-3.0. Wer dieses Projekt samt Sprites weitergibt oder über ein Netz
zugänglich macht, müsste das Ganze unter AGPL-3.0 stellen. Solange es auf dem
eigenen Panel im eigenen Netz läuft, ist das folgenlos; vor einer
Veröffentlichung wären die Möglichkeiten: Sprites herausnehmen, ersetzen, oder
das Projekt auf AGPL-3.0 umstellen.

<br>

<div align="center"><sub>Owl is a NEXRON Studios tool. Banner from <code>docs/brand/banner.json</code>; colours from the tokens in <code>frontend/src/assets/main.css</code>.</sub></div>

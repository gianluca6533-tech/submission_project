# Weather, Environment, and Performance in International Football

Dieses Repository enthaelt die Abgabeversion eines Big-Data-Projekts zu
Wetter, Umweltbedingungen und Leistungsmustern im internationalen
Maennerfussball. Die Analyse ist in nummerierten Jupyter-Notebooks
dokumentiert. Wiederverwendbare Hilfsfunktionen liegen in
`src/weather_football_environment`, damit die Notebooks lesbar bleiben.

## Docker-Start

Voraussetzung: Docker und Docker Compose.

```bash
docker compose build
docker compose up jupyter
```

Jupyter Lab laeuft danach standardmaessig unter <http://localhost:8888>. Die lokale Docker-Umgebung startet ohne Token und bindet den Port nur an `127.0.0.1`, damit Browser-Cookies und alte JupyterLab-Workspaces keine `403 Forbidden`-Fehler ausloesen. Fuer einen anderen Port kann `JUPYTER_PORT` gesetzt werden; fuer eine token-geschuetzte lokale Instanz kann `JUPYTER_TOKEN` gesetzt werden.

## Datenverzeichnisse

Die Compose-Umgebung mountet das Projekt nach `/workspace` und `./data` nach `/workspace/data`.

- Rohdaten: `data/raw`
- Transformierte Daten: `data/processed`
- Notebooks: `notebooks`
- Wiederverwendbarer Python-Code: `src/weather_football_environment`

## Environment-Variablen ohne Secrets

Diese Variablen duerfen lokal oder in einer `.env` gesetzt werden. Echte Cluster-Zugangsdaten, Gruppennummern, Tokens und Passwoerter werden nicht im Repository abgelegt.

- `PROJECT_DATA_DIR=/workspace/data`
- `PROJECT_RAW_DATA_DIR=/workspace/data/raw`
- `PROJECT_PROCESSED_DATA_DIR=/workspace/data/processed`
- `SPARK_MASTER_URL=local[*]`
- `KAFKA_BOOTSTRAP_SERVERS=localhost:9092`
- `JUPYTERHUB_URL=`
- `JUPYTER_PORT=8888`
- `JUPYTER_TOKEN=`

## Notebooks

Die Notebooks dokumentieren die Arbeitsschritte einzeln. Fuer einen frischen
Projektlauf ist diese Reihenfolge gedacht:

1. `notebooks/001_environment_smoke.ipynb`
2. `notebooks/002_raw_csv_source_inspection.ipynb`
3. `notebooks/003_team_match_core_rules.ipynb`
4. `notebooks/004_valid_match_audit.ipynb`
5. `notebooks/005_team_match_builder.ipynb`
6. `notebooks/006_open_meteo_environmental_conditions.ipynb`
7. `notebooks/007_weather_group_threshold_review.ipynb`
8. `notebooks/008_world_football_elo_enrichment.ipynb`
9. `notebooks/009_first_weather_performance_analysis.ipynb`
10. `notebooks/010_detail_match_metrics_coverage_review.ipynb`
11. `notebooks/011_replay_case_match_selection.ipynb`
12. `notebooks/012_historical_match_replay_minute_builder.ipynb`
13. `notebooks/013_kafka_spark_historical_match_replay.ipynb`
14. `notebooks/014_final_documentation_data_flow_and_presentation_outputs.ipynb`

Zusaetzlich enthaelt `notebooks/beispiel_wetter_fussball_analyse.ipynb` eine
kompakte Beispielanalyse fuer die Praesentation der wichtigsten Ergebnisse.

Die Rohdaten werden bei Bedarf durch die Notebooks nach `data/raw/` geladen.
Dieser Ordner ist nicht Teil des Git-Repositories. Erzeugte Zwischenergebnisse
werden nach `data/processed/` geschrieben und ebenfalls nicht versioniert.

## Public-GitHub-Hygiene

Vor einem Commit fuer GitHub sollten Notebook-Ausgaben entfernt werden:

```bash
jupyter nbconvert --ClearOutputPreprocessor.enabled=True --inplace notebooks/*.ipynb
```

Die Repository-Regeln ignorieren Rohdaten, verarbeitete Daten, lokale `.env`-
Dateien, Notebook-Checkpoints, Python-Caches und Logs. Dadurch bleiben
`data/raw/*`, `data/processed/*` und lokale Secrets ausserhalb des public
Repositories; nur die `.gitkeep`-Platzhalter halten die Ordnerstruktur sichtbar.

Notebook 006 nutzt standardmaessig die echte Open-Meteo-API fuer ein
deterministisches Sample von 1000 echten Matches
(`WEATHER_RUN_MODE=sample`, `WEATHER_SAMPLE_MATCH_COUNT=1000`). Der
vollstaendige Team-Match-Datensatz wird nur bewusst mit `WEATHER_RUN_MODE=full`
angereichert. Da die Match-CSV keine Kickoff-Zeiten enthaelt, ist die breite
Analyse als Match-Day Weather Context definiert: Hitze wird ueber die
Tages-Maximumtemperatur und die maximale gefuehlte Temperatur beschrieben,
Regen ueber die Niederschlagssumme des Match-Tages. Wetter-Lookups werden pro
Match-Datum als Open-Meteo
Multi-Coordinate-Batches geladen und vorsichtig parallel ausgefuehrt
(`OPEN_METEO_MAX_WORKERS=2`), damit Netzwerk-Wartezeit nicht jeden Lookup
blockiert, ohne die API mit zu vielen gleichzeitigen Requests zu belasten.
Wetterdaten werden vor dem API-Aufruf in einem `weather_lookup_plan.csv` auf
eindeutige Kombinationen aus Stadt, Land und Datum reduziert; zwei
Team-Match-Perspektiven desselben Spiels loesen also keinen zweiten
Wetter-Lookup aus. Der Plan markiert Match-Tage als `cached`, `cached_failed`,
`missing_geocode` oder `pending`, damit grosse Laeufe kontrolliert fortgesetzt
werden koennen. Geocoding- und cachebare Wetter-Lookups werden im Cache-Ordner
gespeichert, damit bereits bearbeitete Match-Tage nicht erneut abgefragt werden.
Transiente API-Fehler wie Timeouts werden nicht als endgueltige
Geocoding-Ergebnisse gecacht, sodass ein spaeterer Lauf sie erneut versuchen
kann. Fuer einen netzwerkfreien Smoke-Test kann stattdessen
`USE_EXAMPLE_OPEN_METEO=1` gesetzt werden. Echte API-Laeufe und Beispiel-Laeufe
verwenden getrennte Cache-Ordner, damit Demo-Koordinaten nicht mit echten
Open-Meteo-Daten vermischt werden.

## Weather-Condition-Schwellenwerte

Die wiederverwendbare Environmental-Conditions-Logik nutzt diese transparenten
Schwellenwerte als nicht-exklusive Flags. Ein Match kann also gleichzeitig als
Hot und Humid zaehlen:

- Hot: Tages-Maximumtemperatur ab 32 C oder maximale gefuehlte Temperatur ab
  35 C
- Very hot: Tages-Maximumtemperatur ab 38 C oder maximale gefuehlte Temperatur
  ab 40 C, nur als
  Supporting Context und nicht als eigene Hauptbedingung
- Rainy: Niederschlagssumme ab 1.0 mm, damit Spurenmessungen nicht als Rainy
  Match zaehlen
- Humid: relative Luftfeuchtigkeit ab 85 Prozent
- Mild: kein Hot-, Rainy- oder Humid-Flag aktiv
- Missing weather: Wetterdaten fehlen oder ein Lookup ist fehlgeschlagen; diese
  Zeilen werden nicht als Mild Match interpretiert
- High Altitude: Hoehe ab 2000 m, separat als Altitude Context

Notebook 007 prueft die realen Team-Match-Zaehlungen je Bedingung und markiert
kleine Stichproben, damit Wetterbedingungen mit schwacher Datenbasis nicht
ueberinterpretiert werden.

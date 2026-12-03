# Spotify Playlist ETL and Analytics Prototype

A course project exploring how nested playlist JSON can be shaped into Parquet, transformed with dbt and DuckDB, and browsed in Streamlit.

## Recruiter overview

### The challenge
Playlist exports are nested JSON documents. Questions about tracks, artists, and playlists need consistent analytical tables before they can be answered and visualized.

### My contribution
I explored the playlist schema, implemented a first JSON-to-Parquet conversion script, modeled staging/intermediate/mart datasets with dbt, and built a Streamlit interface for exploring available marts.

### Skills
Python · JSON and Parquet · data modeling · dbt · DuckDB · SQL · Streamlit

### What the prototype demonstrates
- A medallion-style flow from source JSON to analytical tables.
- Models for playlist and track staging, playlists containing “love,” top tracks, and artist-focused marts.
- Interactive filters and charts when compatible DuckDB marts are present.

No end-to-end performance benchmark or stable row-count result is claimed. The converter handles the first JSON file only, and the conversion output paths still need to be aligned with the dbt inputs.

### Dashboard preview
No authentic screenshot asset was found in the repository or inspected project folders. No mock-up is presented as a dashboard result.

## Technical overview

### Architecture
```mermaid
flowchart LR
  A[Authorized playlist JSON] --> B[Python schema exploration]
  B --> C[Parquet conversion prototype]
  C --> D[dbt staging models]
  D --> E[dbt intermediate model]
  E --> F[DuckDB marts]
  F --> G[Streamlit filters and charts]
```

### Technologies and structure
- Python, pandas, and PyArrow for JSON inspection and Parquet creation.
- dbt-duckdb for SQL transformations and model organization.
- DuckDB as the local analytics store.
- Streamlit for filters, charts, and tables.
- `src/json_vers_parquet.py`: current single-file conversion prototype.
- `src/models/`: sources, staging, intermediate, and mart SQL.
- `streamlit_app.py`: local dashboard.
- `dbt_project.yml` and `profiles.yml`: dbt and DuckDB configuration.

### Setup and run
Use Python 3.11 or newer:
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install pandas pyarrow duckdb dbt-duckdb streamlit
```
Place only data you are authorized to use in local input directories. Convert and validate Parquet, then place tables where dbt expects them: `silver/*_playlists.parquet` and `silver/*_tracks.parquet`.
```bash
dbt build --project-dir . --profiles-dir .
streamlit run streamlit_app.py
```
There is no automated test suite in the current repository. The converter rereads its Parquet outputs and prints row counts/types; this is not end-to-end validation of every dbt model.

### Data access and limitations
No playlist JSON, Parquet, DuckDB database, or generated output is included; several gigabytes of local data were excluded. The Million Playlist Dataset was made available through the official RecSys Challenge/AICrowd route for non-commercial open research. Check the [Spotify Research announcement](https://research.atspotify.com/2020/9/the-million-playlist-dataset-remastered), current challenge terms, and [Spotify Developer Terms](https://developer.spotify.com/terms) before obtaining or using Spotify data. Do not redistribute Spotify content through this code repository.

The converter processes only the first JSON file and writes to `parquet/`, while dbt expects specific files under `silver/`; path/schema alignment is manual. A verified fresh-data end-to-end command is not yet available. No benchmark result or project-code license is claimed.

# Spotify Playlist ETL and Analytics Prototype

A course project exploring a medallion-style workflow for playlist data: JSON inputs, Parquet transformations, dbt models, DuckDB, and a Streamlit dashboard.

## Problem and goals

The project explores how to flatten nested playlist records into analytics-ready tables and answer questions such as which tracks occur most often in playlists whose names contain “love.” It also includes artist-focused marts and basic dashboard exploration.

## Architecture and technologies

```text
Authorized playlist JSON → Bronze input → Parquet tables → dbt models → DuckDB → Streamlit
```

- Python, pandas, PyArrow
- Parquet with Zstandard compression
- DuckDB and dbt-duckdb
- Streamlit for interactive filtering and charts

The dbt project defines playlist and track staging models, an intermediate love-playlist selection, and marts for top tracks and artist selections. The dashboard reads those marts from a local DuckDB database.

## Repository layout

- `src/json_vers_parquet.py` — schema inspection and a first-file JSON-to-Parquet prototype.
- `src/models/` — dbt sources and staging, intermediate, and mart SQL.
- `streamlit_app.py` — local Streamlit dashboard.
- `dbt_project.yml`, `profiles.yml` — dbt and DuckDB configuration.

## Data access and legal use

No playlist JSON, Parquet, DuckDB database, or generated output is included. The local source tree contained several gigabytes of derived data; those files are intentionally excluded.

The Million Playlist Dataset was made available through the official RecSys Challenge/AICrowd route for non-commercial open research. Obtain it from the official challenge page, review and accept its current access terms, and keep it local. Do not copy data into this repository or redistribute Spotify content. See [Spotify Research’s dataset announcement](https://research.atspotify.com/2020/9/the-million-playlist-dataset-remastered) and the [Spotify Developer Terms](https://developer.spotify.com/terms) before using any Spotify platform data. Access and terms may change.

## Setup

Use Python 3.11 or newer. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install pandas pyarrow duckdb dbt-duckdb streamlit
```

Place only data you are authorized to use in local, ignored input/output directories. The current dbt source expects Parquet files under `silver/` named with `_playlists.parquet` and `_tracks.parquet` suffixes. The shipped prototype does not yet provide a single, verified end-to-end command to produce every expected table from a fresh dataset.

Once compatible Parquet files are available:

```bash
dbt build --project-dir . --profiles-dir .
streamlit run streamlit_app.py
```

## Results and limitations

No performance score is claimed because this project is a data-transformation and exploration prototype, not a model benchmark. The local source tree had populated outputs, but they are not redistributed here.

`src/json_vers_parquet.py` currently inspects/converts the first JSON file only. The older `conversion_complete.py` fails Python syntax parsing in the local source snapshot and is therefore not included in this release preparation. The conversion steps and dbt input paths still need to be consolidated and validated on a clean environment. `requirements.txt` from the source did not include all packages required by the code, so the setup command lists those dependencies explicitly.

## License

No license is declared for the project code. Dataset access and use remain governed by their original terms; this repository does not grant rights to playlist data or Spotify content.

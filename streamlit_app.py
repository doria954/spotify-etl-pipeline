"""Dashboard Streamlit des marts Spotify construits avec dbt."""

from pathlib import Path
import os

import duckdb
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
MARTS = {
    "top_20_love_tracks": "Top 20 des playlists Love",
    "beyonce_tracks": "Morceaux de Beyoncé",
    "drake_tracks": "Morceaux de Drake",
}


def database_candidates() -> list[Path]:
    configured = os.getenv("SPOTIFY_DUCKDB_PATH", "silver/spotify.duckdb")
    paths = [Path(configured)]
    if not paths[0].is_absolute():
        paths[0] = ROOT / paths[0]
    # Ce dépôt contient parfois un ancien warehouse Gold déjà matérialisé.
    fallback = ROOT / "gold/warehouse.duckdb"
    if fallback not in paths:
        paths.append(fallback)
    return paths


@st.cache_data(ttl=60, show_spinner=False)
def load_marts(database_path: str) -> dict[str, pd.DataFrame]:
    conn = duckdb.connect(database_path, read_only=True)
    try:
        existing = {
            row[0]
            for row in conn.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'main'"
            ).fetchall()
        }
        return {
            name: conn.execute(f'SELECT * FROM "{name}"').fetchdf()
            for name in MARTS
            if name in existing
        }
    finally:
        conn.close()


def pick_database() -> tuple[Path | None, dict[str, pd.DataFrame]]:
    for path in database_candidates():
        if path.is_file():
            data = load_marts(str(path))
            if data:
                return path, data
    return None, {}


def filtered_tracks(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    text_columns = [c for c in ("track_name", "artist_name", "album_name") if c in result]
    if text_columns:
        query = st.text_input("Rechercher un titre, un artiste ou un album")
        if query:
            mask = pd.Series(False, index=result.index)
            for column in text_columns:
                mask |= result[column].fillna("").astype(str).str.contains(
                    query, case=False, regex=False
                )
            result = result[mask]
    if "duration_min" in result and not result.empty:
        upper = max(1.0, float(result["duration_min"].max()))
        lower, maximum = st.slider(
            "Durée (minutes)", 0.0, upper, (0.0, upper), step=0.1
        )
        result = result[result["duration_min"].between(lower, maximum)]
    return result


st.set_page_config(page_title="Spotify · Dashboard", page_icon="🎧", layout="wide")
st.title("🎧 Dashboard Spotify")
st.caption("Explore les marts dbt construits à partir du Spotify Million Playlist Dataset.")

database, marts = pick_database()
if database is None:
    expected = database_candidates()[0]
    st.warning("Aucun mart dbt n’a été trouvé dans les bases disponibles.")
    st.markdown(
        f"Construis les modèles depuis la racine du projet avec `./.venv/bin/dbt build "
        f"--project-dir . --profiles-dir .`, puis relance le dashboard. "
        f"Base configurée : `{expected}`."
    )
    st.stop()

st.caption(f"Base utilisée : `{database.relative_to(ROOT) if database.is_relative_to(ROOT) else database}`")
missing = [name for name in MARTS if name not in marts]
if missing:
    labels = ", ".join(MARTS[name] for name in missing)
    st.info(f"Marts absents de cette base : {labels}. Ils apparaîtront après leur construction avec dbt.")
available_names = list(marts)
selected = st.sidebar.selectbox(
    "Mart à explorer", available_names, format_func=lambda name: MARTS[name]
)
data = marts[selected]
view = filtered_tracks(data)

if view.empty:
    st.info("Aucun morceau ne correspond aux filtres.")
    st.stop()

is_love = selected == "top_20_love_tracks"
occurrence_label = "Apparitions dans les playlists" if is_love else "Lignes / apparitions"
track_count = view["track_uri"].nunique() if "track_uri" in view else len(view)
metric_cols = st.columns(4)
metric_cols[0].metric("Morceaux distincts", f"{track_count:,}".replace(",", " "))
metric_cols[1].metric(occurrence_label, f"{len(view):,}".replace(",", " "))
if "artist_name" in view:
    metric_cols[2].metric("Artistes", f"{view['artist_name'].nunique():,}".replace(",", " "))
if "album_name" in view:
    metric_cols[3].metric("Albums", f"{view['album_name'].nunique():,}".replace(",", " "))
elif "nombre_apparitions" in view:
    metric_cols[2].metric("Apparitions cumulées", f"{view['nombre_apparitions'].sum():,}".replace(",", " "))

left, right = st.columns(2)
if "track_name" in view:
    if "nombre_apparitions" in view:
        ranking = view.nlargest(10, "nombre_apparitions")
        chart_values = ranking.set_index("track_name")["nombre_apparitions"]
        chart_title = "Morceaux les plus présents dans les playlists Love"
    elif "playlist_id" in view:
        ranking = (
            view.groupby("track_name", dropna=False)
            .size()
            .sort_values(ascending=False)
            .head(10)
        )
        chart_values = ranking
        chart_title = "Morceaux les plus fréquents dans le mart"
    else:
        ranking = view["track_name"].value_counts().head(10)
        chart_values = ranking
        chart_title = "Morceaux les plus fréquents"
    with left:
        st.subheader(chart_title)
        st.bar_chart(chart_values)

if "album_name" in view:
    album_counts = view["album_name"].fillna("Album inconnu").value_counts().head(10)
    with right:
        st.subheader("Albums les plus représentés")
        st.bar_chart(album_counts)

st.subheader("Détail des morceaux")
preferred = [
    "track_name", "artist_name", "album_name", "nombre_apparitions",
    "duration_repr", "playlist_id", "position", "track_uri",
]
columns = [column for column in preferred if column in view]
st.dataframe(view[columns] if columns else view, use_container_width=True, hide_index=True)

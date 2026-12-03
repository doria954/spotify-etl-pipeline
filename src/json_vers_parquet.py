
import json
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


# Dossier principal du projet
DOSSIER_PROJET = Path(__file__).resolve().parent

# Dossier contenant les 1 000 fichiers JSON Spotify
DOSSIER_JSON = DOSSIER_PROJET / "data"

# Dossier où seront enregistrés les fichiers Parquet
DOSSIER_PARQUET = DOSSIER_PROJET / "parquet"


# Créer le dossier parquet s'il n'existe pas
DOSSIER_PARQUET.mkdir(parents=True, exist_ok=True)

print("Dossier Parquet prêt :", DOSSIER_PARQUET)


# Rechercher tous les fichiers JSON du dossier data
fichiers_json = sorted(DOSSIER_JSON.glob("*.json"))

# Afficher le nombre de fichiers trouvés
print("Nombre de fichiers JSON trouvés :", len(fichiers_json))

# Afficher le nom du premier fichier
if fichiers_json:
    print("Premier fichier :", fichiers_json[0].name)


# Ouvrir le premier fichier JSON
with open(fichiers_json[0], "r", encoding="utf-8") as fichier:
    donnees = json.load(fichier)

# Afficher les éléments principaux du fichier
print("Clés principales :", list(donnees.keys()))

# Afficher le nombre de playlists
print("Nombre de playlists :", len(donnees["playlists"]))

# Afficher les champs de la première playlist
premiere_playlist = donnees["playlists"][0]
print("Champs d'une playlist :", list(premiere_playlist.keys()))

# Afficher les champs du premier morceau
premier_morceau = premiere_playlist["tracks"][0]
print("Champs d'un morceau :", list(premier_morceau.keys()))


# Extraire les informations de la première playlist
playlist = {
    "playlist_id": premiere_playlist["pid"],
    "playlist_name": premiere_playlist["name"],
    "num_tracks": premiere_playlist["num_tracks"],
    "num_albums": premiere_playlist["num_albums"],
    "num_followers": premiere_playlist["num_followers"],
    "modified_at": premiere_playlist["modified_at"]
}

# Afficher les informations extraites
print("Informations de la playlist :")
print(playlist)


# Extraire les informations du premier morceau
morceau = {
    "playlist_id": premiere_playlist["pid"],
    "track_uri": premier_morceau["track_uri"],
    "track_name": premier_morceau["track_name"],
    "artist_name": premier_morceau["artist_name"],
    "artist_uri": premier_morceau["artist_uri"],
    "album_name": premier_morceau["album_name"],
    "album_uri": premier_morceau["album_uri"],
    "duration_ms": premier_morceau["duration_ms"],
    "position": premier_morceau["pos"]
}

print("Informations du morceau :")
print(morceau)


# Créer une liste pour stocker les morceaux
liste_morceaux = []

# Parcourir tous les morceaux de la première playlist
for track in premiere_playlist["tracks"]:
    morceau = {
        "playlist_id": premiere_playlist["pid"],
        "track_uri": track["track_uri"],
        "track_name": track["track_name"],
        "artist_name": track["artist_name"],
        "artist_uri": track["artist_uri"],
        "album_name": track["album_name"],
        "album_uri": track["album_uri"],
        "duration_ms": track["duration_ms"],
        "position": track["pos"]
    }

    liste_morceaux.append(morceau)

# Vérifier le nombre de morceaux extraits
print("Nombre de morceaux extraits :", len(liste_morceaux))


# Transformer la liste des morceaux en tableau pandas
df_tracks = pd.DataFrame(liste_morceaux)


# Respecter le type INTEGER demandé pour position
df_tracks["position"] = df_tracks["position"].astype("int32")

# Respecter le type INTEGER demandé pour playlist_id
df_tracks["playlist_id"] = df_tracks["playlist_id"].astype("int32")

# Afficher les 5 premières lignes du tableau
print("\nAperçu de la table v_tracks :")
print(df_tracks.head())

# Afficher les dimensions du tableau
print("\nDimensions du tableau :", df_tracks.shape)


# Définir le chemin du fichier Parquet
chemin_tracks = DOSSIER_PARQUET / "v_tracks_test.parquet"

# Convertir le tableau pandas en fichier Parquet
df_tracks.to_parquet(
    chemin_tracks,
    engine="pyarrow",
    index=False
)

# Confirmer la création du fichier
print("Fichier Parquet créé :", chemin_tracks)


# Relire le fichier Parquet créé
df_verification = pd.read_parquet(chemin_tracks)

# Vérifier ses dimensions
print("\nVérification du fichier Parquet :")
print("Nombre de lignes :", len(df_verification))
print("Nombre de colonnes :", len(df_verification.columns))

# Vérifier les types des colonnes
print("\nTypes des colonnes :")
print(df_verification.dtypes)


# Créer le tableau des playlists
df_playlists = pd.DataFrame([playlist])

# Définir les types des colonnes
df_playlists["playlist_id"] = df_playlists["playlist_id"].astype("int32")
df_playlists["num_tracks"] = df_playlists["num_tracks"].astype("int32")
df_playlists["num_albums"] = df_playlists["num_albums"].astype("int32")
df_playlists["num_followers"] = df_playlists["num_followers"].astype("int32")
df_playlists["modified_at"] = df_playlists["modified_at"].astype("int64")

# Afficher le résultat
print("\nAperçu de la table v_playlists :")
print(df_playlists)

print("\nTypes des colonnes :")
print(df_playlists.dtypes)


# Définir le chemin du fichier Parquet
chemin_playlists = DOSSIER_PARQUET / "v_playlists_test.parquet"

# Enregistrer le tableau au format Parquet
df_playlists.to_parquet(
    chemin_playlists,
    engine="pyarrow",
    index=False
)

# Vérifier la création du fichier
print("Fichier Parquet créé :", chemin_playlists)


# Vérifier les deux fichiers Parquet
for nom in ["v_tracks_test.parquet", "v_playlists_test.parquet"]:
    chemin = DOSSIER_PARQUET / nom

    fichier_parquet = pq.ParquetFile(chemin)

    print("\nFichier :", nom)
    print("Nombre de lignes :", fichier_parquet.metadata.num_rows)
    print("Nombre de colonnes :", fichier_parquet.metadata.num_columns)

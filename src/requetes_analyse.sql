-- Requêtes sur les vues v_tracks et v_playlists.
-- Avec DuckDB, exécuter depuis la racine du projet ces deux instructions
-- pour lire directement les fichiers Silver :
-- CREATE OR REPLACE VIEW v_tracks AS
-- SELECT * FROM read_parquet('silver/*_tracks.parquet');
-- CREATE OR REPLACE VIEW v_playlists AS
-- SELECT * FROM read_parquet('silver/*_playlists.parquet');

-- 1. Top 20 des artistes par nombre d'apparitions de leurs morceaux.
-- Un même morceau présent dans plusieurs playlists compte plusieurs fois.
-- L'URI distingue les artistes qui portent le même nom.
SELECT
    artist_uri,
    MIN(artist_name) AS artist_name,
    COUNT(*) AS nombre_apparitions
FROM v_tracks
GROUP BY artist_uri
ORDER BY nombre_apparitions DESC, artist_uri ASC
LIMIT 20;

-- 2. Les 20 playlists les plus populaires, selon le nombre d'abonnés.
-- L'identifiant départage les playlists ayant autant d'abonnés.
SELECT
    playlist_id,
    playlist_name,
    num_followers,
    num_tracks
FROM v_playlists
ORDER BY num_followers DESC, playlist_id ASC
LIMIT 20;

-- 3. Top 20 des artistes au sein des 20 playlists les plus populaires.
-- Modifier le LIMIT du CTE pour changer le nombre de playlists retenues.
WITH playlists_populaires AS (
    SELECT playlist_id
    FROM v_playlists
    ORDER BY num_followers DESC, playlist_id ASC
    LIMIT 20
)
SELECT
    t.artist_uri,
    MIN(t.artist_name) AS artist_name,
    COUNT(*) AS nombre_apparitions,
    COUNT(DISTINCT t.playlist_id) AS nombre_playlists
FROM v_tracks AS t
INNER JOIN playlists_populaires AS p
    ON t.playlist_id = p.playlist_id
GROUP BY t.artist_uri
ORDER BY nombre_apparitions DESC, t.artist_uri ASC
LIMIT 20;

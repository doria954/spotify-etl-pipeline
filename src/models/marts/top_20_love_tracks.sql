{{ config(materialized='table') }}

SELECT
    t.track_uri,
    MIN(t.track_name) AS track_name,
    MIN(t.artist_name) AS artist_name,
    COUNT(*) AS nombre_apparitions
FROM {{ ref('stg_tracks') }} AS t
INNER JOIN {{ ref('int_love_playlists') }} AS p
    ON t.playlist_id = p.playlist_id
GROUP BY t.track_uri
ORDER BY nombre_apparitions DESC, t.track_uri ASC
LIMIT 20

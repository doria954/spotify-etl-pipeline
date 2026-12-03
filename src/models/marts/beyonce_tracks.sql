SELECT
    track_uri,
    track_name,
    artist_name,
    artist_uri,
    album_name,
    album_uri,
    duration_ms,
    duration_s,
    duration_min,
    duration_repr,
    playlist_id,
    position
FROM {{ ref('stg_tracks') }}
WHERE artist_name ILIKE '%Beyoncé%'

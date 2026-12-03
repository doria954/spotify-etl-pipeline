SELECT
    tracks.*,
    duration_ms / 1000.0 AS duration_s,
    duration_ms / 60000.0 AS duration_min,
    printf(
        '%d:%02d:%02d',
        duration_ms // 3600000,
        (duration_ms // 60000) % 60,
        (duration_ms // 1000) % 60
    ) AS duration_repr
FROM {{ source('silver', 'tracks') }} AS tracks

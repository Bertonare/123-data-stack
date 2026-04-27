SELECT
    user_id,
    first_name,
    last_name,
    email,
    country,
    CAST(created_at AS TIMESTAMP) AS user_created_at
FROM users

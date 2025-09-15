WITH raw_user as (
    SELECT * from {{source('raw','users')}}
)
SELECT
cast(product_id as INTEGER),
product_title,
product_price,
category_id from raw_user
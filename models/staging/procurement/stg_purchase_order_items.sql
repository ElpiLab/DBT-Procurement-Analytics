with source as (
    select * from {{ source('procurement_raw', 'purchase_order_items') }}
),

renamed as (
    select
        po_item_id,
        po_id,
        trim(product_name)                as product_name,
        trim(category)                    as category,
        cast(quantity as int)             as quantity,
        cast(unit_price as decimal(18,2)) as unit_price,
        upper(trim(currency))             as currency
    from source
)

select * from renamed
with source as (
    select * from {{ source('procurement_raw', 'purchase_orders') }}
),

renamed as (
    select
        po_id,
        supplier_id,
        cost_center_id,
        cast(order_date as date)    as order_date,
        cast(delivery_date as date) as delivery_date,
        lower(trim(status))         as status
    from source
)

select * from renamed
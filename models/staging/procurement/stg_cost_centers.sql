with source as (
    select * from {{ source('procurement_raw', 'cost_centers') }}
),

renamed as (
    select
        cost_center_id,
        trim(cost_center_name) as cost_center_name,
        trim(department)       as department
    from source
)

select * from renamed
with source as (
    select * from {{ source('procurement_raw', 'suppliers') }}
),

renamed as (
    select
        supplier_id,
        trim(supplier_name)            as supplier_name,
        upper(trim(country))           as country_code,
        lower(trim(compliance_status)) as compliance_status,
        cast(onboarding_date as date)  as onboarding_date
    from source
)

select * from renamed
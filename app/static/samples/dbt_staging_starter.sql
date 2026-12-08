-- Cast roll_id / customer_id strictly as VARCHAR so leading zeros ('00104') are preserved!
WITH raw_customers AS (
    SELECT
        CAST(customer_id AS VARCHAR) AS customer_id,
        TRIM(student_name) AS student_name,
        UPPER(TRIM(department)) AS department,
        signup_month,
        tier
    FROM read_csv_auto('campusmart_customers.csv', all_varchar=TRUE)
)
SELECT * FROM raw_customers WHERE customer_id IS NOT NULL;

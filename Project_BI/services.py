from django.db import connection
#DASHBOARD APIs

#Monthly Growth
def get_monthly_revenue_growth():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dd.year,
                dd.month,
                SUM(fs.total_revenue) AS revenue,
                SUM(fs.total_revenue) -
                LAG(SUM(fs.total_revenue)) OVER (ORDER BY dd.year, dd.month)
                AS growth
            FROM fact_sales fs
            JOIN dim_date dd ON fs.date_id = dd.date_id
            GROUP BY dd.year, dd.month
            ORDER BY dd.year, dd.month;
        """)
        rows = cursor.fetchall()

    return [
        {
            "year": row[0],
            "month": row[1],
            "revenue": float(row[2]),
            "growth": float(row[3]) if row[3] else 0
        }
        for row in rows
    ]

#KPIs
def get_dashboard_kpis():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                SUM(total_revenue) AS total_revenue,
                COUNT(DISTINCT order_id) AS total_orders,
                SUM(quantity_sold) AS total_quantity,
                AVG(discount_percent) AS avg_discount,
                AVG(rating) AS avg_rating
            FROM fact_sales;
        """)
        row = cursor.fetchone()

    return {
        "total_revenue": float(row[0] or 0),
        "total_orders": row[1] or 0,
        "total_quantity": row[2] or 0,
        "avg_discount": float(row[3] or 0),
        "avg_rating": float(row[4] or 0),
    }

#Revenue Over Time
def get_revenue_over_time():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dd.year,
                dd.month,
                SUM(fs.total_revenue) AS revenue
            FROM fact_sales fs
            JOIN dim_date dd ON fs.date_id = dd.date_id
            GROUP BY dd.year, dd.month
            ORDER BY dd.year, dd.month;
        """)
        rows = cursor.fetchall()

    return [
        {"year": r[0], "month": r[1], "revenue": float(r[2])}
        for r in rows
    ]

#Sales by Category
def get_sales_by_category():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dp.product_category,
                SUM(fs.total_revenue)
            FROM fact_sales fs
            JOIN dim_product dp ON fs.product_key = dp.product_key
            GROUP BY dp.product_category;
        """)
        rows = cursor.fetchall()

    return [
        {"category": r[0], "revenue": float(r[1])}
        for r in rows
    ]

#Revenue by Region
def get_revenue_by_region():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dr.customer_region,
                SUM(fs.total_revenue)
            FROM fact_sales fs
            JOIN dim_region dr ON fs.region_key = dr.region_key
            GROUP BY dr.customer_region;
        """)
        rows = cursor.fetchall()

    return [
        {"region": r[0], "revenue": float(r[1])}
        for r in rows
    ]

#Payment Distribution
def get_payment_distribution():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dp.payment_method,
                COUNT(*) AS count
            FROM fact_sales fs
            JOIN dim_payment dp ON fs.payment_key = dp.payment_key
            GROUP BY dp.payment_method;
        """)
        rows = cursor.fetchall()

    return [
        {"method": r[0], "count": r[1]}
        for r in rows
    ]

#Analytic Page

#Monthly Growth
def get_monthly_growth():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dd.year,
                dd.month,
                SUM(fs.total_revenue) AS revenue,
                SUM(fs.total_revenue) -
                LAG(SUM(fs.total_revenue)) OVER (ORDER BY dd.year, dd.month)
                AS growth
            FROM fact_sales fs
            JOIN dim_date dd ON fs.date_id = dd.date_id
            GROUP BY dd.year, dd.month
            ORDER BY dd.year, dd.month;
        """)
        rows = cursor.fetchall()

    return [
        {
            "year": r[0],
            "month": r[1],
            "revenue": float(r[2]),
            "growth": float(r[3] or 0)
        }
        for r in rows
    ]

#Ranked Categories

def get_ranked_categories():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dp.product_category,
                SUM(fs.total_revenue) AS revenue,
                RANK() OVER (ORDER BY SUM(fs.total_revenue) DESC) AS rank
            FROM fact_sales fs
            JOIN dim_product dp ON fs.product_key = dp.product_key
            GROUP BY dp.product_category;
        """)
        rows = cursor.fetchall()

    return [
        {
            "category": r[0],
            "revenue": float(r[1]),
            "rank": r[2]
        }
        for r in rows
    ]

#Products Page 

# Products
def get_top_products():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dp.product_id,
                dp.product_category,
                SUM(fs.total_revenue) AS revenue,
                SUM(fs.quantity_sold) AS units
            FROM fact_sales fs
            JOIN dim_product dp ON fs.product_key = dp.product_key
            GROUP BY dp.product_id, dp.product_category
            ORDER BY revenue DESC
           
        """)
        rows = cursor.fetchall()

    return [
        {
            "product_id": r[0],
            "category": r[1],
            "revenue": float(r[2]),
            "units": r[3]
        }
        for r in rows
    ]

#Regions Page

#Ranked Regions
def get_ranked_regions():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dr.customer_region,
                SUM(fs.total_revenue) AS revenue,
                RANK() OVER (ORDER BY SUM(fs.total_revenue) DESC) AS rank
            FROM fact_sales fs
            JOIN dim_region dr ON fs.region_key = dr.region_key
            GROUP BY dr.customer_region;
        """)
        rows = cursor.fetchall()

    return [
        {
            "region": r[0],
            "revenue": float(r[1]),
            "rank": r[2]
        }
        for r in rows
    ]

#Orders Page

#Orders list 
def get_orders(limit=10):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                fs.order_id,
                dd.order_date,
                dp.product_category,
                dr.customer_region,
                dpay.payment_method,
                fs.quantity_sold,
                fs.price,
                fs.discount_percent,
                fs.discounted_price,
                fs.total_revenue,
                fs.review_count
            FROM fact_sales fs
            JOIN dim_date dd ON fs.date_id = dd.date_id
            JOIN dim_product dp ON fs.product_key = dp.product_key
            JOIN dim_region dr ON fs.region_key = dr.region_key
            JOIN dim_payment dpay ON fs.payment_key = dpay.payment_key
            ORDER BY fs.order_id DESC
           
        """, [limit])

        rows = cursor.fetchall()

    return [
        {
            "order_id": r[0],
            "date": r[1].strftime('%Y-%m-%d') if hasattr(r[1], 'strftime') else str(r[1]),
            "product": r[2],
            "region": r[3],
            "payment": r[4],
            "quantity_sold": r[5],
            "price": float(r[6] or 0),
            "discount_percent": float(r[7] or 0),
            "discount_price": float(r[8] or 0),
            "total_revenue": float(r[9] or 0),
            "review_count": r[10] or 0
        }
        for r in rows
    ]

def get_category_performance():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dp.product_category,
                SUM(fs.total_revenue) AS revenue,
                SUM(fs.quantity_sold) AS units,
                AVG(fs.discount_percent) AS avg_discount,
                AVG(fs.rating) AS avg_rating
            FROM fact_sales fs
            JOIN dim_product dp ON fs.product_key = dp.product_key
            GROUP BY dp.product_category
            ORDER BY revenue DESC;
        """)
        rows = cursor.fetchall()
    return [
        {
            "category": r[0],
            "revenue": float(r[1] or 0),
            "units": r[2] or 0,
            "avg_discount": float(r[3] or 0),
            "avg_rating": float(r[4] or 0)
        }
        for r in rows
    ]

def get_regional_quarter_performance():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dr.customer_region,
                dd.quarter,
                SUM(fs.total_revenue) AS revenue
            FROM fact_sales fs
            JOIN dim_region dr ON fs.region_key = dr.region_key
            JOIN dim_date dd ON fs.date_id = dd.date_id
            GROUP BY dr.customer_region, dd.quarter
            ORDER BY dr.customer_region, dd.quarter;
        """)
        rows = cursor.fetchall()
    
    data = {}
    for r in rows:
        region = r[0]
        quarter = r[1]
        rev = float(r[2] or 0)
        if region not in data:
            data[region] = {"region": region, "q1": 0, "q2": 0, "q3": 0, "q4": 0}
        q_key = f"q{quarter}"
        data[region][q_key] = rev
        
    return list(data.values())

def get_recent_daily_units():
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                dd.order_date,
                SUM(fs.quantity_sold) AS units,
                SUM(fs.total_revenue) AS revenue
            FROM fact_sales fs
            JOIN dim_date dd ON fs.date_id = dd.date_id
            GROUP BY dd.order_date
            ORDER BY dd.order_date DESC
            
           
        """)
        rows = cursor.fetchall()
        
    return [
        {
            "date": str(r[0]),
            "units": r[1] or 0,
            "revenue": float(r[2] or 0)
        }
        for r in reversed(rows)
    ]
from django.urls import path,include
from .views import *

urlpatterns = [
    path('monthly-revenue-growth/',monthly_revenue_growth_view),
    # Dashboard
    path('dashboard/kpis/', dashboard_kpis_view),
    path('dashboard/revenue-time/', revenue_over_time_view),
    path('dashboard/sales-category/', sales_by_category_view),
    path('dashboard/revenue-region/', revenue_by_region_view),
    path('dashboard/payment-distribution/', payment_distribution_view),
    path('dashboard/revenue-over-time/', revenue_over_time_view),
    # Analytics
    path('analytics/monthly-growth/', monthly_growth_view),
    path('analytics/ranked-categories/', ranked_categories_view),

    # Products
    path('products/top/', top_products_view),

    # Regions
    path('regions/ranked/', ranked_regions_view),

    # Orders
    path('orders/', orders_view),

    # New
    path('analytics/category-performance/', get_category_performance_view),
    path('regions/quarterly/', get_regional_quarter_performance_view),
    path('products/daily-units/', get_recent_daily_units_view),
]
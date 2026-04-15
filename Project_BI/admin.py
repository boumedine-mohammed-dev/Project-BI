from django.contrib import admin
from .models import DimDate, DimProduct, DimRegion, DimPayment, FactSales, UserProfile
# Register your models here.

admin.site.register(UserProfile)
admin.site.register(DimDate)
admin.site.register(DimProduct)
admin.site.register(DimRegion)
admin.site.register(DimPayment)
admin.site.register(FactSales)
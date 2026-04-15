from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('active', 'Active'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    profile_image = models.TextField(blank=True, null=True) # Will store base64 string or URL

    def __str__(self):
        return self.user.username

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except:
        pass



# ✅ Dimension: Date
class DimDate(models.Model):
    date_id = models.AutoField(primary_key=True)
    order_date = models.DateField(unique=True)
    year = models.IntegerField()
    month = models.IntegerField()
    quarter = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'dim_date'

    def __str__(self):
        return f"{self.order_date}"


# ✅ Dimension: Product
class DimProduct(models.Model):
    product_key = models.AutoField(primary_key=True)
    product_id = models.IntegerField()
    product_category = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'dim_product'

    def __str__(self):
        return f"{self.product_category}"


# ✅ Dimension: Region
class DimRegion(models.Model):
    region_key = models.AutoField(primary_key=True)
    customer_region = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'dim_region'

    def __str__(self):
        return self.customer_region


# ✅ Dimension: Payment
class DimPayment(models.Model):
    payment_key = models.AutoField(primary_key=True)
    payment_method = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'dim_payment'

    def __str__(self):
        return self.payment_method


# ✅ Fact Table
class FactSales(models.Model):
    sales_key = models.AutoField(primary_key=True)
    order_id = models.IntegerField()

    date = models.ForeignKey(
        DimDate,
        on_delete=models.DO_NOTHING,
        db_column='date_id'
    )

    product = models.ForeignKey(
        DimProduct,
        on_delete=models.DO_NOTHING,
        db_column='product_key'
    )

    region = models.ForeignKey(
        DimRegion,
        on_delete=models.DO_NOTHING,
        db_column='region_key'
    )

    payment = models.ForeignKey(
        DimPayment,
        on_delete=models.DO_NOTHING,
        db_column='payment_key'
    )

    quantity_sold = models.IntegerField()
    price = models.FloatField()
    discount_percent = models.FloatField()
    discounted_price = models.FloatField()
    total_revenue = models.FloatField()
    rating = models.FloatField()
    review_count = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'fact_sales'

    def __str__(self):
        return f"Order {self.order_id}"
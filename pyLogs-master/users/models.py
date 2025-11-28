from django.db import models
from django.contrib.auth.models import AbstractUser


# Create your models here.
class User(AbstractUser):
    phone = models.CharField(max_length=50)
    privilege_id = models.IntegerField()
    warehouse_id = models.IntegerField()
    manager_id = models.IntegerField()
    customer_code = models.CharField(max_length=50)
    # level = models.IntegerField()
    level = models.IntegerField(null=True, blank=True)    
    price_quotation = models.IntegerField()
    birthday = models.DateField()
    address = models.CharField(max_length=300)
    exchange_rate = models.IntegerField()
    weight_fee = models.IntegerField()
    payment_handling_fee = models.FloatField()

from django.db import models


# Create your models here.
class WareHouseModel(models.Model):
    id = models.AutoField(primary_key=True)
    type = models.IntegerField()
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100)
    status = models.IntegerField()

    class Meta:
        db_table = 'ph_warehouse'
        managed = True

    def __str__(self):
        return self.name


class StatusModel(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100)
    sort = models.IntegerField()

    class Meta:
        db_table = 'ph_status'
        ordering = ['sort']
        managed = True

    def __str__(self):
        return self.name


class BagStatusModel(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100)

    class Meta:
        db_table = 'ph_bag_status'
        managed = True

    def __str__(self):
        return self.name


class CustomerModel(models.Model):
    id = models.AutoField(primary_key=True)
    from_name = models.CharField(max_length=100)
    from_address = models.CharField(max_length=300)
    to_name = models.CharField(max_length=100)
    to_phone = models.CharField(max_length=50)
    to_address = models.CharField(max_length=300)
    to_province = models.CharField(max_length=100)
    to_district = models.CharField(max_length=100)

    class Meta:
        db_table = 'ph_customer'
        managed = True

    def __str__(self):
        return self.id


class PrivilegeModel(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'ph_privilege'
        managed = True

    def __str__(self):
        return self.id

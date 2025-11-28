from django.db import models
from django import forms
from django.core.exceptions import ValidationError
from constants.constant import ERROR_MESSAGES, FIELD_NAME
from constants.utility import validate_code


# Create your models here.
class BagModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    merchant_id = models.IntegerField()
    customer_code = models.CharField(max_length=100, blank=True, null=True)
    bag_code = models.CharField(max_length=100)
    gross_weight = models.BigIntegerField()
    total_quantity = models.IntegerField()
    wh_id = models.IntegerField()
    description = models.CharField(max_length=500, blank=True, null=True)
    status = models.IntegerField()
    datecreated = models.IntegerField()
    exported_cn_wh_at = models.DateTimeField()
    imported_vn_wh_at = models.DateTimeField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    deleted_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_bag'
        ordering = ['-created_at']
        managed = True

    def __str__(self):
        return self.bag_code


class BagForm(forms.Form):
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    bag_code = forms.CharField(label=FIELD_NAME['bag_code'], max_length=100,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['bag_code'],
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['bag_code'], '100')
                               })
    gross_weight = forms.IntegerField(label=FIELD_NAME['gross_weight'], min_value=1,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight']
                                      })
    total_quantity = forms.IntegerField(label=FIELD_NAME['total_quantity'], min_value=1,
                                        error_messages={
                                            'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                'total_quantity'],
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                'total_quantity'],
                                            "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                'total_quantity']
                                        })
    wh_id = forms.IntegerField(label=FIELD_NAME['warehouse_code'], max_value=10, min_value=1,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['warehouse_code'],
                                   "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['warehouse_code'],
                                   'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                       FIELD_NAME['warehouse_code'], '10'),
                                   "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['warehouse_code']
                               })
    description = forms.CharField(label=FIELD_NAME['description'], required=False, max_length=500,
                                  error_messages={
                                      "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                          FIELD_NAME['description'], '500')
                                  })

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("bag_code"):
            if not validate_code(cleaned_data.get("bag_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['bag_code'])

        if cleaned_data.get("customer_code"):
            if not validate_code(cleaned_data.get("customer_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])


class SearchBagForm(forms.Form):
    bag_code = forms.CharField(label=FIELD_NAME['bag_code'], max_length=100, required=False,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['bag_code'], '100')
                               })

    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })
    status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=10, min_value=1,
                                error_messages={
                                    "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                    'max_value': ERROR_MESSAGES['max_value']['message'] % (FIELD_NAME['status'], '10'),
                                    "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status']
                                })
    from_date = forms.DateTimeField(label=FIELD_NAME['from_date'],
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['from_date'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['from_date']
                                    })
    to_date = forms.DateTimeField(label=FIELD_NAME['to_date'],
                                  error_messages={
                                      'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_date'],
                                      "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['to_date']
                                  })

from django.db import models
from django import forms
from django.core.exceptions import ValidationError
from constants.constant import ERROR_MESSAGES, FIELD_NAME
from constants.utility import validate_code


# Create your models here.
class OrderModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    user_id_vn = models.IntegerField()
    merchant_id = models.IntegerField()
    customer_code = models.CharField(max_length=100, blank=True, null=True)
    customer_id = models.IntegerField()
    tracking_code = models.CharField(max_length=100)
    tracking_code_vi = models.CharField(max_length=20)
    gross_weight = models.BigIntegerField()
    length = models.IntegerField()
    width = models.IntegerField()
    height = models.IntegerField()
    total_quantity = models.IntegerField()
    total_amount = models.IntegerField(blank=True, null=True, default=0)
    total_fee = models.IntegerField(blank=True, null=True, default=0)
    bag_id = models.IntegerField()
    bag_code = models.CharField(max_length=100)
    wh_id = models.IntegerField()
    product_name_cn = models.CharField(max_length=200)
    product_name_vi = models.CharField(max_length=200, blank=True, null=True)
    invoice_id = models.IntegerField()
    description = models.CharField(max_length=500, blank=True, null=True)
    datecreated = models.IntegerField()
    status = models.IntegerField()
    type_order = models.IntegerField()
    type_service = models.IntegerField()
    imported_cn_wh_at = models.DateTimeField()
    exported_cn_wh_at = models.DateTimeField()
    imported_vn_wh_at = models.DateTimeField()
    exported_vn_wh_at = models.DateTimeField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    deleted_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_order'
        ordering = ['-created_at']
        managed = True

    def __str__(self):
        return self.tracking_code


class OrderFeeModel(models.Model):
    id = models.AutoField(primary_key=True)
    order_id = models.IntegerField()
    domestic_fee = models.IntegerField()
    fee = models.IntegerField()
    tally_fee = models.IntegerField()
    purchase_fee = models.IntegerField()
    payonbehalf_fee = models.IntegerField()

    class Meta:
        db_table = 'ph_order_fee'
        ordering = ['-id']
        managed = True

    def __str__(self):
        return self.order_id


class OrderHistoryModel(models.Model):
    id = models.AutoField(primary_key=True)
    order_id = models.IntegerField()
    bag_id = models.IntegerField()
    user_id = models.IntegerField()
    status = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_order_history'
        ordering = ['-id']
        managed = True

    def __str__(self):
        return self.id


class OrderForm(forms.Form):
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })
    product_name_cn = forms.CharField(label=FIELD_NAME['product_name_cn'], max_length=200,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'product_name_cn'],
                                          "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                              FIELD_NAME['product_name_cn'], '200')
                                      })
    product_name_vi = forms.CharField(label=FIELD_NAME['product_name_vi'], max_length=200, required=False,
                                      error_messages={
                                          "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                              FIELD_NAME['product_name_vi'], '200')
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
    domestic_fee = forms.IntegerField(label=FIELD_NAME['domestic_fee'], required=False,
                                      error_messages={
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['domestic_fee']
                                      })
    description = forms.CharField(label=FIELD_NAME['description'], required=False, max_length=500,
                                  error_messages={
                                      "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                          FIELD_NAME['description'], '500')
                                  })

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("tracking_code"):
            if not validate_code(cleaned_data.get("tracking_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['tracking_code'])

        if cleaned_data.get("customer_code"):
            if not validate_code(cleaned_data.get("customer_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])


class TrackingCodeModel(models.Model):
    id = models.AutoField(primary_key=True)

    class Meta:
        db_table = 'ph_tracking_code'
        managed = True

    def __str__(self):
        return self.id


class UpdateCustomerCodeForm(forms.Form):
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['customer_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })


class UpdateCustomerCodeByIdForm(forms.Form):
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['customer_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    pk = forms.IntegerField(label=FIELD_NAME['tracking_code'],
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['tracking_code']
                            })


class ImportedCNWHForm(forms.Form):
    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })


class SearchOrderForm(forms.Form):
    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })
    tracking_code_vi = forms.CharField(label=FIELD_NAME['tracking_code_vi'], max_length=100, required=False,
                                       error_messages={
                                           "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                               FIELD_NAME['tracking_code_vi'], '100')
                                       })
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    bag_code = forms.CharField(label=FIELD_NAME['bag_code'], max_length=100, required=False,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['bag_code'], '100')
                               })

    status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=50, min_value=1,
                                error_messages={
                                    "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                    'max_value': ERROR_MESSAGES['max_value']['message'] % (FIELD_NAME['status'], '50'),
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
    type_order = forms.ChoiceField(label=FIELD_NAME['type_order'], required=False,
                                   choices=((1, 1), (2, 2)),
                                   error_messages={
                                       'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                           'type_order']})


class ToDeliverForm(forms.Form):
    list_id = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=1000,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['tracking_code'], '1000')
                              })
    to_name = forms.CharField(label=FIELD_NAME['to_name'], max_length=200,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_name'],
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['to_name'], '200')
                              })
    to_phone = forms.CharField(label=FIELD_NAME['to_phone'], max_length=100,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_phone'],
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['to_phone'], '100')
                               })
    to_address = forms.CharField(label=FIELD_NAME['to_address'], max_length=300,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_address'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['to_address'], '300')
                                 })
    gross_weight = forms.IntegerField(label=FIELD_NAME['gross_weight'], min_value=1,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight']
                                      })
    price_quotation = forms.IntegerField(label=FIELD_NAME['price_quotation'], min_value=1,
                                         error_messages={
                                             'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                 'price_quotation'],
                                             "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                 'price_quotation'],
                                             "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                 'price_quotation']
                                         })

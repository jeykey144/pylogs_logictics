from django.db import models
from django import forms
from django.core.exceptions import ValidationError
from constants.constant import ERROR_MESSAGES, FIELD_NAME
from constants.utility import validate_code


# Create your models here.
class OfficialGoodsHistoryModel(models.Model):
    id = models.AutoField(primary_key=True)
    order_id = models.IntegerField()
    merchant_id = models.IntegerField()
    user_id = models.IntegerField()
    status = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_official_goods_history'
        ordering = ['-id']
        managed = True

    def __str__(self):
        return self.id

class OfficialGoodsTrackingCodeModel(models.Model):
    id = models.AutoField(primary_key=True)

    class Meta:
        db_table = 'ph_official_goods_tracking_code'
        managed = True

    def __str__(self):
        return self.id


class OfficialGoodsModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    user_id_vn = models.IntegerField()
    merchant_id = models.IntegerField()
    customer_code = models.CharField(max_length=100)
    tracking_code = models.CharField(max_length=100)
    sub_tracking_code = models.CharField(max_length=1000)
    sys_tracking_code = models.CharField(max_length=20)
    gross_weight = models.BigIntegerField()
    volume = models.FloatField()
    to_address = models.CharField(max_length=400)
    number_of_packages = models.IntegerField()
    product_name = models.CharField(max_length=200)
    invoice_product_name = models.CharField(max_length=200)
    description = models.CharField(max_length=500)
    total_quantity = models.IntegerField()
    hs_code = models.CharField(max_length=50)
    image_path = models.CharField(max_length=500)
    image_name = models.CharField(max_length=200)
    product_url = models.TextField()
    size = models.CharField(max_length=300)
    material = models.CharField(max_length=300)
    voltage = models.CharField(max_length=300)
    manufacturer = models.CharField(max_length=100)
    total_item_quantity = models.IntegerField()
    invoice_amount = models.IntegerField()
    item_unit = models.CharField(max_length=100)
    VAT = models.FloatField()
    import_tax = models.FloatField()
    status = models.IntegerField()
    invoice_id = models.IntegerField()
    imported_cn_wh_at = models.DateTimeField()
    exported_cn_wh_at = models.DateTimeField()
    imported_vn_wh_at = models.DateTimeField()
    exported_vn_wh_at = models.DateTimeField()
    datecreated = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    deleted_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_official_goods'
        ordering = ['-id']
        managed = True

    def __str__(self):
        return self.tracking_code


class OfficalGoodsForm(forms.Form):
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
    sub_tracking_code = forms.CharField(label=FIELD_NAME['sub_tracking_code'], max_length=1000, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['sub_tracking_code'], '1000')
                                    })
    to_address = forms.CharField(label=FIELD_NAME['to_address'], max_length=400,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_address'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['to_address'], '400')
                                 })
    number_of_packages = forms.IntegerField(label=FIELD_NAME['number_of_packages'], min_value=0,
                                            error_messages={
                                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                    'number_of_packages'],
                                                "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                    'number_of_packages'],
                                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                    'number_of_packages']
                                            })
    product_name = forms.CharField(label=FIELD_NAME['product_name'], max_length=300,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                           'product_name'],
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           FIELD_NAME['product_name'], '300')
                                   })
    invoice_product_name = forms.CharField(label=FIELD_NAME['invoice_product_name'], max_length=300, required=False,
                                           error_messages={
                                               "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                                   FIELD_NAME['invoice_product_name'], '300')
                                           })
    gross_weight = forms.IntegerField(label=FIELD_NAME['gross_weight'], min_value=1,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight']
                                      })
    volume = forms.FloatField(label=FIELD_NAME['volume'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['volume'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['volume'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['volume']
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
    description = forms.CharField(label=FIELD_NAME['description'], required=False, max_length=300,
                                  error_messages={
                                      "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                          FIELD_NAME['description'], '300')
                                  })
    hs_code = forms.CharField(label=FIELD_NAME['hs_code'], required=False, max_length=50,
                              error_messages={
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['hs_code'], '50')
                              })
    product_url = forms.URLField(label=FIELD_NAME['product_url'], required=False, max_length=1000,
                                 error_messages={
                                     "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                         'product_url'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['product_url'], '1000')
                                 })
    size = forms.CharField(label=FIELD_NAME['size'], required=False, max_length=300,
                           error_messages={
                               "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                   FIELD_NAME['size'], '300')
                           })
    material = forms.CharField(label=FIELD_NAME['material'], required=False, max_length=300,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['material'], '300')
                               })
    voltage = forms.CharField(label=FIELD_NAME['voltage'], required=False, max_length=300,
                              error_messages={
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['voltage'], '300')
                              })
    manufacturer = forms.CharField(label=FIELD_NAME['manufacturer'], required=False, max_length=100,
                                   error_messages={
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           FIELD_NAME['manufacturer'], '100')
                                   })
    total_item = forms.IntegerField(label=FIELD_NAME['total_quantity'], min_value=1, required=False,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                            'total_quantity'],
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                            'total_quantity'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                            'total_quantity']
                                    })
    invoice_amount = forms.IntegerField(label=FIELD_NAME['invoice_amount'], min_value=0,
                                        error_messages={
                                            'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                'invoice_amount'],
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                'invoice_amount'],
                                            "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                'invoice_amount']
                                        })
    item_unit = forms.CharField(label=FIELD_NAME['item_unit'], required=False, max_length=100,
                                error_messages={
                                    "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                        FIELD_NAME['item_unit'], '100')
                                })
    vat = forms.FloatField(label=FIELD_NAME['vat'], min_value=0, required=False,
                           error_messages={
                               "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                   'vat'],
                               "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                   'vat']
                           })
    import_tax = forms.FloatField(label=FIELD_NAME['import_tax'], min_value=0, required=False,
                                  error_messages={
                                      "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                          'import_tax']
                                  })

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("tracking_code"):
            if not validate_code(cleaned_data.get("tracking_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['tracking_code'])

        if cleaned_data.get("customer_code"):
            if not validate_code(cleaned_data.get("customer_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])


class SearchOfficalGoodsForm(forms.Form):
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100, required=False,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })
    status = forms.CharField(label=FIELD_NAME['status'], required=False, max_length=10,
                             error_messages={
                                 'max_length': ERROR_MESSAGES['max_length']['message'] % (FIELD_NAME['status'], '10'),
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
    list_id = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=1000, required=False,
                              error_messages={
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['tracking_code'], '1000')
                              })


class UpdateByIdForm(forms.Form):
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    sub_tracking_code = forms.CharField(label=FIELD_NAME['sub_tracking_code'], max_length=1000, required=False,
                                        error_messages={
                                            "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                                FIELD_NAME['sub_tracking_code'], '1000')
                                        })
    product_name = forms.CharField(label=FIELD_NAME['product_name'], max_length=300,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                           'product_name'],
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           FIELD_NAME['product_name'], '300')
                                   })
    invoice_product_name = forms.CharField(label=FIELD_NAME['invoice_product_name'], max_length=300, required=False,
                                           error_messages={
                                               "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                                   FIELD_NAME['invoice_product_name'], '300')
                                           })
    invoice_amount = forms.IntegerField(label=FIELD_NAME['invoice_amount'], min_value=0,
                                        error_messages={
                                            'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                'invoice_amount'],
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                'invoice_amount'],
                                            "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                'invoice_amount']
                                        })
    number_of_packages = forms.IntegerField(label=FIELD_NAME['number_of_packages'], min_value=0,
                                            error_messages={
                                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                    'number_of_packages'],
                                                "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                    'number_of_packages'],
                                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                    'number_of_packages']
                                            })
    gross_weight = forms.IntegerField(label=FIELD_NAME['gross_weight'], min_value=1,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight']
                                      })
    volume = forms.FloatField(label=FIELD_NAME['volume'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['volume'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['volume'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['volume']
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
    to_address = forms.CharField(label=FIELD_NAME['to_address'], max_length=400,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_address'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['to_address'], '400')
                                 })
    product_url = forms.URLField(label=FIELD_NAME['product_url'], required=False, max_length=1000,
                                 error_messages={
                                     "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                         'product_url'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['product_url'], '1000')
                                 })
    material = forms.CharField(label=FIELD_NAME['material'], required=False, max_length=300,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['material'], '300')
                               })
    voltage = forms.CharField(label=FIELD_NAME['voltage'], required=False, max_length=300,
                              error_messages={
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['voltage'], '300')
                              })
    manufacturer = forms.CharField(label=FIELD_NAME['manufacturer'], required=False, max_length=100,
                                   error_messages={
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           FIELD_NAME['manufacturer'], '100')
                                   })
    item_unit = forms.CharField(label=FIELD_NAME['item_unit'], required=False, max_length=100,
                                error_messages={
                                    "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                        FIELD_NAME['item_unit'], '100')
                                })
    VAT = forms.FloatField(label=FIELD_NAME['vat'], min_value=0, required=False,
                           error_messages={
                               'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                   'vat'],
                               "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                   'vat'],
                               "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                   'vat']
                           })
    import_tax = forms.FloatField(label=FIELD_NAME['import_tax'], min_value=0, required=False,
                                  error_messages={
                                      'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                          'import_tax']
                                  })
    description = forms.CharField(label=FIELD_NAME['description'], required=False, max_length=300,
                                  error_messages={
                                      "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                          FIELD_NAME['description'], '300')
                                  })

    order_id = forms.IntegerField(label=FIELD_NAME['tracking_code'],
                                  error_messages={
                                      'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                      "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['tracking_code']
                                  })


class ToDeliverForm(forms.Form):
    list_id = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=1000,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code'],
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['tracking_code'], '1000')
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
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                              'gross_weight']
                                      })
    volume = forms.FloatField(label=FIELD_NAME['volume'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'volume'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'volume'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                      'volume']
                              })
    invoice_amount = forms.IntegerField(label=FIELD_NAME['invoice_amount'], min_value=1,
                                        error_messages={
                                            'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                'invoice_amount'],
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                'invoice_amount'],
                                            "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                'invoice_amount']
                                        })
    delivery_freight = forms.IntegerField(label=FIELD_NAME['price_quotation'], min_value=0,
                                          error_messages={
                                              'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                  'price_quotation'],
                                              "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                  'price_quotation'],
                                              "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                  'price_quotation']
                                          })
    oversized_freight = forms.IntegerField(label=FIELD_NAME['price_quotation'], min_value=0,
                                           error_messages={
                                               'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                   'price_quotation'],
                                               "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                   'price_quotation'],
                                               "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                   'price_quotation']
                                           })
    entrusted_freight = forms.FloatField(label=FIELD_NAME['price_quotation'], min_value=0, max_value=0.5,
                                         error_messages={
                                             'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                 'price_quotation'],
                                             "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                 'price_quotation'],
                                             "max_value": ERROR_MESSAGES['max_value']['message'] % (
                                                 FIELD_NAME['price_quotation'], '50%'),
                                             "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                 'price_quotation']
                                         })
    vat = forms.FloatField(label=FIELD_NAME['vat'], min_value=0, max_value=0.5,
                           error_messages={
                               'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                   'vat'],
                               "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                   'vat'],
                               "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                   FIELD_NAME['vat'], '50%'),
                               "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                   'vat']
                           })
    import_tax = forms.FloatField(label=FIELD_NAME['import_tax'], min_value=0, max_value=0.5,
                                  error_messages={
                                      'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                          FIELD_NAME['import_tax'], '50%'),
                                      "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                          'import_tax']
                                  })

from django.db import models
from django import forms
from constants.constant import ERROR_MESSAGES, FIELD_NAME


# Create your models here.
class InvoiceModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    merchant_id = models.IntegerField()
    customer_code = models.CharField(max_length=100)
    type_order = models.IntegerField()
    to_name = models.CharField(max_length=200)
    to_phone = models.CharField(max_length=100)
    to_address = models.CharField(max_length=300)
    gross_weight = models.IntegerField()
    money_collect = models.IntegerField()
    payment_status = models.IntegerField()
    transaction_id = models.IntegerField()
    description = models.CharField(max_length=300)
    price_quotation = models.IntegerField()
    payment_method = models.IntegerField()
    wh_id = models.IntegerField()
    last_update_user = models.IntegerField()
    updated_at = models.DateTimeField()
    created_at = models.DateTimeField()
    deleted_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_invoice'
        managed = True


class OfficialGoodsInvoiceModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    merchant_id = models.IntegerField()
    customer_code = models.CharField(max_length=100)
    to_address = models.CharField(max_length=300)
    gross_weight = models.IntegerField()
    weight_charge = models.IntegerField()
    weight_freight = models.IntegerField()
    volume = models.FloatField()
    oversized_charge = models.IntegerField()
    oversized_freight = models.IntegerField()
    invoice_amount = models.IntegerField()
    entrusted_charge = models.IntegerField()
    entrusted_freight = models.IntegerField()
    money_collect = models.IntegerField()
    VAT = models.FloatField()
    import_tax = models.FloatField()
    payment_status = models.IntegerField()
    transaction_id = models.IntegerField()
    description = models.CharField(max_length=300)
    payment_method = models.IntegerField()
    last_update_user = models.IntegerField()
    updated_at = models.DateTimeField()
    created_at = models.DateTimeField()
    deleted_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_official_goods_invoice'
        managed = True


class SearchInvoiceForm(forms.Form):
    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100')
                                    })
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=100, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '100')
                                    })
    payment_status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=10, min_value=1,
                                        error_messages={
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                            'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                                FIELD_NAME['status'], '10'),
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


class UpdateInvoiceForm(forms.Form):
    invoice_id = forms.IntegerField(label=FIELD_NAME['invoice_code'], min_value=1,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['invoice_code'],
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                            'invoice_code'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['invoice_code']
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


class UpdateOfficialGoodsInvoiceForm(forms.Form):
    invoice_id = forms.IntegerField(label=FIELD_NAME['invoice_code'], min_value=1,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['invoice_code'],
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                            'invoice_code'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['invoice_code']
                                    })

    gross_weight = forms.IntegerField(label=FIELD_NAME['gross_weight'], min_value=0,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                              'gross_weight'],
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight']
                                      })
    weight_charge = forms.IntegerField(label=FIELD_NAME['price_quotation'], min_value=0,
                                       error_messages={
                                           'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                               'price_quotation'],
                                           "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                               'price_quotation'],
                                           "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                               'price_quotation']
                                       })
    volume = forms.FloatField(label=FIELD_NAME['volume'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'volume'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'volume'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['volume']
                              })
    oversized_charge = forms.IntegerField(label=FIELD_NAME['price_quotation'], min_value=0,
                                          error_messages={
                                              'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                  'price_quotation'],
                                              "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                  'price_quotation'],
                                              "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                  'price_quotation']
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
    entrusted_charge = forms.FloatField(label=FIELD_NAME['price_quotation'], min_value=0,
                                        error_messages={
                                            'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                                'price_quotation'],
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                'price_quotation'],
                                            "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                'price_quotation']
                                        })
    vat = forms.FloatField(label=FIELD_NAME['vat'], min_value=0,
                           error_messages={
                               'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                   'vat'],
                               "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                   'vat'],
                               "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                   'vat']
                           })
    import_tax = forms.FloatField(label=FIELD_NAME['import_tax'], min_value=0,
                                  error_messages={
                                      'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                          'import_tax'],
                                      "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                          'import_tax']
                                  })


class AddOrderForm(forms.Form):
    invoice_id = forms.IntegerField(label=FIELD_NAME['invoice_code'], min_value=1,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['invoice_code'],
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                            'invoice_code'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['invoice_code']
                                    })

    tracking_code = forms.CharField(label=FIELD_NAME['tracking_code'], max_length=100,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['tracking_code'], '100'),
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code']
                                    })


class UpdatePaymentForm(forms.Form):
    invoice_id = forms.IntegerField(label=FIELD_NAME['invoice_code'], min_value=1,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['invoice_code'],
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                            'invoice_code'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['invoice_code']
                                    })
    payment_status = forms.IntegerField(label=FIELD_NAME['status'], max_value=10, min_value=1,
                                        error_messages={
                                            'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['status'],
                                            "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                            'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                                FIELD_NAME['status'], '10'),
                                            "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status']
                                        })
    description = forms.CharField(label=FIELD_NAME['description'], max_length=300, required=False,
                                  error_messages={
                                      "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                          FIELD_NAME['description'], '300'),
                                      'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['tracking_code']
                                  })

from django.db import models
from django import forms
from constants.constant import ERROR_MESSAGES, FIELD_NAME


# Create your models here.
class SearchForm(forms.Form):
    merchant_id = forms.IntegerField(label=FIELD_NAME['customer_code'], required=False, min_value=1,
                                     error_messages={
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'customer_code'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code']
                                     })
    status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=10, min_value=0,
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
    bank_id = forms.IntegerField(label=FIELD_NAME['bank'], required=False, min_value=0,
                                 error_messages={
                                     "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['bank'],
                                     "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['bank']
                                 })
    warehouse_id = forms.IntegerField(label=FIELD_NAME['warehouse'], required=False, max_value=20, min_value=1,
                                      error_messages={
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['warehouse'],
                                          'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                              FIELD_NAME['warehouse'], '20'),
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['warehouse']
                                      })


class SearchWithoutDateForm(forms.Form):
    merchant_id = forms.IntegerField(label=FIELD_NAME['customer_code'], required=False, min_value=1,
                                     error_messages={
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'customer_code'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code']
                                     })
    user_id = forms.IntegerField(label=FIELD_NAME['staff_code'], required=False, min_value=1,
                                 error_messages={
                                     "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                         'staff_code'],
                                     "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['staff_code']
                                 })
    from_amount = forms.IntegerField(label=FIELD_NAME['from_amount'], min_value=0, required=False,
                                     error_messages={
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'from_amount'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['from_amount']
                                     })
    to_amount = forms.IntegerField(label=FIELD_NAME['to_amount'], min_value=0, required=False,
                                   error_messages={
                                       "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                           'to_amount'],
                                       "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['to_amount']
                                   })

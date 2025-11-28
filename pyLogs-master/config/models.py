from django.db import models
from django import forms
from constants.constant import ERROR_MESSAGES, FIELD_NAME
from django.contrib.auth import get_user_model

UserModel = get_user_model()


# Create your models here.
class BalanceModel(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(UserModel, to_field='id', db_column='user_id', related_name='balance_user',
                                on_delete=models.CASCADE, unique=True)
    amount = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ph_balance'
        managed = True

    def __str__(self):
        return self.id


class ConfigModel(models.Model):
    id = models.AutoField(primary_key=True)
    code = models.CharField(max_length=10)
    name = models.CharField(max_length=300)
    value = models.IntegerField()

    class Meta:
        db_table = 'ph_config'
        managed = True

    def __str__(self):
        return self.id


class ConfigForm(forms.Form):
    name = forms.ChoiceField(label=FIELD_NAME['field_name'],
                             choices=(('rate', 'rate'), ('commission', 'commission'), ('insurance', 'insurance'),
                                      ('totallink', 'totallink')),
                             required=True,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['field_name'],
                                 'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                     'field_name']})
    value = forms.IntegerField(label=FIELD_NAME['value'], min_value=0,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['value'],
                                   "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['value'],
                                   "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['value']
                               })


class WarehouseForm(forms.Form):
    pk = forms.IntegerField(label=FIELD_NAME['ID'], min_value=1,
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                    'ID'],
                                "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                    'ID'],
                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['ID']
                            })

    name = forms.ChoiceField(label=FIELD_NAME['field_name'],
                             choices=(('name', 'name'), ('status', 'status'), ('from_weight', 'from_weight'),
                                      ('to_weight', 'to_weight'), ('fee', 'fee'), ('type_service', 'type_service'),
                                      ('type_order', 'type_order'), ('from_amount', 'from_amount'),
                                      ('to_amount', 'to_amount'), ('percent', 'percent'),
                                      ('from_quantity', 'from_quantity'), ('to_quantity', 'to_quantity'),
                                      ('type', 'type'), ('vip0', 'vip0'), ('vip1', 'vip1'), ('vip2', 'vip2')
                                      , ('vip3', 'vip3'), ('vip4', 'vip4'), ('vip5', 'vip5'), ('vip6', 'vip6')
                                      , ('vip7', 'vip7'), ('vip8', 'vip8'), ('bank_name', 'bank_name')
                                      , ('account_name', 'account_name'), ('account_number', 'account_number')
                                      , ('branch', 'branch'), ('description', 'description'),
                                      ('refer_code', 'refer_code')),
                             required=True,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['field_name'],
                                 'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                     'field_name']})

    value = forms.CharField(label=FIELD_NAME['value'],
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['value'],
                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['value'],
                            })


class WarehouseCreateForm(forms.Form):
    type = forms.ChoiceField(label=FIELD_NAME['warehouse_type'],
                             choices=(('1', '1'), ('2', '2')),
                             required=True,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['warehouse_type'],
                                 'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                     'warehouse_type']})

    name = forms.CharField(label=FIELD_NAME['warehouse_name'], max_length=100,
                           error_messages={
                               'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['warehouse_name'],
                               "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['warehouse_name'],
                               "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                   FIELD_NAME['warehouse_name'], '100')
                           })


class DeliveryModel(models.Model):
    id = models.AutoField(primary_key=True)
    from_wh = models.CharField(max_length=10)
    to_wh = models.CharField(max_length=10)
    from_weight = models.IntegerField()
    to_weight = models.IntegerField()
    type_order = models.IntegerField()
    type_service = models.IntegerField()
    fee = models.IntegerField()

    class Meta:
        db_table = 'ph_delivery'
        managed = True

    def __str__(self):
        return self.id


class SearchDeliveryForm(forms.Form):
    from_wh = forms.IntegerField(label=FIELD_NAME['from_warehouse'], required=False, max_value=2000, min_value=1,
                                 error_messages={
                                     "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                         'from_warehouse'],
                                     'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                         FIELD_NAME['from_warehouse'], '2000'),
                                     "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                         'from_warehouse']
                                 })
    to_wh = forms.IntegerField(label=FIELD_NAME['to_warehouse'], required=False, max_value=2000, min_value=1,
                               error_messages={
                                   "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                       'to_warehouse'],
                                   'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                       FIELD_NAME['to_warehouse'], '2000'),
                                   "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                       'to_warehouse']
                               })
    type_order = forms.ChoiceField(label=FIELD_NAME['type_order'],
                                   choices=(('1', '1'), ('2', '2')),
                                   required=False,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['type_order'],
                                       'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                           'type_order']})
    type_service = forms.ChoiceField(label=FIELD_NAME['type_service'],
                                     choices=(('1', '1'), ('2', '2')),
                                     required=False,
                                     error_messages={
                                         'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['type_service'],
                                         'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                             'type_service']})


class DeliveryCreateForm(forms.Form):
    from_wh = forms.IntegerField(label=FIELD_NAME['from_warehouse'], max_value=2000, min_value=1,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['from_warehouse'],
                                     "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                         'from_warehouse'],
                                     'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                         FIELD_NAME['from_warehouse'], '2000'),
                                     "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                         'from_warehouse']
                                 })
    to_wh = forms.IntegerField(label=FIELD_NAME['to_warehouse'], max_value=2000, min_value=1,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['to_warehouse'],
                                   "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                       'to_warehouse'],
                                   'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                       FIELD_NAME['to_warehouse'], '2000'),
                                   "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                       'to_warehouse']
                               })
    type_order = forms.ChoiceField(label=FIELD_NAME['type_order'],
                                   choices=(('1', '1'), ('2', '2')),
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['type_order'],
                                       'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                           'type_order']})
    type_service = forms.ChoiceField(label=FIELD_NAME['type_service'],
                                     choices=(('1', '1'), ('2', '2')),
                                     error_messages={
                                         'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['type_service'],
                                         'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                             'type_service']})
    from_weight = forms.IntegerField(label=FIELD_NAME['from_weight'], min_value=0,
                                     error_messages={
                                         'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                             'from_weight'],
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'from_weight'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['from_weight']
                                     })
    to_weight = forms.IntegerField(label=FIELD_NAME['to_weight'], min_value=0,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                           'to_weight'],
                                       "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                           'to_weight'],
                                       "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['to_weight']
                                   })
    fee = forms.IntegerField(label=FIELD_NAME['fee_vn'], min_value=0,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                     'fee_vn'],
                                 "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                     'fee_vn'],
                                 "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['fee_vn']
                             })


class PurchaseFeeModel(models.Model):
    id = models.AutoField(primary_key=True)
    from_amount = models.BigIntegerField()
    to_amount = models.BigIntegerField()
    percent = models.IntegerField()
    fee = models.IntegerField()

    class Meta:
        db_table = 'ph_purchase_fee'
        managed = True

    def __str__(self):
        return self.id


class TallyFeeModel(models.Model):
    id = models.AutoField(primary_key=True)
    from_quantity = models.IntegerField()
    to_quantity = models.IntegerField()
    type = models.IntegerField()
    fee = models.IntegerField()

    class Meta:
        db_table = 'ph_tally_fee'
        ordering = ['type', 'from_quantity']
        managed = True

    def __str__(self):
        return self.id


class TallyFeeForm(forms.Form):
    type = forms.ChoiceField(label=FIELD_NAME['type'],
                             choices=(('1', '1'), ('2', '2')),
                             required=True,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['type'],
                                 'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME['type']})

    from_quantity = forms.IntegerField(label=FIELD_NAME['from_quantity'], min_value=0,
                                       error_messages={
                                           'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                               'from_quantity'],
                                           "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                               'from_quantity'],
                                           "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['from_quantity']
                                       })
    to_quantity = forms.IntegerField(label=FIELD_NAME['to_quantity'], min_value=0,
                                     error_messages={
                                         'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                             'to_quantity'],
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'to_quantity'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['to_quantity']
                                     })
    fee = forms.IntegerField(label=FIELD_NAME['fee'], min_value=0,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                     'fee'],
                                 "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                     'fee'],
                                 "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['fee']
                             })


class PayOnBehalfFeeModel(models.Model):
    id = models.AutoField(primary_key=True)
    from_amount = models.BigIntegerField()
    to_amount = models.BigIntegerField()
    vip0 = models.IntegerField()
    vip1 = models.IntegerField()
    vip2 = models.IntegerField()
    vip3 = models.IntegerField()
    vip4 = models.IntegerField()
    vip5 = models.IntegerField()
    vip6 = models.IntegerField()
    vip7 = models.IntegerField()
    vip8 = models.IntegerField()

    class Meta:
        db_table = 'ph_pay_on_behalf_fee'
        ordering = ['from_amount']
        managed = True

    def __str__(self):
        return self.id


class PayOnBehalfFeeForm(forms.Form):
    from_amount = forms.IntegerField(label=FIELD_NAME['from_amount'], min_value=0,
                                     error_messages={
                                         'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                             'from_amount'],
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'from_amount'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['from_amount']
                                     })
    to_amount = forms.IntegerField(label=FIELD_NAME['to_amount'], min_value=0,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                           'to_amount'],
                                       "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                           'to_amount'],
                                       "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['to_amount']
                                   })
    vip0 = forms.IntegerField(label=FIELD_NAME['vip0'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip0'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip0'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip0']
                              })
    vip1 = forms.IntegerField(label=FIELD_NAME['vip1'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip1'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip1'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip1']
                              })
    vip2 = forms.IntegerField(label=FIELD_NAME['vip2'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip2'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip2'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip2']
                              })
    vip3 = forms.IntegerField(label=FIELD_NAME['vip3'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip3'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip3'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip3']
                              })
    vip4 = forms.IntegerField(label=FIELD_NAME['vip4'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip4'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip4'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip4']
                              })
    vip5 = forms.IntegerField(label=FIELD_NAME['vip5'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip5'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip5'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip5']
                              })
    vip6 = forms.IntegerField(label=FIELD_NAME['vip6'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip6'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip6'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip6']
                              })
    vip7 = forms.IntegerField(label=FIELD_NAME['vip7'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip7'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip7'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip7']
                              })
    vip8 = forms.IntegerField(label=FIELD_NAME['vip8'], min_value=0,
                              error_messages={
                                  'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                      'vip8'],
                                  "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                      'vip8'],
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['vip8']
                              })


class BankModel(models.Model):
    id = models.AutoField(primary_key=True)
    bank_name = models.CharField(max_length=100)
    account_name = models.CharField(max_length=150)
    account_number = models.CharField(max_length=50)
    branch = models.CharField(max_length=300)
    status = models.IntegerField()
    updated_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_bank'
        managed = True

    def __str__(self):
        return self.id


class BankCreateForm(forms.Form):
    bank_name = forms.CharField(label=FIELD_NAME['bank_name'], max_length=100,
                                error_messages={
                                    'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['bank_name'],
                                    "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['bank_name'],
                                    "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                        FIELD_NAME['bank_name'], '100')
                                })
    account_name = forms.CharField(label=FIELD_NAME['account_name'], max_length=150,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['account_name'],
                                       "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['account_name'],
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           FIELD_NAME['account_name'], '150')
                                   })
    account_number = forms.CharField(label=FIELD_NAME['account_number'], max_length=50,
                                     error_messages={
                                         'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                             'account_number'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['account_number'],
                                         "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                             FIELD_NAME['account_number'], '50')
                                     })
    branch = forms.CharField(label=FIELD_NAME['branch'], max_length=300,
                             error_messages={
                                 'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['branch'],
                                 "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['branch'],
                                 "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                     FIELD_NAME['branch'], '300')
                             })


class TransactionModel(models.Model):
    id = models.AutoField(primary_key=True)
    type = models.IntegerField()
    user_id = models.IntegerField()
    merchant_id = models.IntegerField()
    payment_method = models.IntegerField()
    cash_id = models.IntegerField()
    refer_code = models.CharField(max_length=50)
    amount = models.IntegerField()
    description = models.CharField(max_length=300)
    balance = models.BigIntegerField()
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_transaction'
        ordering = ['-created_at']
        managed = True

    def __str__(self):
        return self.id


class CashInModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    merchant_id = models.IntegerField()
    payment_method = models.IntegerField()
    amount = models.IntegerField()
    status = models.IntegerField()
    bank_id = models.IntegerField()
    bank_name = models.CharField(max_length=100)
    account_name = models.CharField(max_length=150)
    account_number = models.CharField(max_length=50)
    branch = models.CharField(max_length=300)
    refer_code = models.CharField(max_length=50)
    description = models.CharField(max_length=300)
    accepted_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_cash_in'
        managed = True

    def __str__(self):
        return self.id


class CashOutModel(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.IntegerField()
    merchant_id = models.IntegerField()
    payment_method = models.IntegerField()
    amount = models.IntegerField()
    status = models.IntegerField()
    bank_name = models.CharField(max_length=100)
    account_name = models.CharField(max_length=150)
    account_number = models.CharField(max_length=50)
    branch = models.CharField(max_length=300)
    refer_code = models.CharField(max_length=50)
    description = models.CharField(max_length=300)
    accepted_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        db_table = 'ph_cash_out'
        managed = True

    def __str__(self):
        return self.id


class SearchForm(forms.Form):
    merchant_id = forms.IntegerField(label=FIELD_NAME['customer_code'], required=False, min_value=1,
                                     error_messages={
                                         "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                             'customer_code'],
                                         "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code']
                                     })
    refer_code = forms.CharField(label=FIELD_NAME['refer_code'], max_length=50, required=False,
                                 error_messages={
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['refer_code'], '100')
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

    payment_method = forms.ChoiceField(label=FIELD_NAME['payment_method'],
                                       choices=(('1', '1'), ('2', '2')),
                                       required=False,
                                       error_messages={
                                           'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                               'payment_method'],
                                           'invalid_choice': ERROR_MESSAGES['invalid_choice']['message'] % FIELD_NAME[
                                               'payment_method']})


class OfficialGoodsDeliveryModel(models.Model):
    id = models.AutoField(primary_key=True)
    type = models.IntegerField()
    location = models.IntegerField()
    min = models.IntegerField()
    max = models.IntegerField()
    freight = models.IntegerField()

    class Meta:
        db_table = 'ph_official_goods_delivery'
        managed = True

    def __str__(self):
        return self.id


class OfficialGoodsOversizedModel(models.Model):
    id = models.AutoField(primary_key=True)
    type = models.IntegerField()
    location = models.IntegerField()
    min = models.IntegerField()
    max = models.IntegerField()
    freight = models.IntegerField()

    class Meta:
        db_table = 'ph_official_goods_oversized'
        managed = True

    def __str__(self):
        return self.id


class OfficialGoodsEntrustedModel(models.Model):
    id = models.AutoField(primary_key=True)
    type = models.IntegerField()
    min = models.IntegerField()
    max = models.IntegerField()
    percent = models.IntegerField()

    class Meta:
        db_table = 'ph_official_goods_entrusted'
        managed = True

    def __str__(self):
        return self.id

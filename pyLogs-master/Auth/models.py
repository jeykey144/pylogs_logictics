from django import forms
from django.core.exceptions import ValidationError
from constants.constant import ERROR_MESSAGES, FIELD_NAME
from constants.caches import WarehouseVNCache, PrivilegeCache, UserStatusCache, UserCache
from constants.utility import validate_code, validate_phone


class SearchUserForm(forms.Form):
    username = forms.CharField(label=FIELD_NAME['username'], max_length=50, required=False,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['username'], '50')
                               })
    phone = forms.CharField(label=FIELD_NAME['phone'], max_length=50, required=False,
                            error_messages={
                                "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                    FIELD_NAME['phone'], '50')
                            })
    privilege_id = forms.IntegerField(label=FIELD_NAME['privilege'], required=False, max_value=20, min_value=1,
                                      error_messages={
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['privilege'],
                                          'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                              FIELD_NAME['privilege'], '20'),
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['privilege']
                                      })
    warehouse_id = forms.IntegerField(label=FIELD_NAME['warehouse'], required=False, max_value=20, min_value=1,
                                      error_messages={
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['warehouse'],
                                          'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                              FIELD_NAME['warehouse'], '20'),
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['warehouse']
                                      })
    status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=20, min_value=0,
                                error_messages={
                                    "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                    'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                        FIELD_NAME['status'], '20'),
                                    "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status']
                                })
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=50, required=False,
                                    error_messages={
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '50')
                                    })
    level = forms.IntegerField(label=FIELD_NAME['level'], required=False, max_value=6, min_value=0,
                               error_messages={
                                   "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['level'],
                                   'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                       FIELD_NAME['level'], '6'),
                                   "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['level']
                               })
    manager_id = forms.IntegerField(label=FIELD_NAME['seller'], required=False, min_value=1,
                                    error_messages={
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['seller'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['seller']
                                    })


class CreateUserForm(forms.Form):
    username = forms.CharField(label=FIELD_NAME['username'], max_length=50, required=True,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['username'],
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['username'], '50')
                               })
    phone = forms.CharField(label=FIELD_NAME['phone'], max_length=50, required=True,
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['phone'],
                                "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                    FIELD_NAME['phone'], '50')
                            })
    first_name = forms.CharField(label=FIELD_NAME['first_name'], max_length=150, required=True,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['first_name'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['first_name'], '150')
                                 })
    last_name = forms.CharField(label=FIELD_NAME['last_name'], max_length=150, required=True,
                                error_messages={
                                    'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['last_name'],
                                    "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                        FIELD_NAME['last_name'], '150')
                                })
    privilege_id = forms.IntegerField(label=FIELD_NAME['privilege'], required=True, max_value=20, min_value=1,
                                      error_messages={
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['privilege'],
                                          'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                              FIELD_NAME['privilege'], '20'),
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['privilege'],
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['privilege']
                                      })
    warehouse_id = forms.IntegerField(label=FIELD_NAME['warehouse'], required=False, max_value=20, min_value=1,
                                      error_messages={
                                          "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['warehouse'],
                                          'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                              FIELD_NAME['warehouse'], '20'),
                                          "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['warehouse']
                                      })
    status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=20, min_value=0,
                                error_messages={
                                    "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                    'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                        FIELD_NAME['status'], '20'),
                                    "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status']
                                })
    password = forms.CharField(label=FIELD_NAME['password'], max_length=50, required=False,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['password'], '50')
                               })
    repeat_password = forms.CharField(label=FIELD_NAME['repeat_password'], max_length=50, required=False,
                                      error_messages={
                                          "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                              FIELD_NAME['repeat_password'], '50')
                                      })

    def clean(self):
        warehouses = WarehouseVNCache().get()
        privileges = PrivilegeCache().get()
        user_status = UserStatusCache().get()

        cleaned_data = super().clean()
        if cleaned_data.get("username"):
            if not validate_code(cleaned_data.get("username")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['username'])

        if cleaned_data.get("phone"):
            if not validate_phone(cleaned_data.get("phone")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['phone'])

        if cleaned_data.get("privilege_id"):
            if cleaned_data.get("privilege_id") not in privileges:
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['privilege'])

        if cleaned_data.get("warehouse_id"):
            if cleaned_data.get("warehouse_id") not in warehouses:
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['warehouse'])

        if cleaned_data.get("status"):
            if cleaned_data.get("status") not in user_status:
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status'])

        password1 = cleaned_data.get("password")
        password2 = cleaned_data.get("repeat_password")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match")


class CreateCustomerForm(forms.Form):
    username = forms.CharField(label=FIELD_NAME['username'], max_length=50, required=True,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['username'],
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['username'], '50')
                               })
    phone = forms.CharField(label=FIELD_NAME['phone'], max_length=50, required=True,
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['phone'],
                                "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                    FIELD_NAME['phone'], '50')
                            })
    first_name = forms.CharField(label=FIELD_NAME['first_name'], max_length=150, required=True,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['first_name'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['first_name'], '150')
                                 })
    last_name = forms.CharField(label=FIELD_NAME['last_name'], max_length=150, required=True,
                                error_messages={
                                    'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['last_name'],
                                    "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                        FIELD_NAME['last_name'], '150')
                                })
    email = forms.CharField(label=FIELD_NAME['email'], max_length=250, required=False,
                            error_messages={
                                "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                    FIELD_NAME['email'], '250'),
                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['email']
                            })
    customer_code = forms.CharField(label=FIELD_NAME['customer_code'], max_length=50, required=False,
                                    error_messages={
                                        'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['customer_code'],
                                        "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                            FIELD_NAME['customer_code'], '50')
                                    })
    level = forms.IntegerField(label=FIELD_NAME['level'], max_value=6, min_value=0, required=False,
                               error_messages={
                                   'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['level'],
                                   "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['level'],
                                   'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                       FIELD_NAME['level'], '6'),
                                   "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['level']
                               })
    status = forms.IntegerField(label=FIELD_NAME['status'], required=False, max_value=20, min_value=0,
                                error_messages={
                                    "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['status'],
                                    'max_value': ERROR_MESSAGES['max_value']['message'] % (
                                        FIELD_NAME['status'], '20'),
                                    "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status']
                                })
    manager_id = forms.IntegerField(label=FIELD_NAME['seller'], required=False, min_value=1,
                                    error_messages={
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME['seller'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['seller']
                                    })
    password = forms.CharField(label=FIELD_NAME['password'], max_length=50, required=False,
                               error_messages={
                                   "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                       FIELD_NAME['password'], '50')
                               })
    repeat_password = forms.CharField(label=FIELD_NAME['repeat_password'], max_length=50, required=False,
                                      error_messages={
                                          "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                              FIELD_NAME['repeat_password'], '50')
                                      })
    price_quotation = forms.IntegerField(label=FIELD_NAME['price_quotation'], min_value=1, required=False,
                                         error_messages={
                                             "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                 'price_quotation'],
                                             "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                 'price_quotation']
                                         })
    address = forms.CharField(label=FIELD_NAME['address'], max_length=300, required=False,
                              error_messages={
                                  "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                      FIELD_NAME['address'], '300'),
                                  "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['address']
                              })
    birthday = forms.DateField(label='Ngày sinh', required=False, error_messages={
        "invalid": ERROR_MESSAGES['invalid']['message'] % 'Ngày sinh'
    })
    exchange_rate = forms.IntegerField(label=FIELD_NAME['exchange_rate'], min_value=0, required=False,
                                       error_messages={
                                           "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                               'exchange_rate'],
                                           "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                               'exchange_rate']
                                       })
    weight_fee = forms.IntegerField(label=FIELD_NAME['weight_fee'], min_value=0, required=False,
                                    error_messages={
                                        "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                            'weight_fee'],
                                        "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                            'weight_fee']
                                    })
    payment_handling_fee = forms.FloatField(label=FIELD_NAME['payment_handling_fee'], min_value=0, required=False,
                                            error_messages={
                                                "min_value": ERROR_MESSAGES['min_value']['message'] % FIELD_NAME[
                                                    'payment_handling_fee'],
                                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME[
                                                    'payment_handling_fee']
                                            })

    def clean(self):
        user_status = UserStatusCache().get()
        user_cache = UserCache().get()

        cleaned_data = super().clean()
        if cleaned_data.get("username"):
            if not validate_code(cleaned_data.get("username")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['username'])

        if cleaned_data.get("phone"):
            if not validate_phone(cleaned_data.get("phone")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['phone'])

        if cleaned_data.get("status"):
            if cleaned_data.get("status") not in user_status:
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status'])

        if cleaned_data.get("manager_id"):
            if cleaned_data.get("manager_id") not in user_cache:
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['seller'])

        if cleaned_data.get("customer_code"):
            if not validate_code(cleaned_data.get("customer_code")):
                raise ValidationError(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])

        password1 = cleaned_data.get("password")
        password2 = cleaned_data.get("repeat_password")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match")


class ProfileForm(forms.Form):
    first_name = forms.CharField(label=FIELD_NAME['first_name'], max_length=150, required=True,
                                 error_messages={
                                     'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['first_name'],
                                     "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                         FIELD_NAME['first_name'], '150')
                                 })
    last_name = forms.CharField(label=FIELD_NAME['last_name'], max_length=150, required=True,
                                error_messages={
                                    'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['last_name'],
                                    "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                        FIELD_NAME['last_name'], '150')
                                })
    phone = forms.CharField(label=FIELD_NAME['phone'], max_length=50, required=True,
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['phone'],
                                "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                    FIELD_NAME['phone'], '50')
                            })
    birthday = forms.DateField(label='Ngày sinh', required=True, error_messages={
        'required': ERROR_MESSAGES['required']['message'] % 'Ngày sinh',
        "invalid": ERROR_MESSAGES['invalid']['message'] % 'Ngày sinh'
    })
    # # Add 03.11.2025 - Update email can edit
    email = forms.CharField(label=FIELD_NAME['email'], max_length=250, required=False,
                            error_messages={
                                'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME['email'],
                                "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                    FIELD_NAME['email'], '250'),
                                "invalid": ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['email']
                            })


class UpdatePasswordForm(forms.Form):
    old_password = forms.CharField(label='Mật khẩu cũ', max_length=50, required=True,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % 'Mật khẩu cũ',
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           'Mật khẩu cũ', '50')
                                   })
    new_password = forms.CharField(label='Mật khẩu mới', max_length=50, required=True,
                                   error_messages={
                                       'required': ERROR_MESSAGES['required']['message'] % 'Mật khẩu mới',
                                       "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                           'Mật khẩu mới', '50')
                                   })
    repeat_password = forms.CharField(label=FIELD_NAME['repeat_password'], max_length=50, required=True,
                                      error_messages={
                                          'required': ERROR_MESSAGES['required']['message'] % FIELD_NAME[
                                              'repeat_password'],
                                          "max_length": ERROR_MESSAGES['max_length']['message'] % (
                                              FIELD_NAME['repeat_password'], '50')
                                      })

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("new_password")
        password2 = cleaned_data.get("repeat_password")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match")

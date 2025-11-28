import base64
from io import BytesIO
from barcode import Code128
from barcode.writer import SVGWriter

from django.template.defaulttags import register
from constants.constant import FIELD_NAME, BTN_FIELD_NAME, LABEL_FIELD_NAME
from constants.utility import permission_validator, gen_invoice_code, invoice_total_fee, convert_ngay_thang_nam


@register.filter
def full_resolver_match_name(current_resolver_match):
    return current_resolver_match.app_name + ':' + current_resolver_match.url_name


@register.filter
def resolver_match(current_resolver_match, url):
    current_url = current_resolver_match.app_name + ':' + current_resolver_match.url_name
    return 'active' if current_url == url else ''


@register.filter
def request_input_match(request, name):
    str_value = ''
    if request.method == "GET":
        if name in request.GET:
            str_value = request.GET[name]
    return str_value


@register.filter
def is_customer(request):
    if request and request.user and not request.user.is_staff:
        return True
    return False


@register.filter
def is_permission(request, current_url):
    if request and request.user:
        return permission_validator(request.user, current_url)

    return False


@register.filter
def is_privilege(request, privilege):
    if request and request.user:
        if request.user.privilege_id == int(privilege):
            return True
    return False


@register.simple_tag
def request_select_match(request, name, value):
    str_value = ''
    if request.method == "GET":
        if name in request.GET:
            if str(request.GET[name]) == str(value):
                str_value = 'selected'
    return str_value


@register.simple_tag
def request_datetime_match(request, name, default_value):
    str_value = default_value
    if request.method == "GET":
        if name in request.GET:
            str_value = request.GET[name]
    return str_value


@register.simple_tag
def ph_text_name(name, is_required=False):
    str_name = ''
    if name in FIELD_NAME:
        str_name = str(FIELD_NAME[name])

    if is_required:
        str_name += ' (*)'

    return str_name


@register.simple_tag
def ph_btn_name(name, key=1):
    str_name = ''
    if name in BTN_FIELD_NAME:
        str_name = str(BTN_FIELD_NAME[name][key])
    return str_name


@register.simple_tag
def ph_label_name(name, key=1):
    str_name = ''
    if name in LABEL_FIELD_NAME:
        str_name = str(LABEL_FIELD_NAME[name][key])
    return str_name


@register.simple_tag
def ph_item_from_dict(ph_dict, key, name=None):
    value = ''
    if key in ph_dict:
        value = ph_dict[key]
        if isinstance(ph_dict[key], dict):
            if name:
                if name in ph_dict[key]:
                    value = ph_dict[key][name]
                else:
                    value = ''
    return value


@register.simple_tag
def ph_barcode(value):
    if value:
        rv = BytesIO()
        Code128(value, writer=SVGWriter()).write(rv)
        return rv.getvalue().decode()
    return ''


@register.simple_tag
def fraction_filter(numerator, denominator):
    if numerator and denominator:
        return numerator / denominator
    else:
        return ''


@register.simple_tag
def multiplication_filter(numerator, denominator):
    if numerator and denominator:
        return numerator * denominator
    else:
        return ''


@register.simple_tag
def invoice_code_gen(num):
    return gen_invoice_code(num)


@register.simple_tag
def total_fee_filter(gross_weight, price_quotation):
    return invoice_total_fee(gross_weight, price_quotation)


@register.simple_tag
def Ngay_thang_nam(date):
    return convert_ngay_thang_nam(date)


@register.filter()
def to_int(value):
    return int(value)


@register.simple_tag
def subtract(value, value1):
    return value - value1


@register.filter
def intdot(value):
    try:
        value = int(value)
    except (ValueError, TypeError):
        return value
    return f"{value:,}".replace(",", ".")

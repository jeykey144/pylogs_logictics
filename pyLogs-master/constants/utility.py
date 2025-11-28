import re
from datetime import datetime
from django.db.models import Q
from django.template import Context, Template


def convert_serializer_errors(errors):
    msg = []

    for error in errors:
        if type(errors[error]) is dict:
            for err in errors[error]:
                if type(errors[error][err]) is dict:
                    for e in errors[error][err]:
                        if type(errors[error][err][e]) is dict:
                            for m in errors[error][err][e]:
                                msg.append(errors[error][err][e][m])
                        elif type(errors[error][err][e]) is list:
                            for m in errors[error][err][e]:
                                msg.append(m)
                        elif isinstance(errors[error][err][e], str):
                            msg.append(errors[error][err][e])
                elif isinstance(errors[error][err], list):
                    for e in errors[error][err]:
                        msg.append(e)
                elif isinstance(errors[error][err], str):
                    msg.append(errors[error][err])
        elif isinstance(errors[error], list):
            for err in errors[error]:
                msg.append(err)
        elif isinstance(errors[error], str):
            msg.append(errors[error])

    return "; ".join(msg)


def is_datetime_format(str, format=None):
    try:
        if not format:
            format = '%Y/%m/%d %H:%M:%S'
        datetime.strptime(str, format)
        return True
    except ValueError:
        return False


def convert_datetime(str, format=None):
    try:
        if not format:
            format = '%Y/%m/%d %H:%M:%S'
        return datetime.strptime(str, format)
    except ValueError:
        return None


def convert_datetime_to_string(__date_time, format_date='%Y/%m/%d %H:%M'):
    str_date_time = ''
    if __date_time and type(__date_time) is datetime:
        str_date_time = __date_time.strftime(format_date)
    else:
        str_date_time = datetime.now().strftime(format_date)
    return str_date_time


def convert_ngay_thang_nam(__date_time):
    return convert_datetime_to_string(__date_time, 'Ngày %d tháng %m năm %Y')


def get_item_from_dict(ph_dict, key, name=None):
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


def get_image_url(url):
    if url:
        return 'http://bill.phlogistics.vn/media/' + str(url)
    return ''


def convert_currency(money):
    if money:
        return "{:,}".format(money)

    return money


def validate_weight(value):
    if re.compile('^[0-9.]+$').match(value):
        return True
    return False


def validate_code(value):
    if re.compile('^[A-Za-z0-9]+$').match(value):
        return True
    return False


def validate_phone(value):
    if re.compile('^[0-9\\\,+\-/ ]+$').match(value):
        return True
    return False


def gen_tracking_code_vi(value):
    return '1' + str(value).rjust(8, '0') + 'VN'


def gen_tracking_code_og(value):
    return 'LPL' + str(value).rjust(10, '0')


def gen_invoice_code(value):
    return 'PX-1' + str(value).rjust(5, '0')


def gen_cash_in_refer_code(merchant_id, string=''):
    return 'CASH_IN_' + str(merchant_id) + '_' + string + '_' + str(convert_datetime_to_string(None, '%Y%m%d%H%M%S'))


def gen_cash_out_refer_code(merchant_id, string=''):
    return 'CASH_OUT_' + str(merchant_id) + '_' + string + '_' + str(convert_datetime_to_string(None, '%Y%m%d%H%M%S'))


def admin_request(user, query, privilege=[]):
    # nhân viên
    if user.is_staff:
        if user.privilege_id == 1:
            # admin
            return Q()

        if privilege and user.privilege_id in privilege:
            # quyền được xem hết
            return Q()
    return query


def permission_validator(user, current_url):
    # nhân viên
    if user.is_staff:
        if user and user.privilege_id:
            if user.privilege_id == 1:
                return True

            matchs = []
            if user.privilege_id == 3:
                # nv kho TQ
                matchs = [
                    #   'orders:create', 'orders:cont-create', 'orders:imported-cnwh', 'orders:update-cnwh',
                    # 'orders:imported-vnwh', 'orders:update-vnwh',
                    # 'orders:print', 'orders:bag-create', 'orders:delete',
                    # 'bags:list', 'bags:delete', 'bags:detail', 'bags:update', 'bags:print', 'bags:export',
                    # 'bags:updates',
                    'official_goods:imported-cnwh', 'official_goods:update-cnwh', 'official_goods:create-cnwh',
                    'official_goods:create', 'official_goods:list_cnwh',
                    'official_goods:delete', 'official_goods:cnwh_export', 'official_goods:exported-cnwh',
                    'official_goods:update-exported-cnwh', 'official_goods:loci', 'official_goods:print']
            elif user.privilege_id == 4:
                # Nv kho vn
                matchs = ['official_goods:imported-vnwh', 'official_goods:update-imported-vnwh',
                          'official_goods:to-deliver', 'official_goods:to-deliver-modal', 'invoice:official_goods_list',
                          'invoice:official_goods_invoice_delete', 'invoice:official_goods_get_modal',
                          'invoice:official_goods_update_modal', 'invoice:official_goods_detail',
                          'invoice:official_goods_order_delete', 'invoice:official_goods_order_add',
                          'invoice:official_goods_print', 'invoice:official_goods_export']
            elif user.privilege_id == 10:
                # NV chứng từ
                matchs = ['official_goods:list_cnwh', 'official_goods:get_cnwh_modal', 'official_goods:create',
                          'official_goods:update_cnwh_modal', 'official_goods:delete',
                          'official_goods:list_cnwh_update', 'official_goods:delete', 'official_goods:cnwh_export',
                          'official_goods:print', 'official_goods:list', 'official_goods:search',
                          'official_goods:export', 'official_goods:list']

    else:
        # khách hàng
        matchs = ['official_goods:create', 'official_goods:list', 'official_goods:export', 'official_goods:delete',
                  'official_goods:search', 'official_goods:search_list', 'official_goods:search_taobao',
                  'official_goods:get_cnwh_modal', 'official_goods:update_cnwh_modal']

    current_url = re.split(",", str(current_url))
    for item in current_url:
        if matchs and (item in matchs):
            return True

    return False


def is_already_exists(str):
    if re.search("^\(1062,", str):
        return True
    return False


def invoice_total_fee(gross_weight, price_quotation):
    if gross_weight and price_quotation:
        return round(gross_weight * price_quotation / 100000) * 100
    else:
        return 0


def extract_request_variables(request):
    page_size = request.POST.get("page_size", "letter")
    page_orientation = request.POST.get("page_orientation", "portrait")

    pagesize = f"{page_size} {page_orientation}"

    template = Template(request.POST.get("data", ""))
    data = template.render(Context({}))
    return {
        "pagesize": pagesize,
        "data": data,
        "page_orientation": page_orientation,
        "page_size": page_size,
        "example_number": request.POST.get("example_number", "1"),
        "border": request.POST.get("border", ""),
    }


def get_customercode_location(customercode):
    if re.compile('^PHSG').match(customercode) or re.compile('^DKSG').match(customercode):
        # HCM
        return 2
    else:
        # HN
        return 1


def parse_currency(value: str) -> int:
    """
    Chuyển chuỗi '1.234.567' -> 1234567 (int)
    """
    if not value:
        return 0
    return int(value.replace(".", "").replace(",", ""))

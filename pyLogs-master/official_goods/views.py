import re
import math
from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import JsonResponse, QueryDict
from django.shortcuts import render
from django.utils import timezone, dateformat
from datetime import timedelta, datetime
from django.views import View
from django.db.models import Q
from django.views.decorators.http import require_http_methods
from rest_framework.exceptions import APIException
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from constants.caches import UserByCustomerCodeCache, StatusCache, CustomerCache
from constants.constant import ERROR_MESSAGES, FIELD_NAME, MSG, DVT
from rest_framework import status
from django.template.loader import render_to_string
from constants.utility import convert_serializer_errors, validate_weight, admin_request, convert_datetime, \
    get_customercode_location, parse_currency, gen_tracking_code_og
from .models import OfficialGoodsModel, OfficalGoodsForm, SearchOfficalGoodsForm, OfficialGoodsHistoryModel, \
    UpdateByIdForm, ToDeliverForm, OfficialGoodsTrackingCodeModel
from orders.models import ImportedCNWHForm, UpdateCustomerCodeByIdForm
from invoice.models import OfficialGoodsInvoiceModel
from config.models import OfficialGoodsDeliveryModel, OfficialGoodsEntrustedModel, OfficialGoodsOversizedModel
from exportexcel.views import ExportExcel

UserModel = get_user_model()

# function lấy ra giá trị để export excel - Hàm export excel chung
def filter(request, type=1):
    updated_request = request.GET.copy()

    if 'from_date' in updated_request:
        updated_request.update({'from_date': convert_datetime(updated_request['from_date'])})
    else:
        if type == 4:
            # Lấy ngày đầu tháng hiện tại
            start_of_month = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

            # Trừ đi 90 ngày
            date_90_days_before = start_of_month - timedelta(days=90)

            updated_request.update({'from_date': convert_datetime(date_90_days_before.strftime('%Y/%m/01 00:00:00'))})
        else:
            updated_request.update({'from_date': convert_datetime(timezone.now().strftime('%Y/%m/01 00:00:00'))})

    if 'to_date' in updated_request:
        updated_request.update({'to_date': convert_datetime(updated_request['to_date'])})
    else:
        updated_request.update({'to_date': convert_datetime(timezone.now().strftime('%Y/%m/%d 23:59:59'))})

    if type == 2:
        # quản lý nhập kho TQ
        if 'status' not in updated_request or not updated_request['status']:
            updated_request.update({'status': '2,6,3,7'})
    elif type == 4:
        # quan lý xuất kho VN
        updated_request.update({'status': '4'})

    form = SearchOfficalGoodsForm(updated_request)
    if form.is_valid():
        if form.cleaned_data["customer_code"]:
            customer_code_query = Q(customer_code=str(form.cleaned_data["customer_code"]).strip().lower())
        else:
            customer_code_query = Q()

        if request.user.is_staff:
            query = Q()
        else:
            query = Q(merchant_id=request.user.id)

        if form.cleaned_data["status"]:
            if form.cleaned_data["status"] == '100':
                # Hàng không tên
                query = Q()
                status_query = Q(~Q(status=10))
                customer_code_query = Q(Q(customer_code__isnull=True) | Q(customer_code=''))
            else:
                status_list = re.split(",", str(form.cleaned_data["status"]))
                status_query = Q(status__in=[int(part) for part in status_list if part.isdigit()])
        else:
            # get all sẽ bỏ trạng thái đã huỷ
            status_query = Q(~Q(status=10))

        get_request = admin_request(request.user, query)

        if form.cleaned_data["tracking_code"]:
            tracking_code_query = Q(tracking_code=str(form.cleaned_data["tracking_code"]).strip().upper())
        else:
            tracking_code_query = Q()

        list_id_query = Q()
        if form.cleaned_data["list_id"]:
            list_id = re.split("\W+", form.cleaned_data["list_id"])
            if list_id:
                list_id_query = Q(id__in=list_id)

        # qs = OfficialGoodsModel.objects.filter(
        #     created_at__gte=form.cleaned_data["from_date"]).filter(
        #     created_at__lte=form.cleaned_data["to_date"]).filter(
        #     get_request & customer_code_query & status_query & tracking_code_query & list_id_query)
        # print(qs.query)
        return OfficialGoodsModel.objects.filter(
            created_at__gte=form.cleaned_data["from_date"]).filter(
            created_at__lte=form.cleaned_data["to_date"]).filter(
            get_request & customer_code_query & status_query & tracking_code_query & list_id_query)
    else:
        raise APIException(convert_serializer_errors(form.errors))


# Bưu kiện chính ngạch
class OfficialGoodsView(View):
    form_class = OfficalGoodsForm
    template_name = 'official_goods/create.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            item = None
            create_request = request.GET.copy()
            if 'id' in create_request:
                if request.user.is_staff:
                    query = Q()
                else:
                    query = Q(merchant_id=request.user.id)
                get_request = admin_request(request.user, query)
                item = OfficialGoodsModel.objects.filter(get_request).filter(id=create_request['id']).first()
            customercache = UserByCustomerCodeCache().get()
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message, 'customercache': customercache, 'item': item, 'dvt': DVT})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': int(round(float(create_request['gross_weight']), 3) * 1000)})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])

            if 'invoice_amount' in create_request and create_request['invoice_amount']:
                if validate_weight(create_request['invoice_amount']):
                    create_request.update({'invoice_amount': parse_currency(str(create_request['invoice_amount']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['invoice_amount'])
            else:
                create_request.update({'invoice_amount': 0})

            if 'vat' in create_request and create_request['vat']:
                if validate_weight(create_request['vat']):
                    if float(create_request['vat']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Thuế VAT', '50%'))

                    create_request.update({'vat': float(create_request['vat']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Thuế VAT')

            if 'import_tax' in create_request and create_request['import_tax']:
                if validate_weight(create_request['import_tax']):
                    if float(create_request['import_tax']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Thuế nhập khẩu', '50%'))

                    create_request.update({'import_tax': float(create_request['import_tax']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Thuế nhập khẩu')

            form = OfficalGoodsForm(create_request)
            if form.is_valid():
                # get file
                file_name = None
                file_path = None
                if request.FILES.get('file'):
                    uploaded_file = request.FILES['file']
                    file_name = uploaded_file.name
                    file_path = default_storage.save(f'uploads/{uploaded_file.name}', ContentFile(uploaded_file.read()))

                if request.user.is_staff:
                    # nhân viên tạo phải có customercode
                    user_id = request.user.id
                    customercache = UserByCustomerCodeCache().get()
                    merchant_id = None
                    if form.cleaned_data['customer_code']:
                        form.cleaned_data['customer_code'] = str(form.cleaned_data['customer_code']).strip().lower()
                        if customercache and form.cleaned_data['customer_code'] not in customercache:
                            raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])
                        merchant_id = customercache[form.cleaned_data['customer_code']].get('id')
                else:
                    # khách hàng
                    user_id = None
                    merchant_id = request.user.id
                    form.cleaned_data['customer_code'] = request.user.customer_code

                form.cleaned_data['tracking_code'] = str(form.cleaned_data['tracking_code']).strip().upper()
                with transaction.atomic():
                    tracking_id = OfficialGoodsTrackingCodeModel.objects.create()

                    self.data = OfficialGoodsModel.objects.create(
                        user_id=user_id, user_id_vn=None, merchant_id=merchant_id,
                        customer_code=form.cleaned_data['customer_code'],
                        tracking_code=form.cleaned_data['tracking_code'],
                        sub_tracking_code=form.cleaned_data['sub_tracking_code'],
                        sys_tracking_code=gen_tracking_code_og(tracking_id.id),
                        gross_weight=form.cleaned_data['gross_weight'], volume=form.cleaned_data['volume'],
                        to_address=form.cleaned_data['to_address'],
                        number_of_packages=form.cleaned_data['number_of_packages'],
                        product_name=form.cleaned_data['product_name'],
                        invoice_product_name=form.cleaned_data['invoice_product_name'],
                        description=form.cleaned_data['description'],
                        total_quantity=form.cleaned_data['total_quantity'],
                        hs_code=form.cleaned_data['hs_code'], status=1, invoice_id=None,
                        image_path=file_path,
                        image_name=file_name,
                        product_url=form.cleaned_data['product_url'],
                        size=form.cleaned_data['size'],
                        material=form.cleaned_data['material'],
                        voltage=form.cleaned_data['voltage'],
                        manufacturer=form.cleaned_data['manufacturer'],
                        total_item_quantity=form.cleaned_data['total_quantity'],
                        invoice_amount=form.cleaned_data['invoice_amount'],
                        item_unit=form.cleaned_data['item_unit'],
                        VAT=form.cleaned_data['vat'],
                        import_tax=form.cleaned_data['import_tax'],
                        created_at=timezone.now(),
                        datecreated=dateformat.format(timezone.now(), 'Ymd'))
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            if re.compile(r'Duplicate').search(str(e)):
                self.message = 'Mã bưu kiện đã tồn tại'

            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse(
            {'code': self.code, 'message': self.message, 'data': {**form.cleaned_data},
             'id': self.data.id})

    @require_http_methods(["GET"])
    def get_list(request, *args, **kwargs):
        try:
            template_name = 'official_goods/list.html'
            customercache = UserByCustomerCodeCache().get()
            status_cache = StatusCache().get()
            model = filter(request)
        except Exception as e:
            return render(request, template_name,
                          {'message': str(e), 'customercache': customercache, 'status_cache': status_cache})
        return render(request, template_name,
                      {'message': None, 'customercache': customercache, 'status_cache': status_cache,
                       'data': model.order_by('-id').all()})

    @require_http_methods(["GET"])
    def get_search_list(request, *args, **kwargs):
        try:
            template_name = 'official_goods/search_list.html'
            status_cache = StatusCache().get()
            model = filter(request)
        except Exception as e:
            return render(request, template_name,
                          {'message': str(e), 'status_cache': status_cache})
        return render(request, template_name,
                      {'message': None, 'status_cache': status_cache,
                       'data': model.order_by('-id').all()})

    @require_http_methods(["GET"])
    def get_export(request, *args, **kwargs):
        try:
            status_cache = StatusCache().get()
            model = filter(request)
            return ExportExcel().official_goods(model.values(), status_cache)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)

    @require_http_methods(["DELETE"])
    def orders_delete(request, pk):
        try:
            if pk:
                order_id = pk
            else:
                raise APIException('Bạn chưa chọn bưu kiện muốn xoá')

            if request.user.is_staff:
                query = Q()
                user_id = request.user.id
                merchant_id = None
                accept_status = [1, 2, 6]
            else:
                query = Q(merchant_id=request.user.id)
                user_id = None
                merchant_id = request.user.id
                accept_status = [1]
            get_request = admin_request(request.user, query)

            order = OfficialGoodsModel.objects.filter(id=order_id).filter(get_request).first()
            if order:
                if order.status not in accept_status:
                    raise APIException('Bưu kiện không thể huỷ')

                if order.status == 10:
                    raise APIException('Bưu kiện đã huỷ')

                with transaction.atomic():
                    OfficialGoodsModel.objects.filter(id=order_id).update(deleted_at=timezone.now(), status=10)
                    OfficialGoodsHistoryModel.objects.create(order_id=order_id, user_id=user_id,
                                                             merchant_id=merchant_id,
                                                             status=10, created_at=timezone.now())
            else:
                raise APIException('Bưu kiện không tồn tại')

        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def get_search(request, *args, **kwargs):
        try:
            order = None
            template_name = 'official_goods/search.html'
            status_cache = StatusCache().get()

            search_request = request.GET.copy()
            if 'tracking_code' in search_request:
                if request.user.is_staff:
                    query = Q()
                else:
                    query = Q(merchant_id=request.user.id)
                get_request = admin_request(request.user, query)
                order = OfficialGoodsModel.objects.filter(tracking_code=search_request['tracking_code']).filter(
                    get_request).first()
        except Exception as e:
            return render(request, template_name,
                          {'message': str(e), 'status_cache': status_cache})
        return render(request, template_name,
                      {'message': None, 'status_cache': status_cache, 'order': order})

    @require_http_methods(["GET"])
    def list_cnwh(request, *args, **kwargs):
        try:
            template_name = 'official_goods/list_cnwh.html'
            status_cache = StatusCache().get()
            customercache = UserByCustomerCodeCache().get()
            model = filter(request, 2)
            print(model)
        except Exception as e:
            return render(request, template_name,
                          {'message': str(e), 'status_cache': status_cache, 'customercache': customercache})
        return render(request, template_name,
                      {'message': None, 'status_cache': status_cache, 'customercache': customercache,
                       'data': model.order_by('-id').all()})

    @require_http_methods(["GET"])
    def cnwh_export(request, *args, **kwargs):
        try:
            status_cache = StatusCache().get()
            model = filter(request, 2)
            return ExportExcel().official_goods(model.values(), status_cache)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                            status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def get_cnwh_modal(request):
        try:
            order_id = None
            if 'order_id' in request.GET:
                order_id = int(request.GET['order_id'])

            if not order_id:
                raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')
            
            accept_order_status = [1, 2, 6]
            customercache = UserByCustomerCodeCache().get()
            order = OfficialGoodsModel.objects.filter(id=order_id).first()
            
            if order.status == 10:
                raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % order.tracking_code)

            if order.status not in accept_order_status:
                raise APIException(
                    'Kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % order.tracking_code)
            
            if not request.user.is_staff:
                # Không phải là nhân viên
                if request.user.id != order.merchant_id:
                    raise APIException(
                        'Kiện hàng: %s không tồn tại' % order.tracking_code)

                if order.status != 1:
                    raise APIException(
                        'Kiện hàng: %s không thể cập nhật khi đã chuyển trạng thái' % order.tracking_code)
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("official_goods/cnwh_modal.html", request=request,
                                                      context={'data': order, 'dvt': DVT,
                                                               'customercache': customercache})})

    @require_http_methods(["POST"])
    def update_cnwh_modal(request, *args, **kwargs):
        try:
            accept_order_status = [1, 2, 6]

            create_request = request.POST.copy()

            if 'VAT' in create_request and create_request['VAT']:
                if validate_weight(create_request['VAT']):
                    if float(create_request['VAT']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Thuế VAT', '50%'))

                    create_request.update({'VAT': float(create_request['VAT']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Thuế VAT')
            else:
                create_request.update({'VAT': 0})

            if 'import_tax' in create_request and create_request['import_tax']:
                if validate_weight(create_request['import_tax']):
                    if float(create_request['import_tax']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Thuế nhập khẩu', '50%'))

                    create_request.update({'import_tax': float(create_request['import_tax']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Thuế nhập khẩu')
            else:
                create_request.update({'import_tax': 0})

            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': int(round(float(create_request['gross_weight']), 3) * 1000)})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])

            form = UpdateByIdForm(create_request)
            if form.is_valid():
                id = form.cleaned_data['order_id']

                order = OfficialGoodsModel.objects.get(pk=id)
                if order:
                    if order.status == 10:
                        raise Exception('Bưu kiện đã bị huỷ')

                    if order.status not in accept_order_status:
                        raise APIException(
                            'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % order.tracking_code)

                    if not request.user.is_staff:
                        # Không phải là nhân viên
                        if request.user.id != order.merchant_id:
                            raise APIException(
                                'Kiện hàng: %s không tồn tại' % order.tracking_code)

                        if order.status != 1:
                            raise APIException(
                                'Kiện hàng: %s không thể cập nhật khi đã chuyển trạng thái' % order.tracking_code)

                    if form.cleaned_data['customer_code']:
                        customercache = UserByCustomerCodeCache().get()
                        if form.cleaned_data['customer_code'] in customercache:
                            order.customer_code = form.cleaned_data['customer_code']
                            order.merchant_id = customercache[form.cleaned_data['customer_code']].get('id')
                        else:
                            raise APIException(
                                'Mã khách hàng: %s không tồn tại, không thể cập nhật' % form.cleaned_data['customer_code'])

                    order.sub_tracking_code = form.cleaned_data['sub_tracking_code']
                    order.product_name = form.cleaned_data['product_name']
                    order.invoice_product_name = form.cleaned_data['invoice_product_name']
                    order.invoice_amount = form.cleaned_data['invoice_amount']
                    order.number_of_packages = form.cleaned_data['number_of_packages']
                    order.gross_weight = form.cleaned_data['gross_weight']
                    order.volume = form.cleaned_data['volume']
                    order.total_quantity = form.cleaned_data['total_quantity']
                    order.to_address = form.cleaned_data['to_address']
                    order.product_url = form.cleaned_data['product_url']
                    order.material = form.cleaned_data['material']
                    order.voltage = form.cleaned_data['voltage']
                    order.item_unit = form.cleaned_data['item_unit']
                    order.manufacturer = form.cleaned_data['manufacturer']
                    order.VAT = form.cleaned_data['VAT']
                    order.import_tax = form.cleaned_data['import_tax']
                    order.description = form.cleaned_data['description']
                    order.save()
                else:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % 'Mã bưu kiện')
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công', 'data': {**form.cleaned_data}})

    @require_http_methods(["GET"])
    def get_detail(request, pk=None):
        try:
            message = None
            1
        except Exception as e:
            message = str(e)
        return render(request, 'layouts/detail.html', {'message': message, 'pk': pk})

    @require_http_methods(["POST"])
    def post_detail(request, *args, **kwargs):
        try:
            order = None
            order_status = []
            code = 'success'
            message = None

            create_request = request.POST.copy()
            status_cache = StatusCache().get()
            form = ImportedCNWHForm(create_request)
            if form.is_valid():
                tracking_code = str(form.cleaned_data['tracking_code']).strip()
                order = OfficialGoodsModel.objects.filter(tracking_code=tracking_code).first()
                if not order:
                    raise Exception('Mã bưu kiện không tồn tại')

                order_status = OfficialGoodsHistoryModel.objects.filter(order_id=order.id).values()
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            code = 'error'
            message = str(e)

        return render(request, 'layouts/detail_content.html',
                      {'code': code, 'message': message, 'item': order, 'order_status': order_status,
                       'status_cache': status_cache})


class OfficialGoodsImportedCNWHView(View):
    template_name = 'official_goods/cnwh.html'
    code = 'success'
    message = None

    def get(self, request, *args, **kwargs):
        try:
            1
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = ImportedCNWHForm(create_request)
            if form.is_valid():
                tracking_code = str(form.cleaned_data['tracking_code']).strip()
                status_cache = StatusCache().get()
                order = OfficialGoodsModel.objects.filter(tracking_code=tracking_code).first()
                accept_order_status = [1, 2]

                if not order:
                    return JsonResponse({'code': 'not_exists',
                                         'message': ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME[
                                             'tracking_code']})

                order_data = {'id': order.id, 'status': order.status, 'tracking_code': order.tracking_code,
                              'description': order.description, 'gross_weight': order.gross_weight,
                              'volume': order.volume}
                order_data['status_name'] = ''
                if order_data['status'] in status_cache:
                    order_data['status_name'] = status_cache[order.status]['name']

                if order.status == 10:
                    return JsonResponse({'code': 'cancelled',
                                         'message': 'Bưu kiện đã huỷ, không thể cập nhật', 'data': order_data})

                if order.status not in accept_order_status:
                    raise Exception('Bưu kiện đang ở trạng thái ' + order_data['status_name'] + ', không thể cập nhật')
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': order_data})

    @require_http_methods(["POST"])
    def create_cnwh(request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            status_cache = StatusCache().get()
            form = ImportedCNWHForm(create_request)
            if form.is_valid():
                tracking_code = str(form.cleaned_data['tracking_code']).strip()
                order = OfficialGoodsModel.objects.filter(tracking_code=tracking_code).first()
                if order:
                    raise Exception('Mã bưu kiện đã tồn tại, không thể tạo mới')

                with transaction.atomic():
                    tracking_id = OfficialGoodsTrackingCodeModel.objects.create()

                    order = OfficialGoodsModel.objects.create(
                        user_id=request.user.id, user_id_vn=None, merchant_id=None,
                        customer_code=None,
                        tracking_code=form.cleaned_data['tracking_code'],
                        sys_tracking_code=gen_tracking_code_og(tracking_id.id),
                        gross_weight=1000, volume=1,
                        to_address='chưa khai thông tin',
                        number_of_packages=1,
                        product_name='chưa khai thông tin',
                        invoice_product_name='chưa khai thông tin',
                        description='chưa khai thông tin',
                        total_quantity=1,
                        hs_code=None, status=1, invoice_id=None,
                        image_path=None,
                        image_name=None,
                        product_url=None,
                        size=None,
                        material=None,
                        voltage=None,
                        manufacturer=None,
                        total_item_quantity=1,
                        invoice_amount=1000000,
                        item_unit=None,
                        VAT=0,
                        import_tax=0,
                        created_at=timezone.now(),
                        datecreated=dateformat.format(timezone.now(), 'Ymd'))

                    order_data = {'id': order.id, 'status': order.status, 'tracking_code': order.tracking_code,
                                  'description': order.description, 'gross_weight': order.gross_weight,
                                  'volume': order.volume}
                    order_data['status_name'] = ''
                    if order_data['status'] in status_cache:
                        order_data['status_name'] = status_cache[order.status]['name']
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công', 'data': order_data})

    @require_http_methods(["POST"])
    def status_update(request):
        try:
            list_id = None
            put = QueryDict(request.body)
            if 'data' in put:
                if put.get('data'):
                    list_id = re.split("\W+", put.get('data'))
            if not list_id:
                raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

            orders_history = []
            order_status = 6
            accept_order_status = [1, 2, 10]
            get_request = admin_request(request.user, Q(user_id=request.user.id), [3])
            orders = OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).values()
            if not orders:
                raise APIException('Không có dữ liệu')

            for item in orders:
                # if item.get('status') == 10:
                #     raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                orders_history.append(
                    OfficialGoodsHistoryModel(order_id=item.get('id'), merchant_id=0, user_id=request.user.id,
                                              status=order_status))
            with transaction.atomic():
                # OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).filter(~Q(status=10)).update(
                #     user_id=request.user.id, status=order_status, imported_cn_wh_at=timezone.now())
                OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).update(
                    user_id=request.user.id, status=order_status, imported_cn_wh_at=timezone.now())
                OfficialGoodsHistoryModel.objects.bulk_create(orders_history)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)


class OfficialGoodsExportedCNWHView(View):
    template_name = 'official_goods/export_cnwh.html'
    code = 'success'
    message = None

    def get(self, request, *args, **kwargs):
        try:
            1
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = ImportedCNWHForm(create_request)
            if form.is_valid():
                tracking_code = str(form.cleaned_data['tracking_code']).strip()
                status_cache = StatusCache().get()
                order = OfficialGoodsModel.objects.filter(tracking_code=tracking_code).first()
                accept_order_status = [2, 6]

                if not order:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['tracking_code'])

                if order.status == 10:
                    raise Exception('Bưu kiện đã huỷ, không thể cập nhật')

                order_data = {'id': order.id, 'status': order.status, 'tracking_code': order.tracking_code,
                              'description': order.description, 'gross_weight': order.gross_weight,
                              'volume': order.volume}
                order_data['status_name'] = ''
                if order_data['status'] in status_cache:
                    order_data['status_name'] = status_cache[order.status]['name']

                if order.status not in accept_order_status:
                    raise Exception('Bưu kiện đang ở trạng thái ' + order_data['status_name'] + ', không thể cập nhật')
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': order_data})

    @require_http_methods(["POST"])
    def status_update(request):
        try:
            list_id = None
            put = QueryDict(request.body)
            if 'data' in put:
                if put.get('data'):
                    list_id = re.split("\W+", put.get('data'))
            if not list_id:
                raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

            orders_history = []
            order_status = 7
            accept_order_status = [2, 6]
            get_request = admin_request(request.user, Q(user_id=request.user.id), [3])
            orders = OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).values()
            if not orders:
                raise APIException('Không có dữ liệu')

            for item in orders:
                if item.get('status') == 10:
                    raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                orders_history.append(
                    OfficialGoodsHistoryModel(order_id=item.get('id'), merchant_id=0, user_id=request.user.id,
                                              status=order_status))
            with transaction.atomic():
                OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).filter(~Q(status=10)).update(
                    user_id=request.user.id, status=order_status, exported_cn_wh_at=timezone.now())
                OfficialGoodsHistoryModel.objects.bulk_create(orders_history)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)


class OfficialGoodsImportedVNWHView(View):
    template_name = 'official_goods/import_vnwh.html'
    code = 'success'
    message = None

    def get(self, request, *args, **kwargs):
        try:
            1
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = ImportedCNWHForm(create_request)
            if form.is_valid():
                tracking_code = str(form.cleaned_data['tracking_code']).strip()
                status_cache = StatusCache().get()
                order = OfficialGoodsModel.objects.filter(tracking_code=tracking_code).first()
                accept_order_status = [3, 7]

                if not order:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['tracking_code'])

                if order.status == 10:
                    raise Exception('Bưu kiện đã huỷ, không thể cập nhật')

                order_data = {'id': order.id, 'status': order.status, 'tracking_code': order.tracking_code,
                              'description': order.description, 'gross_weight': order.gross_weight,
                              'volume': order.volume}
                order_data['status_name'] = ''
                if order_data['status'] in status_cache:
                    order_data['status_name'] = status_cache[order.status]['name']

                if order.status not in accept_order_status:
                    raise Exception('Bưu kiện đang ở trạng thái ' + order_data['status_name'] + ', không thể cập nhật')
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': order_data})

    @require_http_methods(["POST"])
    def status_update(request):
        try:
            list_id = None
            put = QueryDict(request.body)
            if 'data' in put:
                if put.get('data'):
                    list_id = re.split("\W+", put.get('data'))
            if not list_id:
                raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

            orders_history = []
            order_status = 4
            accept_order_status = [3, 7]
            get_request = admin_request(request.user, Q(user_id=request.user.id), [4])
            orders = OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).values()
            if not orders:
                raise APIException('Không có dữ liệu')

            for item in orders:
                if item.get('status') == 10:
                    raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                orders_history.append(
                    OfficialGoodsHistoryModel(order_id=item.get('id'), merchant_id=0, user_id=request.user.id,
                                              status=order_status))
            with transaction.atomic():
                OfficialGoodsModel.objects.filter(get_request).filter(id__in=list_id).filter(~Q(status=10)).update(
                    user_id_vn=request.user.id, status=order_status, imported_vn_wh_at=timezone.now())
                OfficialGoodsHistoryModel.objects.bulk_create(orders_history)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)


def get_delivery_freight(type, location, weight):
    delivery = (OfficialGoodsDeliveryModel.objects.filter(type=type)
                .filter(location=location).filter(min__lt=weight).filter(max__gte=weight).first())
    if delivery:
        return delivery.freight
    return 0


def get_oversized_freight(type, location, volume):
    volume_cm3 = volume * 1000000
    volume_freight = (OfficialGoodsOversizedModel.objects.filter(type=type)
                      .filter(location=location).filter(min__lt=volume_cm3).filter(max__gte=volume_cm3).first())
    if volume_freight:
        return volume_freight.freight
    return 0


def get_entrusted_freight(type, amount):
    amount_freight = (OfficialGoodsEntrustedModel.objects.filter(type=type)
                      .filter(min__lt=amount).filter(max__gte=amount).first())
    if amount_freight:
        return amount_freight.percent
    return 0


class OfficialGoodsToDeliverView(View):
    template_name = 'official_goods/to_deliver.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            status_cache = StatusCache().get()
            if 'customer_code' in request.GET:
                self.data = filter(request, 4).filter(Q(invoice_id=0) | Q(invoice_id__isnull=True)).all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers, 'order_status': status_cache})
        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'order_status': status_cache,
                       'data': self.data})

    @require_http_methods(["GET"])
    def get_modal(request):
        try:
            list_id = None
            resp = {
                'merchant_id': None,
                'customer_code': None,
                'to_address': '',
                'weight': 0,
                'volume': 0,
                'invoice_amount': 0,
                'delivery_freight': 0,
                'oversized_freight': 0,
                'entrusted_freight': 0,
                'vat': 0,
                'list_id': request.GET['list_id'],
                'import_tax': 0
            }
            if 'list_id' in request.GET:
                list_id = re.split("\W+", request.GET['list_id'])
            if not list_id:
                raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

            accept_order_status = [4]
            orders = OfficialGoodsModel.objects.filter(id__in=list_id).values()

            for item in orders:
                if item.get('status') == 10:
                    raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('invoice_id'):
                    raise APIException(
                        'Mã kiện hàng: %s đã thanh toán xuất kho, không thể cập nhật' % item.get('tracking_code'))

                if item.get('gross_weight'):
                    resp['weight'] += item.get('gross_weight')
                if item.get('volume'):
                    resp['volume'] += item.get('volume')
                if item.get('invoice_amount'):
                    resp['invoice_amount'] += item.get('invoice_amount') * item.get('total_quantity')

                if not resp['merchant_id']:
                    resp['merchant_id'] = item.get('merchant_id')
                if not resp['customer_code']:
                    resp['customer_code'] = item.get('customer_code')
                if not resp['to_address']:
                    resp['to_address'] = item.get('to_address')
                if not resp['vat'] and item.get('VAT'):
                    resp['vat'] = item.get('VAT')
                if not resp['import_tax'] and item.get('import_tax'):
                    resp['import_tax'] = item.get('import_tax')

            if resp['weight']:
                # đổi ra kg
                resp['gross_weight'] = float(resp['weight'] / 1000)

            # get type:
            type = 1
            if resp['weight'] >= 150000:
                weight_type = 2
                type = 2
            else:
                weight_type = 1

            if int(resp['volume'] * 10) >= 15:
                volume_type = 2
                type = 2
            else:
                volume_type = 1

            if resp['customer_code']:
                # get location
                location = get_customercode_location(resp['customer_code'])
            else:
                location = 1

            resp['delivery_freight'] = get_delivery_freight(weight_type, location, resp['weight'])
            resp['oversized_freight'] = get_oversized_freight(volume_type, location, resp['volume'])
            resp['entrusted_freight'] = get_entrusted_freight(type, resp['invoice_amount']) / 1000
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("official_goods/to_deliver_modal.html", request=request,
                                                      context={'data': resp, 'list_id': list_id})})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': int(round(float(create_request['gross_weight']), 3) * 1000)})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])

            if 'delivery_freight' in create_request and create_request['delivery_freight']:
                if validate_weight(create_request['delivery_freight']):
                    create_request.update({'delivery_freight': parse_currency(str(create_request['delivery_freight']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Đơn giá cân nặng')

            if 'oversized_freight' in create_request and create_request['oversized_freight']:
                if validate_weight(create_request['oversized_freight']):
                    create_request.update(
                        {'oversized_freight': parse_currency(str(create_request['oversized_freight']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Đơn giá thể tích')

            if 'invoice_amount' in create_request and create_request['invoice_amount']:
                if validate_weight(create_request['invoice_amount']):
                    create_request.update({'invoice_amount': parse_currency(str(create_request['invoice_amount']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Giá trị')

            if 'entrusted_freight' in create_request and create_request['entrusted_freight']:
                if validate_weight(create_request['entrusted_freight']):
                    if float(create_request['entrusted_freight']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Đơn giá phí uỷ thác', '50%'))

                    create_request.update({'entrusted_freight': float(create_request['entrusted_freight']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Đơn giá phí uỷ thác')

            if 'vat' in create_request and create_request['vat']:
                if validate_weight(create_request['vat']):
                    if float(create_request['vat']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Thuế VAT', '50%'))

                    create_request.update({'vat': float(create_request['vat']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Thuế VAT')

            if 'import_tax' in create_request and create_request['import_tax']:
                if validate_weight(create_request['import_tax']):
                    if float(create_request['import_tax']) > 50:
                        raise Exception(ERROR_MESSAGES['max_value']['message'] % ('Thuế nhập khẩu', '50%'))

                    create_request.update({'import_tax': float(create_request['import_tax']) / 100})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Thuế nhập khẩu')

            form = ToDeliverForm(create_request)
            if form.is_valid():
                list_id = re.split("\W+", form.cleaned_data['list_id'])
                if not list_id:
                    raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

                orders_history = []
                order_status = 5
                accept_order_status = [4]
                orders = OfficialGoodsModel.objects.filter(id__in=list_id).values()
                if not orders:
                    raise APIException('Bưu kiện không tồn tại')

                customer_code = None
                merchant_id = None
                for item in orders:
                    if item.get('status') == 10:
                        raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                    if item.get('status') not in accept_order_status:
                        raise APIException(
                            'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                    if item.get('invoice_id'):
                        raise APIException(
                            'Mã kiện hàng: %s đã thanh toán xuất kho, không thể cập nhật' % item.get('tracking_code'))

                    if not customer_code:
                        customer_code = item.get('customer_code')
                    if not merchant_id:
                        merchant_id = item.get('merchant_id')

                    orders_history.append(
                        OfficialGoodsHistoryModel(order_id=item.get('id'), user_id=request.user.id, merchant_id=0,
                                                  status=order_status))

                import_tax_freight = 0
                if form.cleaned_data['import_tax'] > 0:
                    import_tax_freight = math.ceil(
                        form.cleaned_data['import_tax'] * form.cleaned_data['invoice_amount'] / 100) * 100
                # invoice_amount = form.cleaned_data['invoice_amount'] + import_tax_freight
                invoice_amount = form.cleaned_data['invoice_amount']

                weight_freight = math.ceil(
                    form.cleaned_data['gross_weight'] * form.cleaned_data['delivery_freight'] / 100000) * 100
                oversized_freight = math.ceil(
                    form.cleaned_data['volume'] * form.cleaned_data['oversized_freight'] / 100) * 100
                entrusted_freight = math.ceil(
                    form.cleaned_data['invoice_amount'] * form.cleaned_data['entrusted_freight'] / 100) * 100
                vat_freight = math.ceil(form.cleaned_data['vat'] * invoice_amount / 100) * 100
                money_collect = entrusted_freight + vat_freight + import_tax_freight + (
                    oversized_freight if (oversized_freight > weight_freight) else weight_freight)

                with transaction.atomic():
                    invoice = OfficialGoodsInvoiceModel.objects.create(
                        user_id=request.user.id, merchant_id=merchant_id,
                        customer_code=customer_code, to_address=form.cleaned_data['to_address'],
                        gross_weight=form.cleaned_data['gross_weight'], volume=form.cleaned_data['volume'],
                        invoice_amount=form.cleaned_data['invoice_amount'],
                        weight_charge=form.cleaned_data['delivery_freight'],
                        oversized_charge=form.cleaned_data['oversized_freight'],
                        entrusted_charge=form.cleaned_data['entrusted_freight'] * 1000,
                        weight_freight=weight_freight, oversized_freight=oversized_freight,
                        entrusted_freight=entrusted_freight, payment_status=0,
                        VAT=form.cleaned_data['vat'],
                        import_tax=form.cleaned_data['import_tax'],
                        money_collect=money_collect)
                    OfficialGoodsModel.objects.filter(id__in=list_id).filter(
                        Q(invoice_id=0) | Q(invoice_id__isnull=True)).filter(~Q(status=10)).update(
                        invoice_id=invoice.id, status=order_status, exported_vn_wh_at=timezone.now())
                    OfficialGoodsHistoryModel.objects.bulk_create(orders_history)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': {**form.cleaned_data}})


class OfficialGoodsLOCIView(View):
    template_name = 'official_goods/loci.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            status_cache = StatusCache().get()
            model = filter(request)
            self.data = model.filter(Q(customer_code__isnull=True) | Q(customer_code='')).all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'order_status': status_cache})

        return render(request, self.template_name,
                      {'message': self.message, 'order_status': status_cache, 'data': self.data})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = UpdateCustomerCodeByIdForm(create_request)
            if form.is_valid():
                customercache = UserByCustomerCodeCache().get()

                id = form.cleaned_data['pk']
                customer_code = str(form.cleaned_data['customer_code']).strip().lower()

                if customercache and customer_code not in customercache:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])
                merchant_id = customercache[customer_code].get('id')

                order = OfficialGoodsModel.objects.get(pk=id)
                if order:
                    if order.status == 10:
                        raise Exception('Bưu kiện đã bị huỷ')

                    if order.customer_code:
                        raise Exception('Bưu kiện đã được gắn mã khách hàng')

                    order.customer_code = customer_code
                    order.merchant_id = merchant_id
                    order.save()
                else:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % 'Mã bưu kiện')
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': {**form.cleaned_data}})


class PrintView(View):
    def get(self, request, *args, **kwargs):
        try:
            order_id = None

            if 'id' in request.GET and request.GET.get("id"):
                order_id = re.split("\W+", request.GET["id"])
            if order_id:
                order_id_query = Q(id__in=order_id)
            else:
                raise Exception(ERROR_MESSAGES['not_exist']['message'] % 'Mã bưu kiện')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [3, 4, 10])
            orders = OfficialGoodsModel.objects.filter(get_request & order_id_query).values()
        except Exception as e:
            return render(request, 'official_goods/print.html', {'message': str(e)})

        return render(request, 'official_goods/print.html', {'message': None, 'orders': orders})

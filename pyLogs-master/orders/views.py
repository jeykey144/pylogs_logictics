import random
import re
import math
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Sum, Max
from django.http import JsonResponse, QueryDict
from django.shortcuts import render
from django.utils import timezone, dateformat
from django.views import View
from django.db.models import Q
from django.views.decorators.http import require_http_methods
from django.template.loader import render_to_string
from rest_framework import status
from rest_framework.exceptions import APIException
from constants.caches import WarehouseVNCache, CustomerCache, StatusCache, UserByCustomerCodeCache
from constants.constant import ERROR_MESSAGES, FIELD_NAME, MSG, TYPE_ORDER, TYPE_SERVICE, EDITABLE_TYPE_ORDER
from constants.utility import convert_serializer_errors, validate_weight, gen_tracking_code_vi, admin_request, \
    convert_datetime
from .models import OrderModel, OrderForm, TrackingCodeModel, OrderFeeModel, UpdateCustomerCodeForm, ImportedCNWHForm, \
    OrderHistoryModel, SearchOrderForm, UpdateCustomerCodeByIdForm, ToDeliverForm
from bags.models import BagModel
from warehouse.models import CustomerModel
from config.models import DeliveryModel
from invoice.models import InvoiceModel

UserModel = get_user_model()


# Bưu kiện TMDT
class OrderView(View):
    form_class = OrderForm
    template_name = 'orders/create.html'
    code = 'success'
    message = None
    data = None
    groupdata = None

    @require_http_methods(["GET"])
    def index(request):
        return render(request, 'index.html')

    def get(self, request, *args, **kwargs):
        try:
            customercache = UserByCustomerCodeCache().get()

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            # lấy tất cả trừ đơn đã huỷ
            self.data = OrderModel.objects.filter(get_request).filter(bag_id__isnull=True).filter(type_service=1,
                                                                                                  type_order=2).filter(
                datecreated=dateformat.format(timezone.now(), 'Ymd')).filter(~Q(status=10)).all()
            self.groupdata = OrderModel.objects.filter(get_request).filter(bag_id__isnull=True).filter(type_service=1,
                                                                                                       type_order=2).filter(
                ~Q(status=10)).filter(datecreated=dateformat.format(timezone.now(), 'Ymd')).aggregate(total=Count('id'),
                                                                                                      gross_weight=Sum(
                                                                                                          'gross_weight'))
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'groupdata': self.groupdata,
                       'customercache': customercache})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': round(float(create_request['gross_weight']), 3) * 1000})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])

            create_request['total_quantity'] = 1
            form = OrderForm(create_request)
            if form.is_valid():
                customercache = UserByCustomerCodeCache().get()
                merchant_id = None

                if form.cleaned_data['customer_code']:
                    form.cleaned_data['customer_code'] = str(form.cleaned_data['customer_code']).strip().lower()
                    if customercache and form.cleaned_data['customer_code'] not in customercache:
                        raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])
                    merchant_id = customercache[form.cleaned_data['customer_code']].get('id')

                if create_request['product_name_cn']:
                    product_name = create_request['product_name_cn'].split(" ")
                    if product_name and product_name[0] and product_name[0].isnumeric():
                        form.cleaned_data['total_quantity'] = int(product_name[0])

                total_quantity = form.cleaned_data['total_quantity']
                min_amount = total_quantity * 33000
                max_amount = total_quantity * 66000

                if min_amount < 50000:
                    min_amount = 50000
                elif min_amount > 990000:
                    min_amount = 50000

                if max_amount < 50000:
                    max_amount = min_amount + 100000
                elif max_amount > 990000:
                    max_amount = 990000

                total_amount = random.randint(min_amount, max_amount)

                form.cleaned_data['tracking_code'] = str(form.cleaned_data['tracking_code']).strip().upper()

                # fake customer
                id_ran = random.randint(1, 112917)
                customer = CustomerModel.objects.get(pk=id_ran)
                if not customer:
                    id_ran = 34343

                cleaned_data = {**form.cleaned_data}
                cleaned_data.pop('domestic_fee', None)

                # fake trackingcode vi
                with transaction.atomic():
                    tracking_id = TrackingCodeModel.objects.create()

                    self.data = OrderModel.objects.create(**cleaned_data, user_id=request.user.id,
                                                          tracking_code_vi=gen_tracking_code_vi(tracking_id.id),
                                                          customer_id=id_ran,
                                                          merchant_id=merchant_id, total_amount=total_amount,
                                                          status=2, type_service=1, type_order=2,
                                                          total_fee=0, invoice_id=0,
                                                          datecreated=dateformat.format(timezone.now(), 'Ymd'))
                    OrderFeeModel.objects.create(order_id=self.data.id, domestic_fee=form.cleaned_data['domestic_fee'])
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse(
            {'code': self.code, 'message': self.message, 'data': {**form.cleaned_data, 'total_amount': total_amount},
             'id': self.data.id})


# Bưu kiện xếp cont
class ContainerOrderView(View):
    form_class = OrderForm
    template_name = 'orders/cont_create.html'
    code = 'success'
    message = None
    data = None
    groupdata = None

    def get(self, request, *args, **kwargs):
        try:
            customercache = UserByCustomerCodeCache().get()
            get_request = admin_request(request.user, Q(user_id=request.user.id))

            self.data = OrderModel.objects.filter(get_request).filter(bag_id__isnull=True).filter(type_service=2,
                                                                                                  type_order=2).filter(
                datecreated=dateformat.format(timezone.now(), 'Ymd')).filter(~Q(status=10)).all()

            self.groupdata = OrderModel.objects.filter(get_request).filter(bag_id__isnull=True).filter(type_service=2,
                                                                                                       type_order=2).filter(
                ~Q(status=10)).filter(
                datecreated=dateformat.format(timezone.now(), 'Ymd')).aggregate(total=Count('id'),
                                                                                gross_weight=Sum('gross_weight')
                                                                                )
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'groupdata': self.groupdata,
                       'customercache': customercache})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': round(float(create_request['gross_weight']), 3) * 1000})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])

            customercache = UserByCustomerCodeCache().get()
            merchant_id = None
            create_request['total_quantity'] = 1
            form = OrderForm(create_request)
            if form.is_valid():
                if form.cleaned_data['customer_code']:
                    form.cleaned_data['customer_code'] = str(form.cleaned_data['customer_code']).strip().lower()
                    if customercache and form.cleaned_data['customer_code'] not in customercache:
                        raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])
                    merchant_id = customercache[form.cleaned_data['customer_code']].get('id')

                if create_request['product_name_cn']:
                    product_name = create_request['product_name_cn'].split(" ")
                    if product_name and product_name[0] and product_name[0].isnumeric():
                        form.cleaned_data['total_quantity'] = int(product_name[0])

                total_quantity = form.cleaned_data['total_quantity']
                min_amount = total_quantity * 33000
                max_amount = total_quantity * 66000

                if min_amount < 50000:
                    min_amount = 50000
                elif min_amount > 990000:
                    min_amount = 50000

                if max_amount < 50000:
                    max_amount = min_amount + 100000
                elif max_amount > 990000:
                    max_amount = 990000

                total_amount = random.randint(min_amount, max_amount)

                form.cleaned_data['tracking_code'] = str(form.cleaned_data['tracking_code']).strip().upper()

                # fake customer
                id_ran = random.randint(1, 112917)
                customer = CustomerModel.objects.get(pk=id_ran)
                if not customer:
                    id_ran = 34343

                cleaned_data = {**form.cleaned_data}
                cleaned_data.pop('domestic_fee', None)

                # fake trackingcode vi
                with transaction.atomic():
                    tracking_id = TrackingCodeModel.objects.create()
                    self.data = OrderModel.objects.create(**cleaned_data, user_id=request.user.id,
                                                          tracking_code_vi=gen_tracking_code_vi(tracking_id.id),
                                                          customer_id=id_ran, merchant_id=merchant_id,
                                                          total_amount=total_amount,
                                                          status=2, type_service=2, type_order=2,
                                                          total_fee=0, invoice_id=0,
                                                          datecreated=dateformat.format(timezone.now(), 'Ymd'))
                    OrderFeeModel.objects.create(order_id=self.data.id, domestic_fee=form.cleaned_data['domestic_fee'])
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse(
            {'code': self.code, 'message': self.message, 'data': {**form.cleaned_data, 'total_amount': total_amount},
             'id': self.data.id})


class OrderBagView(View):
    template_name = 'orders/bag_create.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            warehouse = WarehouseVNCache().get()
            customercache = UserByCustomerCodeCache().get()

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            self.data = OrderModel.objects.filter(get_request).filter(bag_id__isnull=True).filter(
                ~Q(status=10)).all()
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'warehouse': warehouse,
                       'customercache': customercache})

    @require_http_methods(["POST"])
    def orders_delete(request):
        try:
            if request.POST["data"]:
                list_id = re.split("\W+", request.POST["data"])
            else:
                raise APIException('Bạn chưa chọn bưu kiện muốn xoá')

            order_history = []
            get_request = admin_request(request.user, Q(user_id=request.user.id))
            orders = OrderModel.objects.filter(get_request).filter(id__in=list_id).values()

            if orders:
                for item in orders:
                    order_history.append(
                        OrderHistoryModel(order_id=item.get('id'), bag_id=0, user_id=request.user.id, status=10))

                with transaction.atomic():
                    OrderModel.objects.filter(get_request).filter(id__in=list_id).update(deleted_at=timezone.now(),
                                                                                         status=10)
                    OrderHistoryModel.objects.bulk_create(order_history)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)


class OrderUpdateCustomerView(View):
    template_name = 'orders/update_customer.html'
    code = 'success'
    message = None

    def get(self, request, *args, **kwargs):
        try:
            customercache = UserByCustomerCodeCache().get()
        except Exception as e:
            self.message = str(e)
        return render(request, self.template_name,
                      {'message': self.message, 'customercache': customercache})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = UpdateCustomerCodeForm(create_request)
            if form.is_valid():
                customercache = UserByCustomerCodeCache().get()
                tracking_code = str(form.cleaned_data['tracking_code']).strip()
                customer_code = str(form.cleaned_data['customer_code']).strip().lower()
                merchant_id = None

                if customercache and customer_code not in customercache:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])

                merchant_id = customercache[form.cleaned_data['customer_code']].get('id')

                order = OrderModel.objects.filter(tracking_code=tracking_code).first()
                if order:
                    if order.status == 10:
                        raise Exception('Bưu kiện đã bị huỷ')

                    if order.customer_code:
                        raise Exception('Bưu kiện đã được gắn mã khách hàng')

                    OrderModel.objects.filter(tracking_code=tracking_code).update(customer_code=customer_code,
                                                                                  merchant_id=merchant_id)
                else:
                    bag = BagModel.objects.filter(bag_code=tracking_code).first()
                    if bag:
                        if bag.status == 4:
                            raise Exception('Bao hàng đã bị huỷ')

                        if bag.customer_code:
                            raise Exception('Bao hàng đã được gắn mã khách hàng')

                        BagModel.objects.filter(bag_code=tracking_code).update(customer_code=customer_code,
                                                                               merchant_id=merchant_id)
                    else:
                        raise Exception(ERROR_MESSAGES['not_exist']['message'] % 'Mã bưu kiện hoặc mã bao hàng')
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': {**form.cleaned_data}})


class OrderImportedCNWHView(View):
    template_name = 'orders/cnwh.html'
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
                order = OrderModel.objects.filter(tracking_code=tracking_code).first()
                accept_order_status = [1, 2]

                if not order:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['tracking_code'])

                if order.status == 10:
                    raise Exception('Bưu kiện đã huỷ, không thể cập nhật')

                order_data = {'id': order.id, 'status': order.status, 'tracking_code': order.tracking_code,
                              'description': order.description}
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
            order_status = 6
            accept_order_status = [1, 2]
            get_request = admin_request(request.user, Q(user_id=request.user.id))
            orders = OrderModel.objects.filter(get_request).filter(id__in=list_id).values()
            for item in orders:
                if item.get('status') == 10:
                    raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                orders_history.append(
                    OrderHistoryModel(order_id=item.get('id'), bag_id=0, user_id=request.user.id, status=order_status))

            with transaction.atomic():
                OrderModel.objects.filter(get_request).filter(id__in=list_id).filter(~Q(status=10)).update(
                    status=order_status, imported_cn_wh_at=timezone.now())
                OrderHistoryModel.objects.bulk_create(orders_history)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)


class OrderImportedVNWHView(View):
    template_name = 'orders/vnwh.html'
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
                order = OrderModel.objects.filter(tracking_code=tracking_code).first()
                accept_order_status = [3, 7]

                if not order:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['tracking_code'])

                if order.status == 10:
                    raise Exception('Bưu kiện đã huỷ, không thể cập nhật')

                order_data = {'id': order.id, 'status': order.status, 'tracking_code': order.tracking_code,
                              'description': order.description}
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
            orders = OrderModel.objects.filter(id__in=list_id).values()
            for item in orders:
                if item.get('status') == 10:
                    raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                orders_history.append(
                    OrderHistoryModel(order_id=item.get('id'), bag_id=0, user_id=request.user.id, status=order_status))

            with transaction.atomic():
                OrderModel.objects.filter(id__in=list_id).filter(~Q(status=10)).update(user_id_vn=request.user.id,
                                                                                       status=order_status,
                                                                                       imported_vn_wh_at=timezone.now())
                OrderHistoryModel.objects.bulk_create(orders_history)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)


class PrintView(View):
    def get(self, request, *args, **kwargs):
        try:
            bag_id = None
            order_id = None

            if 'bag_id' in request.GET and request.GET.get("bag_id"):
                bag_id = re.split("\W+", request.GET["bag_id"])
            if bag_id:
                bag_id_query = Q(bag_id__in=bag_id)
            else:
                bag_id_query = Q()

            if 'id' in request.GET and request.GET.get("id"):
                order_id = re.split("\W+", request.GET["id"])
            if order_id:
                order_id_query = Q(id__in=order_id)
            else:
                order_id_query = Q()

            list_customer = []
            list_bag = []
            customers = {}
            bags = {}

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            orders = OrderModel.objects.filter(get_request & bag_id_query & order_id_query).values()
            for item in orders:
                list_customer.append(item.get('customer_id'))
                if item.get('bag_id'):
                    list_bag.append(item.get('bag_id'))

            if list_customer:
                listdata = CustomerModel.objects.filter(id__in=list_customer).values()
                for item in listdata:
                    customers[item.get('id')] = item

            if list_bag:
                listdata = BagModel.objects.filter(id__in=list_bag).values()
                for item in listdata:
                    bags[item.get('id')] = item.get('bag_code')
        except Exception as e:
            return render(request, 'orders/print.html', {'message': str(e)})

        return render(request, 'orders/print.html',
                      {'message': None, 'orders': orders, 'customers': customers, 'bags': bags})


def order_filter(request, type=1):
    updated_request = request.GET.copy()

    if 'from_date' in updated_request:
        updated_request.update({'from_date': convert_datetime(updated_request['from_date'])})
    else:
        updated_request.update({'from_date': convert_datetime(timezone.now().strftime('%Y/%m/01 00:00:00'))})

    if 'to_date' in updated_request:
        updated_request.update({'to_date': convert_datetime(updated_request['to_date'])})
    else:
        updated_request.update({'to_date': convert_datetime(timezone.now().strftime('%Y/%m/%d 23:59:59'))})

    form = SearchOrderForm(updated_request)
    if form.is_valid():
        get_request = admin_request(request.user, Q(user_id=request.user.id))

        if form.cleaned_data["tracking_code"]:
            tracking_code_query = Q(tracking_code=str(form.cleaned_data["tracking_code"]).strip().upper())
        else:
            tracking_code_query = Q()

        if form.cleaned_data["tracking_code_vi"]:
            tracking_code_vi_query = Q(tracking_code_vi=str(form.cleaned_data["tracking_code_vi"]).strip().upper())
        else:
            tracking_code_vi_query = Q()

        if form.cleaned_data["customer_code"]:
            customer_code_query = Q(customer_code=str(form.cleaned_data["customer_code"]).strip().lower())
        else:
            customer_code_query = Q()

        if form.cleaned_data["bag_code"]:
            bag_code_query = Q(bag_code=str(form.cleaned_data["bag_code"]).strip().upper())
        else:
            bag_code_query = Q()

        if form.cleaned_data["status"]:
            status_query = Q(status=int(form.cleaned_data["status"]))
        else:
            # loại bỏ trạng thái huỷ
            status_query = Q(~Q(status=10))

        if form.cleaned_data["type_order"]:
            type_order_query = Q(type_order=int(form.cleaned_data["type_order"]))
        else:
            # loại bỏ trạng thái huỷ
            type_order_query = Q()

        if type == 1:
            # query theo time
            return OrderModel.objects.filter(
                created_at__gte=form.cleaned_data["from_date"]).filter(
                created_at__lte=form.cleaned_data["to_date"]).filter(
                get_request & tracking_code_query & tracking_code_vi_query & customer_code_query & bag_code_query
                & status_query & type_order_query)
        else:
            # query không theo thời gian, ko theo người tạo
            return OrderModel.objects.filter(
                tracking_code_query & tracking_code_vi_query & customer_code_query & bag_code_query
                & status_query & type_order_query)
    else:
        raise APIException(convert_serializer_errors(form.errors))


# Create your views here.
class OrderListView(View):
    template_name = 'orders/list.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            status_cache = StatusCache().get()
            model = order_filter(request)
            self.data = model.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'order_status': status_cache, 'type_order': TYPE_ORDER,
                           'type_service': TYPE_SERVICE})

        return render(request, self.template_name,
                      {'message': self.message, 'order_status': status_cache, 'type_order': TYPE_ORDER,
                       'type_service': TYPE_SERVICE, 'data': self.data})


class OrderLOCIView(View):
    template_name = 'orders/loci.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            status_cache = StatusCache().get()
            model = order_filter(request)
            self.data = model.filter(Q(customer_code__isnull=True) | Q(customer_code='')).all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'order_status': status_cache, 'type_order': TYPE_ORDER,
                           'type_service': TYPE_SERVICE})

        return render(request, self.template_name,
                      {'message': self.message, 'order_status': status_cache, 'type_order': TYPE_ORDER,
                       'type_service': TYPE_SERVICE, 'data': self.data})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = UpdateCustomerCodeByIdForm(create_request)
            if form.is_valid():
                customercache = UserByCustomerCodeCache().get()

                id = form.cleaned_data['pk']
                customer_code = str(form.cleaned_data['customer_code']).strip().lower()
                merchant_id = None

                if customercache and customer_code not in customercache:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])
                merchant_id = customercache[customer_code].get('id')

                order = OrderModel.objects.get(pk=id)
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


class OrderToDeliverView(View):
    template_name = 'orders/to_deliver.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            status_cache = StatusCache().get()
            if 'type_order' in request.GET and 'customer_code' in request.GET:
                model = order_filter(request, 0)
                self.data = model.filter(status=4).filter(invoice_id=0).all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers, 'editable_type_order': EDITABLE_TYPE_ORDER,
                           'type_order': TYPE_ORDER, 'order_status': status_cache})

        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'editable_type_order': EDITABLE_TYPE_ORDER,
                       'type_order': TYPE_ORDER, 'order_status': status_cache, 'data': self.data})

    @require_http_methods(["GET"])
    def get_modal(request):
        try:
            list_id = None
            resp = {
                'merchant_id': None,
                'customer_id': None,
                'wh_id': None,
                'to_name': '',
                'to_phone': '',
                'to_address': '',
                'weight': None,
                'type_order': None,
                'type_service': None,
                'price_quotation': 0,
                'gross_weight': 0,
                'list_id': request.GET['list_id']
            }
            if 'list_id' in request.GET:
                list_id = re.split("\W+", request.GET['list_id'])
            if not list_id:
                raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

            accept_order_status = [4]
            orders = OrderModel.objects.filter(id__in=list_id).values()

            for item in orders:
                if item.get('status') == 10:
                    raise APIException('Mã kiện hàng: %s đã bị huỷ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))

                if item.get('invoice_id'):
                    raise APIException(
                        'Mã kiện hàng: %s đã thanh toán xuất kho, không thể cập nhật' % item.get('tracking_code'))

                resp['gross_weight'] += item.get('gross_weight')

                if not resp['merchant_id']:
                    resp['merchant_id'] = item.get('merchant_id')
                if not resp['weight']:
                    resp['weight'] = item.get('gross_weight')
                if not resp['customer_id']:
                    resp['customer_id'] = item.get('customer_id')
                if not resp['wh_id']:
                    resp['wh_id'] = item.get('wh_id')
                if not resp['type_order']:
                    resp['type_order'] = item.get('type_order')
                if not resp['type_service']:
                    resp['type_service'] = item.get('type_service')

            if resp['gross_weight']:
                # đổi ra kg
                resp['gross_weight'] = resp['gross_weight'] / 1000

            # get price_quotation
            if resp['merchant_id']:
                # lấy theo cấu hình tài khoản
                user = UserModel.objects.filter(id=resp['merchant_id']).first()
                if user and user.price_quotation:
                    resp['price_quotation'] = user.price_quotation

            # nếu ko có cấu hình theo tài khoản - lấy mức giá cao nhất
            if not resp['price_quotation']:
                if resp['wh_id'] and resp['type_order'] and resp['type_service']:
                    delivery_config = (DeliveryModel.objects.filter(to_wh=resp['wh_id'])
                                       .filter(type_order=resp['type_order'])
                                       .filter(type_service=resp['type_service']).aggregate(Max('fee')))
                    if delivery_config:
                        resp['price_quotation'] = delivery_config.get('fee__max')

            # get customer info
            if resp['customer_id']:
                customer = CustomerModel.objects.get(pk=resp['customer_id'])
                if customer:
                    resp['to_name'] = customer.to_name
                    resp['to_phone'] = customer.to_phone
                    resp['to_address'] = str(customer.to_address) + ', ' + str(
                        customer.to_district) + ', ' + str(customer.to_province)
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("orders/to_deliver_modal.html", request=request,
                                                      context={'data': resp, 'list_id': list_id})})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': round(float(create_request['gross_weight']), 3) * 1000})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])

            form = ToDeliverForm(create_request)
            if form.is_valid():
                list_id = re.split("\W+", form.cleaned_data['list_id'])
                if not list_id:
                    raise APIException('Bạn chưa chọn kiện hàng muốn cập nhật')

                orders_history = []
                order_status = 5
                accept_order_status = [4]
                orders = OrderModel.objects.filter(id__in=list_id).values()
                if not orders:
                    raise APIException('Bưu kiện không tồn tại')

                customer_code = None
                merchant_id = None
                type_order = None
                wh_id = None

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
                    if not type_order:
                        type_order = item.get('type_order')
                    if not wh_id:
                        wh_id = item.get('wh_id')

                    orders_history.append(
                        OrderHistoryModel(order_id=item.get('id'), bag_id=0, user_id=request.user.id,
                                          status=order_status))

                money_collect = math.ceil(
                    form.cleaned_data['gross_weight'] * form.cleaned_data['price_quotation'] / 100000) * 100
                with transaction.atomic():
                    invoice = InvoiceModel.objects.create(user_id=request.user.id, merchant_id=merchant_id,
                                                          customer_code=customer_code, type_order=type_order,
                                                          to_name=form.cleaned_data['to_name'],
                                                          to_phone=form.cleaned_data['to_phone'],
                                                          to_address=form.cleaned_data['to_address'],
                                                          gross_weight=form.cleaned_data['gross_weight'],
                                                          price_quotation=form.cleaned_data['price_quotation'],
                                                          payment_status=0, wh_id=wh_id,
                                                          money_collect=money_collect)
                    OrderModel.objects.filter(id__in=list_id).filter(invoice_id=0).filter(~Q(status=10)).update(
                        invoice_id=invoice.id, status=order_status, exported_vn_wh_at=timezone.now())
                    OrderHistoryModel.objects.bulk_create(orders_history)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message, 'data': {**form.cleaned_data}})

import re
from django.db import transaction
from django.shortcuts import render
from django.db.models import Q
from django.views import View
from django.views.decorators.http import require_http_methods
from constants.caches import WarehouseVNCache, BagStatusCache, UserCache, UserByCustomerCodeCache
from django.utils import timezone, dateformat
from django.http import JsonResponse, QueryDict
from rest_framework import status
from rest_framework.exceptions import APIException

from exportexcel.views import ExportExcel

from .models import BagModel, BagForm, SearchBagForm
from orders.models import OrderModel, OrderHistoryModel
from warehouse.models import CustomerModel
from constants.constant import CONFIG, ERROR_MESSAGES, FIELD_NAME, MSG
from constants.utility import convert_serializer_errors, convert_datetime, admin_request


def filter(request):
    updated_request = request.GET.copy()

    if 'from_date' in updated_request:
        updated_request.update({'from_date': convert_datetime(updated_request['from_date'])})
    else:
        updated_request.update({'from_date': convert_datetime(timezone.now().strftime('%Y/%m/01 00:00:00'))})

    if 'to_date' in updated_request:
        updated_request.update({'to_date': convert_datetime(updated_request['to_date'])})
    else:
        updated_request.update({'to_date': convert_datetime(timezone.now().strftime('%Y/%m/%d 23:59:59'))})

    form = SearchBagForm(updated_request)
    if form.is_valid():
        get_request = admin_request(request.user, Q(user_id=request.user.id))

        if form.cleaned_data["bag_code"]:
            bag_code_query = Q(bag_code=str(form.cleaned_data["bag_code"]).strip().upper())
        else:
            bag_code_query = Q()

        if form.cleaned_data["status"]:
            status_query = Q(status=int(form.cleaned_data["status"]))
        else:
            # get all sẽ bỏ trạng thái đã huỷ
            status_query = Q(~Q(status=4))

        tracking_code_query = Q()
        if form.cleaned_data["tracking_code"]:
            tracking_code = str(form.cleaned_data["tracking_code"]).strip().upper()
            list_bag_id = []
            orders = (OrderModel.objects.filter(bag_id__isnull=False).filter(~Q(status=10)).filter(
                tracking_code=tracking_code).values())
            for item in orders:
                list_bag_id.append(item.get('bag_id'))

            if list_bag_id:
                tracking_code_query = Q(id__in=list_bag_id)
            else:
                # Không có dữ liệu
                raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['tracking_code'])

        return BagModel.objects.filter(
            created_at__gte=form.cleaned_data["from_date"]).filter(
            created_at__lte=form.cleaned_data["to_date"]).filter(
            get_request & bag_code_query & status_query & tracking_code_query)
    else:
        raise APIException(convert_serializer_errors(form.errors))


# Create your views here.
class BagView(View):
    form_class = BagForm
    template_name = 'bags/list.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            bag_status = BagStatusCache().get()
            model = filter(request)
            self.data = model.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'bag_status': bag_status})

        return render(request, self.template_name,
                      {'message': self.message, 'bag_status': bag_status, 'data': self.data})

    def post(self, request, *args, **kwargs):
        try:
            list_id = None
            if request.POST["list_id"]:
                list_id = re.split("\W+", request.POST["list_id"])
            else:
                raise Exception('Bạn chưa chọn bưu kiện muốn xoá')

            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                create_request.update({'gross_weight': round(float(create_request['gross_weight']), 3) * 1000})
            form = BagForm(create_request)
            if form.is_valid():
                customercache = UserByCustomerCodeCache().get()
                merchant_id = None
                if form.cleaned_data['customer_code']:
                    form.cleaned_data['customer_code'] = str(form.cleaned_data['customer_code']).strip().lower()
                    if customercache and form.cleaned_data['customer_code'] not in customercache:
                        raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['customer_code'])
                    merchant_id = customercache[form.cleaned_data['customer_code']].get('id')

                # check order nào trạng thái đã huỷ hoặc đã đóng bao chưa
                orders = OrderModel.objects.filter(id__in=list_id).filter(
                    Q(status=10) | Q(bag_id__isnull=False)).first()
                if orders:
                    raise Exception(
                        'Danh sách bưu kiện lựa chọn có bưu kiện đã đóng túi hoặc đã xoá, vui lòng F5 và thử lại')

                with transaction.atomic():
                    form.cleaned_data['bag_code'] = str(form.cleaned_data['bag_code']).strip().upper()
                    bag = BagModel.objects.create(**form.cleaned_data, user_id=request.user.id,
                                                  status=1, merchant_id=merchant_id,
                                                  datecreated=dateformat.format(timezone.now(), 'Ymd'))
                    OrderModel.objects.filter(id__in=list_id).filter(bag_id__isnull=True).filter(~Q(status=10)).update(
                        bag_id=bag.id, bag_code=form.cleaned_data['bag_code'], wh_id=form.cleaned_data['wh_id'])
            else:
                self.code = 'error'
                self.message = convert_serializer_errors(form.errors)
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
        return JsonResponse({'code': self.code, 'message': self.message})

    @require_http_methods(["DELETE"])
    def bag_delete(request, pk):
        try:
            if not pk:
                raise APIException('Bạn chưa chọn bao hàng muốn xoá')

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            bag = BagModel.objects.filter(get_request).filter(~Q(status=4)).filter(id=pk).first()
            if not bag:
                raise APIException('Bao hàng không tồn tại hoặc đã xoá')

            with transaction.atomic():
                BagModel.objects.filter(get_request).filter(~Q(status=4)).filter(id=pk).update(
                    deleted_at=timezone.now(), status=4)
                OrderModel.objects.filter(bag_id=pk).update(bag_id=None, bag_code=None, wh_id=None)
                OrderHistoryModel.objects.create(order_id=0, bag_id=pk, user_id=request.user.id, status=4)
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
    def bag_detail(request, *args, **kwargs):
        try:
            warehouse = WarehouseVNCache().get()
            usercache = UserCache().get()
            statuscache = BagStatusCache().get()

            if 'id' in request.GET and request.GET.get("id"):
                bag_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa chọn bao hàng')

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            bag = BagModel.objects.filter(get_request).filter(id=bag_id).first()
            if not bag:
                raise Exception('Bao hàng không tồn tại')

            # lấy danh sách bưu kiện khác trạng thái huỷ
            orders = OrderModel.objects.filter(bag_id=bag.id).filter(~Q(status=10)).all()
        except Exception as e:
            return render(request, 'bags/detail.html', {'message': str(e)})

        return render(request, 'bags/detail.html',
                      {'message': None, 'bag': bag, 'orders': orders, 'warehouse': warehouse,
                       'usercache': usercache, 'statuscache': statuscache})

    @require_http_methods(["POST"])
    def bag_update(request):
        try:
            if request.POST["bag_id"]:
                bag_id = request.POST["bag_id"]
            else:
                raise APIException('Bạn chưa chọn bao hàng')

            if request.POST["wh_id"]:
                wh_id = int(request.POST["wh_id"])
            else:
                raise APIException('Bạn chưa chọn kho hàng')

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            bag = BagModel.objects.filter(get_request).filter(~Q(status=4)).filter(id=bag_id).first()
            if not bag:
                raise APIException('Bao hàng không tồn tại hoặc đã xoá')

            with transaction.atomic():
                BagModel.objects.filter(id=bag_id).update(wh_id=wh_id)
                OrderModel.objects.filter(bag_id=bag_id).update(wh_id=wh_id)
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': MSG['500']['message']},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["PUT"])
    def status_update(request, bag_status):
        try:
            if not bag_status:
                raise APIException('Bạn chưa chọn trạng thái muốn cập nhật')

            if int(bag_status) == 2:
                # trạng thái xuất kho TQ
                accept_bag_status = [1]  # mới tạo - đang ở kho TQ
                accept_order_status = [2]  # Đã nhập kho TQ
                order_status = 3

                dataupdate = {'status': order_status, 'exported_cn_wh_at': timezone.now()}
                bagupdate = {'status': bag_status, 'exported_cn_wh_at': timezone.now()}
            elif int(bag_status) == 3:
                # Nhập kho VN
                accept_bag_status = [2]  # Đã xuất kho TQ
                accept_order_status = [3, 7]  # Đã xuất kho TQ
                order_status = 4

                dataupdate = {'status': order_status, 'imported_vn_wh_at': timezone.now()}
                bagupdate = {'status': bag_status, 'imported_vn_wh_at': timezone.now()}
            else:
                raise APIException(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['status'])

            list_id = None
            put = QueryDict(request.body)
            if 'data' in put:
                if put.get('data'):
                    list_id = re.split("\W+", put.get('data'))
            if not list_id:
                raise APIException('Bạn chưa chọn bao hàng muốn cập nhật')

            bag_history = []
            get_request = admin_request(request.user, Q(user_id=request.user.id))
            bags = BagModel.objects.filter(get_request).filter(id__in=list_id).values()
            for item in bags:
                if item.get('status') == 4:
                    raise APIException('Mã bao hàng: %s đã bị xoá, không thể cập nhật' % item.get('bag_code'))

                if item.get('status') not in accept_bag_status:
                    raise APIException(
                        'Mã bao hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('bag_code'))

                bag_history.append(
                    OrderHistoryModel(order_id=0, bag_id=item.get('id'), user_id=request.user.id, status=bag_status))

            orders = OrderModel.objects.filter(get_request).filter(bag_id__in=list_id).filter(~Q(status=10)).values()
            for item in orders:
                if item.get('status') not in accept_order_status:
                    raise APIException(
                        'Kiện hàng: %s trong Mã bao hàng: %s trạng thái không hợp lệ, không thể cập nhật' % (
                            item.get('tracking_code'), item.get('bag_code')))

                bag_history.append(
                    OrderHistoryModel(order_id=item.get('id'), bag_id=0, user_id=request.user.id, status=order_status))

            with transaction.atomic():
                BagModel.objects.filter(get_request).filter(id__in=list_id).filter(~Q(status=4)).update(**bagupdate)
                OrderModel.objects.filter(get_request).filter(bag_id__in=list_id).filter(~Q(status=10)).update(
                    **dataupdate)
                OrderHistoryModel.objects.bulk_create(bag_history)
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
            if 'bag_id' in request.GET and request.GET.get("bag_id"):
                bag_id = re.split("\W+", request.GET["bag_id"])

            if not bag_id:
                raise Exception('Bạn chưa chọn bao hàng cần in.')

            get_request = admin_request(request.user, Q(user_id=request.user.id))
            bags = BagModel.objects.filter(get_request).filter(id__in=bag_id).all()
        except Exception as e:
            return render(request, 'bags/print.html', {'message': str(e)})

        return render(request, 'bags/print.html',
                      {'message': None, 'bags': bags})


class ExportView(View):
    def get(self, request, *args, **kwargs):
        try:
            bags = {}
            orders = []
            customers = {}
            model = filter(request)
            data = model.values()

            if data:
                bag_id_list = []
                for item in data:
                    bags[item.get('id')] = item
                    bag_id_list.append(item.get('id'))

                if bag_id_list:
                    get_request = admin_request(request.user, Q(user_id=request.user.id))
                    orders = OrderModel.objects.filter(get_request).filter(~Q(status=10)).filter(
                        bag_id__in=bag_id_list).values()
                    if orders:
                        customer_id_list = []
                        for item in orders:
                            customer_id_list.append(item.get('customer_id'))
                        if customer_id_list:
                            for item in CustomerModel.objects.filter(id__in=customer_id_list).values():
                                customers[item.get('id')] = item
            return ExportExcel().bags(orders, bags, customers)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)

        return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                            status=status.HTTP_200_OK)

from django.views import View
from django.db import transaction
from django.db.models import Q, F
from django.utils import timezone
from rest_framework.exceptions import APIException
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from .models import (ConfigModel, ConfigForm, WarehouseForm, WarehouseCreateForm, DeliveryModel, TallyFeeForm,
                     SearchDeliveryForm, DeliveryCreateForm, PurchaseFeeModel, TallyFeeModel, PayOnBehalfFeeModel,
                     BankModel, BankCreateForm, SearchForm, CashInModel, CashOutModel, BalanceModel, TransactionModel,
                     PayOnBehalfFeeForm)
from warehouse.models import WareHouseModel
from constants.utility import convert_serializer_errors, convert_datetime
from constants.caches import WarehouseCache, WarehouseVNCache, WarehouseCNCache, BankCache, CustomerCache, UserCache
from django.http import JsonResponse
from django.template.loader import render_to_string
from constants.constant import (ERROR_MESSAGES, FIELD_NAME, EDITABLE_STATUS_DATA, STATUS_DATA,
                                TYPE_ORDER, TYPE_SERVICE, EDITABLE_TYPE_ORDER, EDITABLE_TYPE_SERVICE,
                                TALLY_FEE_TYPE, EDITABLE_TALLY_FEE_TYPE, CASH_STATUS,
                                EDITABLE_CASH_STATUS, PAYMENT_METHOD)
from exportexcel.views import ExportExcel


# Create your views here.
class ConfigView(View):
    template_name = 'config/index.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            data = {}
            config = ConfigModel.objects.values()
            for item in config:
                data[item.get('code')] = item
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})

        return render(request, self.template_name,
                      {'message': self.message, 'config': data})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = ConfigForm(create_request)
            if form.is_valid():
                if form.cleaned_data['name'] in ['commission', 'insurance']:
                    if form.cleaned_data['value'] > 100:
                        raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['value'])

                ConfigModel.objects.filter(code=form.cleaned_data['name']).update(value=form.cleaned_data['value'])
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})


class WarehouseView(View):
    template_name = 'config/warehouse.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            cn_data = []
            vn_data = []
            status_data = STATUS_DATA
            editable_status = EDITABLE_STATUS_DATA

            config = WareHouseModel.objects.values()
            for item in config:
                if item.get('type') == 1:
                    vn_data.append(item)
                else:
                    cn_data.append(item)
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})

        return render(request, self.template_name,
                      {'message': self.message, 'cn_warehouse': cn_data, 'vn_warehouse': vn_data,
                       'status_data': status_data, 'editable_status': editable_status})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}

                WareHouseModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)

                # Clear cache
                WarehouseCache().destroy()
                WarehouseVNCache().destroy()
                WarehouseCNCache().destroy()
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})


class WarehouseCreateView(View):
    code = 'success'
    message = None
    data = None

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseCreateForm(create_request)
            if form.is_valid():
                WareHouseModel.objects.create(**form.cleaned_data, status=1)

                # Clear cache
                WarehouseCache().destroy()
                WarehouseVNCache().destroy()
                WarehouseCNCache().destroy()
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})


class DeliveryView(View):
    template_name = 'config/delivery.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            warehouse = WarehouseCache().get()
            warehousevn = WarehouseVNCache().get()
            warehousecn = WarehouseCNCache().get()

            updated_request = request.GET.copy()
            form = SearchDeliveryForm(updated_request)
            if form.is_valid():
                if form.cleaned_data["from_wh"]:
                    from_wh_query = Q(from_wh=int(form.cleaned_data["from_wh"]))
                else:
                    from_wh_query = Q()

                if form.cleaned_data["to_wh"]:
                    to_wh_query = Q(to_wh=int(form.cleaned_data["to_wh"]))
                else:
                    to_wh_query = Q()

                if form.cleaned_data["type_order"]:
                    type_order_query = Q(type_order=int(form.cleaned_data["type_order"]))
                else:
                    type_order_query = Q()

                if form.cleaned_data["type_service"]:
                    type_service_query = Q(type_service=int(form.cleaned_data["type_service"]))
                else:
                    type_service_query = Q()

                deliveries = DeliveryModel.objects.filter(
                    from_wh_query & to_wh_query & type_order_query & type_service_query).all()
            else:
                raise APIException(convert_serializer_errors(form.errors))

        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})

        return render(request, self.template_name,
                      {'message': self.message, 'deliveries': deliveries, 'type_order': TYPE_ORDER,
                       'editable_type_order': EDITABLE_TYPE_ORDER, 'type_service': TYPE_SERVICE,
                       'editable_type_service': EDITABLE_TYPE_SERVICE, 'warehouse': warehouse,
                       'warehousevn': warehousevn, 'warehousecn': warehousecn})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = DeliveryCreateForm(create_request)
            if form.is_valid():
                delivery = (DeliveryModel.objects.filter(from_wh=form.cleaned_data['from_wh'])
                            .filter(to_wh=form.cleaned_data['to_wh'])
                            .filter(type_order=form.cleaned_data['type_order'])
                            .filter(type_service=form.cleaned_data['type_service'])
                            .filter(from_weight=form.cleaned_data['from_weight']))
                if delivery.exists():
                    raise Exception('Cấu hình phí vận chuyển đã tồn tại')

                DeliveryModel.objects.create(**form.cleaned_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})

    @require_http_methods(["POST"])
    def update(request):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}

                DeliveryModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["DELETE"])
    def delete(request, pk):
        try:
            if not pk:
                raise APIException(ERROR_MESSAGES['required']['message'] % FIELD_NAME['ID'])

            DeliveryModel.objects.filter(id=pk).delete()
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})
        else:
            return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["GET"])
    def get_delivery_modal(request):
        try:
            warehousevn = WarehouseVNCache().get()
            warehousecn = WarehouseCNCache().get()

        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("config/delivery_modal.html", request=request,
                                                      context={'warehousevn': warehousevn, 'warehousecn': warehousecn,
                                                               'editable_type_order': EDITABLE_TYPE_ORDER,
                                                               'editable_type_service': EDITABLE_TYPE_SERVICE})})


class PurchaseFeeView(View):
    template_name = 'config/purchase_fee.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            data = PurchaseFeeModel.objects.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})

        return render(request, self.template_name,
                      {'message': self.message, 'data': data})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}

                PurchaseFeeModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})


class TallyFeeView(View):
    template_name = 'config/tally_fee.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            data = TallyFeeModel.objects.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})

        return render(request, self.template_name,
                      {'message': self.message, 'data': data, 'tally_fee_type': TALLY_FEE_TYPE,
                       'editable_tally_fee_type': EDITABLE_TALLY_FEE_TYPE})

    @require_http_methods(["POST"])
    def edit(request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}
                TallyFeeModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["DELETE"])
    def delete(request, pk):
        try:
            if not pk:
                raise APIException(ERROR_MESSAGES['required']['message'] % FIELD_NAME['ID'])

            TallyFeeModel.objects.filter(id=pk).delete()
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})
        else:
            return JsonResponse({'code': 'success', 'message': 'Thành công'})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = TallyFeeForm(create_request)
            if form.is_valid():
                TallyFeeModel.objects.create(**form.cleaned_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})


class PayOnBehalfFeeView(View):
    template_name = 'config/pay_on_behalf_fee.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            data = PayOnBehalfFeeModel.objects.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})

        return render(request, self.template_name,
                      {'message': self.message, 'data': data})

    @require_http_methods(["POST"])
    def edit(request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}
                PayOnBehalfFeeModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["DELETE"])
    def delete(request, pk):
        try:
            if not pk:
                raise APIException(ERROR_MESSAGES['required']['message'] % FIELD_NAME['ID'])

            PayOnBehalfFeeModel.objects.filter(id=pk).delete()
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})
        else:
            return JsonResponse({'code': 'success', 'message': 'Thành công'})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = PayOnBehalfFeeForm(create_request)
            if form.is_valid():
                PayOnBehalfFeeModel.objects.create(**form.cleaned_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})


class BankView(View):
    template_name = 'config/bank.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            banks = BankModel.objects.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'editable_status': EDITABLE_STATUS_DATA,
                           'status_data': STATUS_DATA})

        return render(request, self.template_name,
                      {'message': self.message, 'banks': banks, 'editable_status': EDITABLE_STATUS_DATA,
                       'status_data': STATUS_DATA})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = BankCreateForm(create_request)
            if form.is_valid():
                BankModel.objects.create(**form.cleaned_data, status=1)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        return JsonResponse({'code': self.code, 'message': self.message})

    @require_http_methods(["POST"])
    def update(request):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}

                BankModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
                BankCache().destroy()
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["DELETE"])
    def delete(request, pk):
        try:
            if not pk:
                raise APIException(ERROR_MESSAGES['required']['message'] % FIELD_NAME['ID'])

            BankModel.objects.filter(id=pk).delete()
            BankCache().destroy()
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})
        else:
            return JsonResponse({'code': 'success', 'message': 'Thành công'})


def filter(request, model):
    updated_request = request.GET.copy()

    if 'from_date' in updated_request:
        updated_request.update({'from_date': convert_datetime(updated_request['from_date'])})
    else:
        updated_request.update({'from_date': convert_datetime(timezone.now().strftime('%Y/%m/01 00:00:00'))})

    if 'to_date' in updated_request:
        updated_request.update({'to_date': convert_datetime(updated_request['to_date'])})
    else:
        updated_request.update({'to_date': convert_datetime(timezone.now().strftime('%Y/%m/%d 23:59:59'))})

    form = SearchForm(updated_request)
    if form.is_valid():
        if form.cleaned_data["merchant_id"]:
            merchant_id_query = Q(merchant_id=form.cleaned_data["merchant_id"])
        else:
            merchant_id_query = Q()

        if form.cleaned_data["bank_id"]:
            bank_id_query = Q(bank_id=form.cleaned_data["bank_id"])
        else:
            bank_id_query = Q()

        if form.cleaned_data["payment_method"]:
            payment_method_query = Q(payment_method=form.cleaned_data["payment_method"])
        else:
            payment_method_query = Q()

        if form.cleaned_data["status"] or form.cleaned_data["status"] == 0:
            status_query = Q(status=int(form.cleaned_data["status"]))
        else:
            # get all sẽ bỏ trạng thái đã huỷ
            status_query = Q(~Q(status=2))

        if form.cleaned_data["refer_code"]:
            refer_code_query = Q(refer_code__contains=str(form.cleaned_data["refer_code"]).strip().upper())
        else:
            refer_code_query = Q()

        return model.filter(
            created_at__gte=form.cleaned_data["from_date"]).filter(
            created_at__lte=form.cleaned_data["to_date"]).filter(
            merchant_id_query & status_query & refer_code_query & bank_id_query & payment_method_query)
    else:
        raise Exception(convert_serializer_errors(form.errors))


class CashInView(View):
    template_name = 'config/cash_in.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            users = UserCache().get()
            banks = BankCache().get()

            model = filter(request, CashInModel.objects)
            self.data = model.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'cash_status': CASH_STATUS, 'payment_method': PAYMENT_METHOD,
                           'editable_cash_status': EDITABLE_CASH_STATUS, 'customers': customers, 'users': users,
                           'banks': banks})

        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'cash_status': CASH_STATUS,
                       'editable_cash_status': EDITABLE_CASH_STATUS, 'payment_method': PAYMENT_METHOD,
                       'customers': customers, 'users': users, 'banks': banks})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}

                cash_in = CashInModel.objects.filter(pk=form.cleaned_data['pk']).first()
                if not cash_in:
                    raise Exception('Mã nạp tiền không tồn tại')

                if cash_in.status != 0:
                    raise Exception('Mã nạp tiền đã duyệt hoặc đã huỷ, không thể cập nhật')

                # check nạp tiền
                with transaction.atomic():
                    if form.cleaned_data['name'] == 'status':
                        update_data['user_id'] = request.user.id
                        update_data['accepted_at'] = timezone.now()
                        if form.cleaned_data['value'] == '1':
                            BalanceModel.objects.filter(user_id=1).update(amount=F('amount') - cash_in.amount)
                            BalanceModel.objects.filter(user_id=cash_in.merchant_id).update(
                                amount=F('amount') + cash_in.amount)
                            TransactionModel.objects.create(type=1, user_id=request.user.id,
                                                            merchant_id=cash_in.merchant_id,
                                                            payment_method=cash_in.payment_method, cash_id=cash_in.id,
                                                            refer_code=cash_in.refer_code, amount=cash_in.amount,
                                                            description=cash_in.description,
                                                            )
                    CashInModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["GET"])
    def print(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn mã nạp tiền')

            cash_in = CashInModel.objects.filter(pk=pk).first()
            if not cash_in:
                raise Exception('Mã nạp tiền không tồn tại')
        except Exception as e:
            return render(request, 'config/cash_in_print.html', {'message': str(e)})

        return render(request, 'config/cash_in_print.html',
                      {'message': None, 'cash_in': cash_in})

    @require_http_methods(["GET"])
    def export(request, *args, **kwargs):
        try:
            model = filter(request, CashInModel.objects)
            data = model.values()
            return ExportExcel().cash_in(data)
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})
        return JsonResponse({'code': 'success', 'message': 'Thành công'})


class CashOutView(View):
    template_name = 'config/cash_out.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            users = UserCache().get()

            model = filter(request, CashOutModel.objects)
            self.data = model.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'cash_status': CASH_STATUS, 'payment_method': PAYMENT_METHOD,
                           'editable_cash_status': EDITABLE_CASH_STATUS, 'customers': customers, 'users': users})

        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'cash_status': CASH_STATUS,
                       'editable_cash_status': EDITABLE_CASH_STATUS, 'payment_method': PAYMENT_METHOD,
                       'customers': customers, 'users': users})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            form = WarehouseForm(create_request)
            if form.is_valid():
                update_data = {form.cleaned_data['name']: form.cleaned_data['value']}

                cash_out = CashOutModel.objects.filter(pk=form.cleaned_data['pk']).first()
                if not cash_out:
                    raise Exception('Mã rút tiền không tồn tại')

                if cash_out.status != 0:
                    raise Exception('Mã rút tiền đã duyệt hoặc đã huỷ, không thể cập nhật')

                # check nạp tiền
                with transaction.atomic():
                    if form.cleaned_data['name'] == 'status':
                        update_data['user_id'] = request.user.id
                        update_data['accepted_at'] = timezone.now()
                        if form.cleaned_data['value'] == '1':
                            BalanceModel.objects.filter(user_id=1).update(amount=F('amount') + cash_out.amount)
                            BalanceModel.objects.filter(user_id=cash_out.merchant_id).update(
                                amount=F('amount') - cash_out.amount)
                            TransactionModel.objects.create(type=2, user_id=request.user.id,
                                                            merchant_id=cash_out.merchant_id,
                                                            payment_method=cash_out.payment_method, cash_id=cash_out.id,
                                                            refer_code=cash_out.refer_code, amount=cash_out.amount,
                                                            description=cash_out.description
                                                            )
                    CashOutModel.objects.filter(id=form.cleaned_data['pk']).update(**update_data)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công'})

    @require_http_methods(["GET"])
    def print(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn mã rút tiền')

            cash_out = CashOutModel.objects.filter(id=pk).first()
            if not cash_out:
                raise Exception('Mã rút tiền không tồn tại')
        except Exception as e:
            return render(request, 'config/cash_out_print.html', {'message': str(e)})

        return render(request, 'config/cash_out_print.html',
                      {'message': None, 'cash_out': cash_out})

    @require_http_methods(["GET"])
    def export(request, *args, **kwargs):
        try:
            model = filter(request, CashOutModel.objects)
            data = model.values()
            return ExportExcel().cash_out(data)
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})
        return JsonResponse({'code': 'success', 'message': 'Thành công'})

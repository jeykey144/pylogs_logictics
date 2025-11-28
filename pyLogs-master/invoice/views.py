import math
from django.shortcuts import render
from django.db.models import Q, F
from django.views import View
from django.template.loader import render_to_string
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from rest_framework import status
from .models import InvoiceModel, SearchInvoiceForm, UpdateInvoiceForm, AddOrderForm, UpdatePaymentForm, \
    OfficialGoodsInvoiceModel, UpdateOfficialGoodsInvoiceForm
from constants.caches import CustomerCache, UserCache, StatusCache
from orders.models import OrderModel, OrderHistoryModel
from official_goods.models import OfficialGoodsModel, OfficialGoodsHistoryModel
from config.models import TransactionModel, CashInModel, BalanceModel
from constants.utility import convert_serializer_errors, convert_datetime, admin_request, validate_weight, \
    gen_invoice_code, gen_cash_in_refer_code, parse_currency
from constants.constant import ERROR_MESSAGES, FIELD_NAME, PAYMENT_STATUS, TYPE_ORDER, MSG, PAYMENT_METHOD
from exportexcel.views import ExportExcel


def filter(request, model=InvoiceModel):
    updated_request = request.GET.copy()

    if 'from_date' in updated_request:
        updated_request.update({'from_date': convert_datetime(updated_request['from_date'])})
    else:
        updated_request.update({'from_date': convert_datetime(timezone.now().strftime('%Y/%m/01 00:00:00'))})

    if 'to_date' in updated_request:
        updated_request.update({'to_date': convert_datetime(updated_request['to_date'])})
    else:
        updated_request.update({'to_date': convert_datetime(timezone.now().strftime('%Y/%m/%d 23:59:59'))})

    form = SearchInvoiceForm(updated_request)
    if form.is_valid():
        get_request = admin_request(request.user, Q(user_id=request.user.id), [6])

        if form.cleaned_data["customer_code"]:
            customer_code_query = Q(customer_code=str(form.cleaned_data["customer_code"]).strip().lower())
        else:
            customer_code_query = Q()

        if form.cleaned_data["payment_status"]:
            payment_status_query = Q(payment_status=int(form.cleaned_data["payment_status"]))
        else:
            # get all sẽ bỏ trạng thái đã huỷ
            payment_status_query = Q(~Q(payment_status=5))

        tracking_code_query = Q()
        if form.cleaned_data["tracking_code"]:
            tracking_code = str(form.cleaned_data["tracking_code"]).strip().upper()
            list_invoice_id = []
            orders = (OrderModel.objects.filter(invoice_id__isnull=False).filter(~Q(status=10)).filter(
                tracking_code=tracking_code).values())
            for item in orders:
                list_invoice_id.append(item.get('invoice_id'))

            if list_invoice_id:
                tracking_code_query = Q(id__in=list_invoice_id)
            else:
                # Không có dữ liệu
                raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['tracking_code'])

        return model.objects.filter(
            created_at__gte=form.cleaned_data["from_date"]).filter(
            created_at__lte=form.cleaned_data["to_date"]).filter(
            get_request & customer_code_query & payment_status_query & tracking_code_query)
    else:
        raise Exception(convert_serializer_errors(form.errors))


# Create your views here.
class InvoiceView(View):
    form_class = SearchInvoiceForm
    template_name = 'invoice/list.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            users = UserCache().get()
            customers = CustomerCache().get()
            model = filter(request)
            self.data = model.all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'payment_status': PAYMENT_STATUS, 'customers': customers,
                           'users': users})

        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'payment_status': PAYMENT_STATUS,
                       'customers': customers, 'users': users})

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': round(float(create_request['gross_weight']), 3) * 1000})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])
            form = UpdateInvoiceForm(create_request)
            if form.is_valid():
                get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
                invoice = InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=form.cleaned_data['invoice_id']).first()
                if not invoice:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['invoice_code'])

                if invoice.payment_status != 0:
                    raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

                money_collect = math.ceil(
                    form.cleaned_data['gross_weight'] * form.cleaned_data['price_quotation'] / 100000) * 100
                (InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=form.cleaned_data['invoice_id']).filter(payment_status=0)
                 .update(gross_weight=form.cleaned_data['gross_weight'],
                         price_quotation=form.cleaned_data['price_quotation'],
                         money_collect=money_collect,
                         last_update_user=request.user.id))
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse(
                {'code': MSG['200']['code'], 'message': MSG['200']['message']},
                status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def detail(request, *args, **kwargs):
        try:
            if 'id' in request.GET and request.GET.get("id"):
                invoice_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            statuscache = StatusCache().get()
            usercache = UserCache().get()

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            # lấy danh sách bưu kiện khác trạng thái khác huỷ
            orders = OrderModel.objects.filter(invoice_id=invoice_id).filter(~Q(status=10)).all()
        except Exception as e:
            return render(request, 'invoice/detail.html', {'message': str(e)})

        return render(request, 'invoice/detail.html',
                      {'message': None, 'invoice': invoice, 'orders': orders, 'type_order': TYPE_ORDER,
                       'payment_status': PAYMENT_STATUS, 'statuscache': statuscache, 'usercache': usercache})

    @require_http_methods(["DELETE"])
    def invoice_delete(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            order_status = 4
            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                id=pk).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            if invoice.payment_status != 0:
                raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

            with transaction.atomic():
                InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(id=pk).update(
                    payment_status=5,
                    last_update_user=request.user.id,
                    deleted_at=timezone.now())
                OrderModel.objects.filter(invoice_id=pk).update(invoice_id=0, status=order_status)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["DELETE"])
    def order_delete(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn bưu kiện muốn xoá')

            if 'invoice_id' in request.GET and request.GET.get("invoice_id"):
                invoice_id = request.GET.get("invoice_id")
            else:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = InvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            if invoice.payment_status != 0:
                raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

            order = OrderModel.objects.filter(id=pk).first()
            if not order:
                raise Exception('Bưu kiện không tồn tại')

            gross_weight = invoice.gross_weight - order.gross_weight
            if gross_weight < 0:
                gross_weight = 0
            money_collect = math.ceil(gross_weight * invoice.price_quotation / 100000) * 100

            order_status = 4
            with (transaction.atomic()):
                InvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(id=invoice_id).update(
                    money_collect=money_collect, gross_weight=gross_weight, last_update_user=request.user.id)
                OrderModel.objects.filter(id=pk).update(invoice_id=0, status=order_status)
                OrderHistoryModel.objects.create(order_id=pk, bag_id=0, user_id=request.user.id, status=order_status)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["POST"])
    def order_add(request):
        try:
            create_request = request.POST.copy()
            form = AddOrderForm(create_request)
            if form.is_valid():
                tracking_code = form.cleaned_data['tracking_code']
                invoice_id = form.cleaned_data['invoice_id']

                accept_order_status = [4]
                order = OrderModel.objects.filter(tracking_code=tracking_code).first()
                if not order:
                    raise Exception('Bưu kiện không tồn tại')

                if order.status == 10:
                    raise Exception('Kiện hàng đã bị huỷ, không thể cập nhật')

                if order.invoice_id:
                    raise Exception('Bưu kiện đã xuất trả khách, không thể cập nhật')

                if order.status not in accept_order_status:
                    raise Exception('Trạng thái bưu kiện không hợp lệ, không thể cập nhật')

                get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
                invoice = InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=invoice_id).first()
                if not invoice:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['invoice_code'])

                if invoice.payment_status != 0:
                    raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

                order_status = 5
                gross_weight = invoice.gross_weight + order.gross_weight
                money_collect = math.ceil(gross_weight * invoice.price_quotation / 100000) * 100

                with transaction.atomic():
                    InvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                        id=invoice_id).update(
                        money_collect=money_collect, gross_weight=gross_weight, last_update_user=request.user.id)
                    OrderModel.objects.filter(id=order.id).update(invoice_id=invoice_id, status=order_status)
                    OrderHistoryModel.objects.create(order_id=order.id, bag_id=0, user_id=request.user.id,
                                                     status=order_status)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def get_modal(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = InvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                id=pk).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            if invoice.payment_status != 0:
                raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("invoice/invoice_modal.html", request=request,
                                                      context={'invoice': invoice, 'payment_status': PAYMENT_STATUS})})

    @require_http_methods(["POST"])
    def update_modal(request):
        try:
            order_status = 8
            accept_order_status = [5]
            orders_history = []

            create_request = request.POST.copy()
            form = UpdatePaymentForm(create_request)
            if form.is_valid():
                get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
                invoice = InvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=form.cleaned_data['invoice_id']).first()
                if not invoice:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['invoice_code'])

                if invoice.payment_status != 0:
                    raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

                orders = OrderModel.objects.filter(invoice_id=form.cleaned_data['invoice_id']).values()
                if not orders:
                    raise Exception('Bưu kiện không tồn tại')

                for item in orders:
                    if item.get('status') not in accept_order_status:
                        raise Exception(
                            'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))
                    orders_history.append(
                        OrderHistoryModel(order_id=item.get('id'), bag_id=0, user_id=request.user.id,
                                          status=order_status))

                refer_code = 'PAYMENT_' + gen_invoice_code(invoice.id) + '_' + str(form.cleaned_data['payment_status'])
                with (transaction.atomic()):
                    # update order status
                    OrderModel.objects.filter(invoice_id=form.cleaned_data['invoice_id']).update(status=order_status,
                                                                                                 exported_vn_wh_at=timezone.now())
                    # insert order history
                    OrderHistoryModel.objects.bulk_create(orders_history)

                    if form.cleaned_data['payment_status'] == 1:
                        # Tiền mặt
                        cash_id = CashInModel.objects.create(user_id=request.user.id, merchant_id=invoice.merchant_id,
                                                             payment_method=1, amount=invoice.money_collect, status=1,
                                                             refer_code=refer_code, accepted_at=timezone.now(),
                                                             description='Thanh toán tiền mặt phiếu xuất kho ' + gen_invoice_code(
                                                                 invoice.id))
                        TransactionModel.objects.create(type=1, user_id=request.user.id,
                                                        merchant_id=invoice.merchant_id,
                                                        payment_method=1, cash_id=cash_id.id,
                                                        refer_code=gen_cash_in_refer_code(invoice.merchant_id,
                                                                                          gen_invoice_code(invoice.id)),
                                                        amount=invoice.money_collect,
                                                        description='Thanh toán tiền mặt phiếu xuất kho ' + gen_invoice_code(
                                                            invoice.id)
                                                        )
                        payment_transaction = TransactionModel.objects.create(type=3, user_id=request.user.id,
                                                                              merchant_id=invoice.merchant_id,
                                                                              payment_method=1, cash_id=None,
                                                                              refer_code=refer_code,
                                                                              amount=invoice.money_collect,
                                                                              description=form.cleaned_data[
                                                                                  'description']
                                                                              )
                    else:
                        # Ví điện tử
                        payment_transaction = TransactionModel.objects.create(type=3, user_id=request.user.id,
                                                                              merchant_id=invoice.merchant_id,
                                                                              payment_method=2, cash_id=None,
                                                                              refer_code=refer_code,
                                                                              amount=invoice.money_collect,
                                                                              description=form.cleaned_data[
                                                                                  'description']
                                                                              )
                        # check - update amount
                        balance = BalanceModel.objects.filter(user_id=invoice.merchant_id).first()
                        if balance.amount < invoice.money_collect:
                            raise Exception('Tài khoản không đủ số dư thanh toán phiếu xuất kho này')

                        BalanceModel.objects.filter(user_id=1).update(
                            amount=F('amount') + invoice.money_collect)
                        BalanceModel.objects.filter(user_id=invoice.merchant_id).update(
                            amount=F('amount') - invoice.money_collect)
                # update invoice
                InvoiceModel.objects.filter(id=form.cleaned_data['invoice_id']).update(
                    transaction_id=payment_transaction.id, description=form.cleaned_data[
                        'description'], payment_status=form.cleaned_data['payment_status'],
                    last_update_user=request.user.id)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse(
                {'code': MSG['200']['code'], 'message': MSG['200']['message']},
                status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def print(request, *args, **kwargs):
        try:
            if 'id' in request.GET and request.GET.get("id"):
                invoice_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            statuscache = StatusCache().get()

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = InvoiceModel.objects.filter(get_request).filter(id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            # lấy danh sách bưu kiện khác trạng thái huỷ
            orders = OrderModel.objects.filter(invoice_id=invoice_id).filter(~Q(status=10)).all()
            total_weight = 0
            for item in orders:
                total_weight += item.gross_weight

        except Exception as e:
            return render(request, 'invoice/print.html', {'message': str(e)})

        return render(request, 'invoice/print.html',
                      {'message': None, 'invoice': invoice, 'orders': orders, 'type_order': TYPE_ORDER,
                       'payment_status': PAYMENT_STATUS, 'statuscache': statuscache, 'total_weight': total_weight})


class OfficialGoodsInvoiceView(View):
    form_class = SearchInvoiceForm
    template_name = 'official_goods_invoice/list.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            users = UserCache().get()
            customers = CustomerCache().get()
            model = filter(request, OfficialGoodsInvoiceModel)
            self.data = model.order_by('-id').all()
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'payment_status': PAYMENT_STATUS, 'payment_method': PAYMENT_METHOD,
                           'customers': customers, 'users': users})

        return render(request, self.template_name,
                      {'message': self.message, 'data': self.data, 'payment_status': PAYMENT_STATUS,
                       'payment_method': PAYMENT_METHOD, 'customers': customers, 'users': users})

    @require_http_methods(["DELETE"])
    def invoice_delete(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            order_status = 4
            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                id=pk).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            if invoice.payment_status != 0:
                raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

            with transaction.atomic():
                OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(id=pk).update(
                    payment_status=5,
                    last_update_user=request.user.id,
                    deleted_at=timezone.now())
                OfficialGoodsModel.objects.filter(invoice_id=pk).update(invoice_id=0, status=order_status)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def get_modal(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                id=pk).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            if invoice.payment_status != 0:
                raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("official_goods_invoice/invoice_modal.html", request=request,
                                                      context={'invoice': invoice, 'payment_status': PAYMENT_STATUS})})

    @require_http_methods(["POST"])
    def update_modal(request):
        try:
            order_status = 8
            accept_order_status = [5]
            orders_history = []

            create_request = request.POST.copy()
            form = UpdatePaymentForm(create_request)
            if form.is_valid():
                get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
                invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=form.cleaned_data['invoice_id']).first()
                if not invoice:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['invoice_code'])

                if invoice.payment_status != 0:
                    raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

                orders = OfficialGoodsModel.objects.filter(invoice_id=form.cleaned_data['invoice_id']).values()
                if not orders:
                    raise Exception('Bưu kiện không tồn tại')

                for item in orders:
                    if item.get('status') not in accept_order_status:
                        raise Exception(
                            'Mã kiện hàng: %s trạng thái không hợp lệ, không thể cập nhật' % item.get('tracking_code'))
                    orders_history.append(
                        OfficialGoodsHistoryModel(order_id=item.get('id'), user_id=request.user.id,
                                                  status=order_status))

                refer_code = 'PAYMENTOG_' + gen_invoice_code(invoice.id) + '_' + str(
                    form.cleaned_data['payment_status'])
                with (transaction.atomic()):
                    # update order status
                    OfficialGoodsModel.objects.filter(invoice_id=form.cleaned_data['invoice_id']).update(
                        status=order_status,
                        exported_vn_wh_at=timezone.now())
                    # insert order history
                    OfficialGoodsHistoryModel.objects.bulk_create(orders_history)

                    # check - update amount
                    balance = BalanceModel.objects.filter(user_id=invoice.merchant_id).first()
                    if form.cleaned_data['payment_status'] == 1:
                        # Tiền mặt
                        cash_id = CashInModel.objects.create(user_id=request.user.id, merchant_id=invoice.merchant_id,
                                                             payment_method=1, amount=invoice.money_collect, status=1,
                                                             refer_code=refer_code, accepted_at=timezone.now(),
                                                             description='Thanh toán tiền mặt phiếu xuất kho ' + gen_invoice_code(
                                                                 invoice.id))
                        TransactionModel.objects.create(type=1, user_id=request.user.id,
                                                        merchant_id=invoice.merchant_id,
                                                        payment_method=1, cash_id=cash_id.id,
                                                        refer_code=gen_cash_in_refer_code(invoice.merchant_id,
                                                                                          gen_invoice_code(invoice.id)),
                                                        amount=invoice.money_collect,
                                                        description='Thanh toán tiền mặt phiếu xuất kho ' + gen_invoice_code(
                                                            invoice.id),
                                                        balance=balance.amount
                                                        )
                        payment_transaction = TransactionModel.objects.create(
                            type=3, user_id=request.user.id,
                            merchant_id=invoice.merchant_id,
                            payment_method=1, cash_id=None,
                            refer_code=refer_code,
                            amount=invoice.money_collect,
                            description=form.cleaned_data[
                                'description'],
                            balance=(balance.amount + invoice.money_collect)
                        )
                    else:
                        if balance.amount < invoice.money_collect:
                            raise Exception('Tài khoản không đủ số dư thanh toán phiếu xuất kho này')

                        # Ví điện tử
                        payment_transaction = TransactionModel.objects.create(type=3, user_id=request.user.id,
                                                                              merchant_id=invoice.merchant_id,
                                                                              payment_method=2, cash_id=None,
                                                                              refer_code=refer_code,
                                                                              amount=invoice.money_collect,
                                                                              description=form.cleaned_data[
                                                                                  'description'],
                                                                              balance=balance.amount
                                                                              )
                        BalanceModel.objects.filter(user_id=1).update(
                            amount=F('amount') + invoice.money_collect)
                        BalanceModel.objects.filter(user_id=invoice.merchant_id).update(
                            amount=F('amount') - invoice.money_collect)
                # update invoice
                OfficialGoodsInvoiceModel.objects.filter(id=form.cleaned_data['invoice_id']).update(
                    transaction_id=payment_transaction.id, description=form.cleaned_data[
                        'description'], payment_status=form.cleaned_data['payment_status'],
                    last_update_user=request.user.id)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse(
                {'code': MSG['200']['code'], 'message': MSG['200']['message']},
                status=status.HTTP_200_OK)

# OfficialGoodsInvoiceView
    @require_http_methods(["GET"])
    def detail(request, *args, **kwargs):
        try:
            if 'id' in request.GET and request.GET.get("id"):
                invoice_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa chọn phiếu xuất kho')
            # Lấy dữ liệu cache 
            statuscache = StatusCache().get()
            usercache = UserCache().get()

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            # lấy danh sách bưu kiện khác trạng thái khác huỷ
            orders = OfficialGoodsModel.objects.filter(invoice_id=invoice_id).filter(~Q(status=10)).all()
        except Exception as e:
            return render(request, 'official_goods_invoice/detail.html', {'message': str(e)})

        return render(request, 'official_goods_invoice/detail.html',
                      {'message': None, 'invoice': invoice, 'orders': orders, 'type_order': TYPE_ORDER,
                       'payment_status': PAYMENT_STATUS, 'statuscache': statuscache, 'usercache': usercache})

    @require_http_methods(["DELETE"])
    def order_delete(request, pk):
        try:
            if not pk:
                raise Exception('Bạn chưa chọn bưu kiện muốn xoá')

            if 'invoice_id' in request.GET and request.GET.get("invoice_id"):
                invoice_id = request.GET.get("invoice_id")
            else:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            if invoice.payment_status != 0:
                raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

            order = OfficialGoodsModel.objects.filter(id=pk).first()
            if not order:
                raise Exception('Bưu kiện không tồn tại')

            gross_weight = invoice.gross_weight - order.gross_weight
            volume = invoice.volume - order.volume
            invoice_amount = invoice.invoice_amount - (order.invoice_amount * order.total_quantity)

            gross_weight = gross_weight if (gross_weight > 0) else 0
            volume = volume if (volume > 0) else 0
            invoice_amount = invoice_amount if (invoice_amount > 0) else 0

            import_tax_freight = 0
            if invoice.import_tax > 0:
                import_tax_freight = math.ceil(invoice.import_tax * invoice_amount / 100) * 100

            weight_freight = math.ceil(gross_weight * invoice.weight_charge / 100000) * 100
            oversized_freight = math.ceil(volume * invoice.oversized_charge / 100) * 100
            entrusted_freight = math.ceil(invoice_amount * invoice.entrusted_charge / 100000) * 100
            # vat_freight = math.ceil(invoice.VAT * (invoice_amount + import_tax_freight) / 100) * 100
            vat_freight = math.ceil(invoice.VAT * (invoice_amount) / 100) * 100
            money_collect = entrusted_freight + vat_freight + import_tax_freight + (
                oversized_freight if (oversized_freight > weight_freight) else weight_freight)

            order_status = 4
            with (transaction.atomic()):
                OfficialGoodsInvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                    id=invoice_id).update(
                    money_collect=money_collect,
                    gross_weight=gross_weight, weight_freight=weight_freight, volume=volume,
                    oversized_freight=oversized_freight, invoice_amount=invoice_amount,
                    entrusted_freight=entrusted_freight, last_update_user=request.user.id)
                OfficialGoodsModel.objects.filter(id=pk).update(invoice_id=0, status=order_status)
                OfficialGoodsHistoryModel.objects.create(order_id=pk, user_id=request.user.id, status=order_status)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    @require_http_methods(["POST"])
    def order_add(request):
        try:
            create_request = request.POST.copy()
            form = AddOrderForm(create_request)
            if form.is_valid():
                tracking_code = form.cleaned_data['tracking_code']
                invoice_id = form.cleaned_data['invoice_id']

                accept_order_status = [4]
                order = OfficialGoodsModel.objects.filter(tracking_code=tracking_code).first()
                if not order:
                    raise Exception('Bưu kiện không tồn tại')

                if order.status == 10:
                    raise Exception('Kiện hàng đã bị huỷ, không thể cập nhật')

                if order.invoice_id:
                    raise Exception('Bưu kiện đã xuất trả khách, không thể cập nhật')

                if order.status not in accept_order_status:
                    raise Exception('Trạng thái bưu kiện không hợp lệ, không thể cập nhật')

                get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
                invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=invoice_id).first()
                if not invoice:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['invoice_code'])

                if invoice.payment_status != 0:
                    raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

                order_status = 5
                gross_weight = invoice.gross_weight + order.gross_weight
                volume = invoice.volume + order.volume
                invoice_amount = invoice.invoice_amount + (order.invoice_amount * order.total_quantity)

                import_tax_freight = 0
                if invoice.import_tax > 0:
                    import_tax_freight = math.ceil(invoice.import_tax * invoice_amount / 100) * 100

                weight_freight = math.ceil(gross_weight * invoice.weight_charge / 100000) * 100
                oversized_freight = math.ceil(volume * invoice.oversized_charge / 100) * 100
                entrusted_freight = math.ceil(invoice_amount * invoice.entrusted_charge / 100000) * 100
                # vat_freight = math.ceil(invoice.VAT * (invoice_amount + import_tax_freight) / 100) * 100
                vat_freight = math.ceil(invoice.VAT * (invoice_amount) / 100) * 100
                money_collect = entrusted_freight + vat_freight + import_tax_freight + (
                    oversized_freight if (oversized_freight > weight_freight) else weight_freight)

                with transaction.atomic():
                    OfficialGoodsInvoiceModel.objects.filter(get_request).filter(Q(~Q(payment_status=5))).filter(
                        id=invoice_id).update(
                        money_collect=money_collect, gross_weight=gross_weight, weight_freight=weight_freight,
                        volume=volume, oversized_freight=oversized_freight, invoice_amount=invoice_amount,
                        entrusted_freight=entrusted_freight, last_update_user=request.user.id)
                    OfficialGoodsModel.objects.filter(id=order.id).update(invoice_id=invoice_id, status=order_status)
                    OfficialGoodsHistoryModel.objects.create(order_id=order.id, user_id=request.user.id,
                                                             status=order_status)
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                                status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        try:
            create_request = request.POST.copy()
            if 'gross_weight' in create_request and create_request['gross_weight']:
                if validate_weight(create_request['gross_weight']):
                    create_request.update({'gross_weight': round(float(create_request['gross_weight']), 3) * 1000})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % FIELD_NAME['gross_weight'])
            if 'invoice_amount' in create_request and create_request['invoice_amount']:
                if validate_weight(create_request['invoice_amount']):
                    create_request.update({'invoice_amount': parse_currency(str(create_request['invoice_amount']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Giá xuất hoá đơn')
            if 'weight_charge' in create_request and create_request['weight_charge']:
                if validate_weight(create_request['weight_charge']):
                    create_request.update({'weight_charge': parse_currency(str(create_request['weight_charge']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Đơn giá PVC theo Kg')
            if 'oversized_charge' in create_request and create_request['oversized_charge']:
                if validate_weight(create_request['oversized_charge']):
                    create_request.update({'oversized_charge': parse_currency(str(create_request['oversized_charge']))})
                else:
                    raise Exception(ERROR_MESSAGES['invalid']['message'] % 'Đơn giá PVC theo m3')

            form = UpdateOfficialGoodsInvoiceForm(create_request)
            if form.is_valid():
                get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
                invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=form.cleaned_data['invoice_id']).first()
                if not invoice:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['invoice_code'])

                if invoice.payment_status != 0:
                    raise Exception('Phiếu xuất đã thanh toán, không thể cập nhật')

                import_tax_freight = 0
                if form.cleaned_data['import_tax'] > 0:
                    import_tax_freight = math.ceil(
                        form.cleaned_data['import_tax'] * form.cleaned_data['invoice_amount'] / 100) * 100

                weight_freight = math.ceil(
                    form.cleaned_data['gross_weight'] * form.cleaned_data['weight_charge'] / 100000) * 100

                oversized_freight = math.ceil(
                    form.cleaned_data['volume'] * form.cleaned_data['oversized_charge'] / 100) * 100
                entrusted_freight = math.ceil(
                    form.cleaned_data['invoice_amount'] * form.cleaned_data['entrusted_charge'] / 100) * 100
                # vat_freight = math.ceil(
                #     form.cleaned_data['vat'] * (form.cleaned_data['invoice_amount'] + import_tax_freight) / 100) * 100
                vat_freight = math.ceil(form.cleaned_data['vat'] * (form.cleaned_data['invoice_amount']) / 100) * 100
                money_collect = entrusted_freight + vat_freight + import_tax_freight + (
                    oversized_freight if (oversized_freight > weight_freight) else weight_freight)

                (OfficialGoodsInvoiceModel.objects.filter(get_request).filter(~Q(payment_status=5)).filter(
                    id=form.cleaned_data['invoice_id']).filter(payment_status=0)
                 .update(gross_weight=form.cleaned_data['gross_weight'],
                         weight_charge=form.cleaned_data['weight_charge'],
                         weight_freight=weight_freight,
                         volume=form.cleaned_data['volume'],
                         oversized_charge=form.cleaned_data['oversized_charge'],
                         oversized_freight=oversized_freight,
                         invoice_amount=form.cleaned_data['invoice_amount'],
                         entrusted_charge=form.cleaned_data['entrusted_charge'] * 1000,
                         entrusted_freight=entrusted_freight,
                         money_collect=money_collect,
                         VAT=form.cleaned_data['vat'],
                         last_update_user=request.user.id))
            else:
                raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        else:
            return JsonResponse(
                {'code': MSG['200']['code'], 'message': MSG['200']['message']},
                status=status.HTTP_200_OK)

    @require_http_methods(["GET"])
    def print(request, *args, **kwargs):
        try:
            if 'id' in request.GET and request.GET.get("id"):
                invoice_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa chọn phiếu xuất kho')

            statuscache = StatusCache().get()

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            vat_data = int(invoice.VAT * 100)
            import_tax_data = int(invoice.import_tax * 100)
            entrusted_charge_data = int(invoice.entrusted_charge / 10)
            import_tax_freight = math.ceil(invoice.import_tax * invoice.invoice_amount / 100) * 100
            vat_freight = math.ceil(invoice.VAT * (invoice.invoice_amount + import_tax_freight) / 100) * 100
        except Exception as e:
            return render(request, 'official_goods_invoice/print.html', {'message': str(e)})
        return render(request, 'official_goods_invoice/print.html',
                      {'message': None, 'invoice': invoice, 'vat_data': vat_data, 'vat_freight': vat_freight,
                       'import_tax_data': import_tax_data, 'import_tax_freight': import_tax_freight,
                       'entrusted_charge_data': entrusted_charge_data})


class ExportView(View):
    def get(self, request, *args, **kwargs):
        try:
            if 'id' in request.GET and request.GET.get("id"):
                invoice_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa phiếu xuất kho')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = InvoiceModel.objects.filter(get_request).filter(id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            orders = OrderModel.objects.filter(~Q(status=10)).filter(
                invoice_id__in=invoice_id).values()
            return ExportExcel().invoice(invoice, orders)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                            status=status.HTTP_200_OK)


class OfficialGoodsExportView(View):
    def get(self, request, *args, **kwargs):
        try:
            if 'id' in request.GET and request.GET.get("id"):
                invoice_id = request.GET.get("id")
            else:
                raise Exception('Bạn chưa phiếu xuất kho')

            get_request = admin_request(request.user, Q(user_id=request.user.id), [6])
            invoice = OfficialGoodsInvoiceModel.objects.filter(get_request).filter(id=invoice_id).first()
            if not invoice:
                raise Exception('Phiếu xuất kho không tồn tại')

            orders = OfficialGoodsModel.objects.filter(~Q(status=10)).filter(
                invoice_id__in=invoice_id).values()
            return ExportExcel().official_goods_invoice(invoice, orders)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        return JsonResponse({'code': MSG['200']['code'], 'message': MSG['200']['message']},
                            status=status.HTTP_200_OK)

from django.views import View
from django.shortcuts import render
from django.utils import timezone
from django.db.models import Q, F, Sum, Count
from constants.utility import convert_serializer_errors, convert_datetime
from config.models import CashInModel, CashOutModel, BalanceModel, TransactionModel
from constants.caches import BankCache, CustomerCache, AllUserCache, PrivilegeCache, UserCache, WarehouseCache, \
    StatusCache
from constants.constant import TRANSACTION_TYPE, PAYMENT_STATUS, TYPE_SERVICE, TYPE_ORDER
from orders.models import OrderModel
from official_goods.models import OfficialGoodsModel
from bags.models import BagModel
from invoice.models import InvoiceModel
from .models import SearchForm, SearchWithoutDateForm


def filter(request, model):
    search_request = request.GET.copy()

    if 'from_date' in search_request:
        search_request.update({'from_date': convert_datetime(search_request['from_date'])})
    else:
        search_request.update({'from_date': convert_datetime(timezone.now().strftime('%Y/%m/01 00:00:00'))})

    if 'to_date' in search_request:
        search_request.update({'to_date': convert_datetime(search_request['to_date'])})
    else:
        search_request.update({'to_date': convert_datetime(timezone.now().strftime('%Y/%m/%d 23:59:59'))})

    form = SearchForm(search_request)
    if form.is_valid():
        if form.cleaned_data["merchant_id"]:
            merchant_id_query = Q(merchant_id=form.cleaned_data["merchant_id"])
        else:
            merchant_id_query = Q()

        if form.cleaned_data["status"] or form.cleaned_data["status"] == 0:
            status_query = Q(status=int(form.cleaned_data["status"]))
        else:
            # get all sẽ bỏ trạng thái đã huỷ
            status_query = Q()

        if form.cleaned_data["bank_id"]:
            bank_id_query = Q(bank_id=form.cleaned_data["bank_id"])
        else:
            bank_id_query = Q()

        if form.cleaned_data["warehouse_id"]:
            wh_id_query = Q(wh_id=form.cleaned_data["warehouse_id"])
        else:
            wh_id_query = Q()

        return model.filter(
            created_at__gte=form.cleaned_data["from_date"]).filter(
            created_at__lte=form.cleaned_data["to_date"]).filter(
            merchant_id_query & status_query & bank_id_query & wh_id_query)
    else:
        raise Exception(convert_serializer_errors(form.errors))


def filter_without_date(request, model):
    search_request = request.GET.copy()

    form = SearchWithoutDateForm(search_request)
    if form.is_valid():
        if form.cleaned_data["merchant_id"]:
            merchant_id_query = Q(user_id=form.cleaned_data["merchant_id"])
        else:
            merchant_id_query = Q()

        if form.cleaned_data["user_id"]:
            user_id_query = Q(user_id=form.cleaned_data["user_id"])
        else:
            user_id_query = Q()

        if form.cleaned_data["from_amount"]:
            from_amount_query = Q(amount__gte=form.cleaned_data["from_amount"])
        else:
            from_amount_query = Q()

        if form.cleaned_data["to_amount"]:
            to_amount_query = Q(amount__lte=form.cleaned_data["to_amount"])
        else:
            to_amount_query = Q()

        return model.filter(user_id_query & merchant_id_query & from_amount_query & to_amount_query)
    else:
        raise Exception(convert_serializer_errors(form.errors))


# Create your views here.
class CashView(View):
    template_name = 'statistic/cash.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            banks = BankCache().get()
            customers = CustomerCache().get()

            cash_in = filter(request, CashInModel.objects).filter(status=1).aggregate(total_amount=Sum('amount'))
            cash_out = filter(request, CashOutModel.objects).filter(status=1).aggregate(total_amount=Sum('amount'))
            amount = 0
            balance = BalanceModel.objects.filter(user_id=1).first()
            if balance:
                amount = 1000000000000 - balance.amount
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'banks': banks, 'customers': customers})

        return render(request, self.template_name,
                      {'message': self.message, 'banks': banks, 'customers': customers, 'cash_in': cash_in,
                       'cash_out': cash_out, 'balance': balance, 'amount': amount})


class AmountView(View):
    template_name = 'statistic/amount.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            users = UserCache().get()
            alluser = AllUserCache().get()
            privileges = PrivilegeCache().get()

            data1 = BalanceModel.objects.filter(~Q(user_id=1)).filter(amount=0).count()
            data2 = BalanceModel.objects.filter(~Q(user_id=1)).filter(amount__gt=0).count()
            data3 = BalanceModel.objects.filter(~Q(user_id=1)).filter(amount__gte=1000000).filter(
                amount__lte=5000000).count()
            data4 = BalanceModel.objects.filter(~Q(user_id=1)).filter(amount__gte=10000000).count()

            balance = filter_without_date(request, BalanceModel.objects).filter(~Q(user_id=1)).all()

        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers, 'alluser': alluser, 'users': users,
                           'privileges': privileges})

        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'alluser': alluser, 'users': users,
                       'privileges': privileges,
                       'data1': data1, 'data2': data2, 'data3': data3, 'data4': data4, 'balance': balance})


class TransactionView(View):
    template_name = 'statistic/transaction.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            data = {
                1: 0,
                2: 0,
                3: 0,
                4: 0,
                5: 0,
                6: 0,
                7: 0
            }
            customers = CustomerCache().get()
            users = UserCache().get()
            alluser = AllUserCache().get()
            transaction = filter(request, TransactionModel.objects).values('type').annotate(total_amount=Sum('amount'))
            transaction_data = filter(request, TransactionModel.objects).all()
            for item in transaction:
                if item.get('type') in data:
                    data[item.get('type')] = item.get('total_amount')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers, 'alluser': alluser, 'users': users,
                           'transaction_type': TRANSACTION_TYPE, 'data': {}})

        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'alluser': alluser, 'users': users,
                       'data': data, 'transaction_data': transaction_data, 'transaction_type': TRANSACTION_TYPE
                       })


class WarehouseView(View):
    template_name = 'statistic/warehouse.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            warehouses = WarehouseCache().get()
            status_cache = StatusCache().get()

            # Số lượng bưu kiện
            order_data = (filter(request, OrderModel.objects).filter(~Q(status=10))
                          .aggregate(total=Count('id'), total_weight=Sum('gross_weight')))
            bag_data = (filter(request, BagModel.objects).filter(~Q(status=4))
                        .aggregate(total=Count('id'), total_weight=Sum('gross_weight')))
            invoice_data = (filter(request, InvoiceModel.objects).filter(~Q(payment_status=5))
                            .aggregate(total=Count('id'), total_weight=Sum('gross_weight'),
                                       total_money_collect=Sum('money_collect')))
            if not invoice_data.get('total_money_collect'):
                invoice_data['total_money_collect'] = 0

            # Thống kê bưu kiện
            order_report = filter(request, OrderModel.objects).filter(~Q(status=10)).values('status').annotate(
                gross_weight=Sum('gross_weight'), total=Count('id'))
            bag_report = filter(request, BagModel.objects).filter(~Q(status=4)).values('status').annotate(
                gross_weight=Sum('gross_weight'), total=Count('id'))
            invoice_report = filter(request, InvoiceModel.objects).filter(
                ~Q(payment_status=5)).values('payment_status').annotate(gross_weight=Sum('gross_weight'),
                                                                        money_collect=Sum('money_collect'),
                                                                        total=Count('id'))

        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers, 'warehouses': warehouses})

        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'warehouses': warehouses,
                       'status_cache': status_cache, 'payment_status': PAYMENT_STATUS,
                       'order_data': order_data, 'bag_data': bag_data, 'invoice_data': invoice_data,
                       'order_report': order_report, 'bag_report': bag_report, 'invoice_report': invoice_report})


class InventoryView(View):
    template_name = 'statistic/inventory.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            customers = CustomerCache().get()
            warehouses = WarehouseCache().get()
            status_cache = StatusCache().get()

            # Số lượng bưu kiện
            order_data = (filter(request, OrderModel.objects).filter(status__in=[4, 5, 6, 9])
                          .aggregate(total=Count('id'), total_weight=Sum('gross_weight')))

            # Thống kê bưu kiện
            order_report = filter(request, OrderModel.objects).filter(status__in=[4, 5, 6, 9]).all()

        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers, 'warehouses': warehouses})

        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'warehouses': warehouses,
                       'order_status': status_cache, 'payment_status': PAYMENT_STATUS, 'type_service': TYPE_SERVICE,
                       'order_data': order_data, 'order_report': order_report, 'type_order': TYPE_ORDER})


class ConsignmentView(View):
    template_name = 'statistic/consignment.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            order_data = {}
            data = {}
            customers = CustomerCache().get()
            for key, item in customers.items():
                customer_code = item.get('customer_code')
                order_data[customer_code] = {
                    'customer_code': customer_code,
                    'total_money': 0,
                    'total_money_paid': 0,
                    'total_invoice': 0,
                    'total_order_cn': 0,
                    'gross_weight_cn': 0,
                    'total_order_vn': 0,
                    'gross_weight_vn': 0,
                }

            # invoice
            invoice_report = filter(request, InvoiceModel.objects).filter(type_order__isnull=False).filter(
                ~Q(payment_status=5)).values('payment_status', 'customer_code').annotate(
                gross_weight=Sum('gross_weight'), money_collect=Sum('money_collect'), total=Count('id'))
            for item in invoice_report:
                customer_code = item.get('customer_code')
                if customer_code in order_data:
                    data[customer_code] = order_data[customer_code]

                    data[customer_code]['total_invoice'] += item.get('total')
                    data[customer_code]['total_money'] += item.get('money_collect')

                    if item.get('payment_status') in [1, 2]:
                        data[customer_code]['total_money_paid'] += item.get('money_collect')

            # tổng kiện nhập kho TQ
            order_report_cn = (filter(request, OrderModel.objects).filter(~Q(status=10))
                               .filter(imported_cn_wh_at__isnull=False).values('customer_code')
                               .annotate(gross_weight=Sum('gross_weight'), total=Count('id')))
            for item in order_report_cn:
                customer_code = item.get('customer_code')
                if customer_code in order_data:
                    if customer_code not in data:
                        data[customer_code] = order_data[customer_code]

                    data[customer_code]['total_order_cn'] = item.get('total')
                    data[customer_code]['gross_weight_cn'] = item.get('gross_weight')

            order_report_vn = (filter(request, OrderModel.objects).filter(~Q(status=10))
                               .filter(imported_vn_wh_at__isnull=False).values('customer_code')
                               .annotate(gross_weight=Sum('gross_weight'), total=Count('id')))
            for item in order_report_vn:
                customer_code = item.get('customer_code')
                if customer_code in order_data:
                    if customer_code not in data:
                        data[customer_code] = order_data[customer_code]

                    data[customer_code]['total_order_vn'] = item.get('total')
                    data[customer_code]['gross_weight_vn'] = item.get('gross_weight')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers})
        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'order_data': data.values()})


class OfficialGoodsConsignmentView(View):
    template_name = 'statistic/official-good-consignment.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            order_data = {}
            data = {}
            customers = CustomerCache().get()
            for key, item in customers.items():
                customer_code = item.get('customer_code')
                order_data[customer_code] = {
                    'customer_code': customer_code,
                    'total_money': 0,
                    'total_money_paid': 0,
                    'total_invoice': 0,
                    'total_order_cn': 0,
                    'gross_weight_cn': 0,
                    'total_order_vn': 0,
                    'gross_weight_vn': 0,
                }

            # invoice
            invoice_report = filter(request, InvoiceModel.objects).filter(type_order__isnull=True).filter(
                ~Q(payment_status=5)).values('payment_status', 'customer_code').annotate(
                gross_weight=Sum('gross_weight'), money_collect=Sum('money_collect'), total=Count('id'))
            for item in invoice_report:
                customer_code = item.get('customer_code')
                if customer_code in order_data:
                    data[customer_code] = order_data[customer_code]

                    data[customer_code]['total_invoice'] += item.get('total')
                    data[customer_code]['total_money'] += item.get('money_collect')

                    if item.get('payment_status') in [1, 2]:
                        data[customer_code]['total_money_paid'] += item.get('money_collect')

            # tổng kiện nhập kho TQ
            order_report_cn = (filter(request, OfficialGoodsModel.objects).filter(~Q(status=10))
                               .filter(imported_cn_wh_at__isnull=False).values('customer_code')
                               .annotate(gross_weight=Sum('gross_weight'), total=Count('id')))
            for item in order_report_cn:
                customer_code = item.get('customer_code')
                if customer_code in order_data:
                    if customer_code not in data:
                        data[customer_code] = order_data[customer_code]

                    data[customer_code]['total_order_cn'] = item.get('total')
                    data[customer_code]['gross_weight_cn'] = item.get('gross_weight')

            order_report_vn = (filter(request, OfficialGoodsModel.objects).filter(~Q(status=10))
                               .filter(imported_vn_wh_at__isnull=False).values('customer_code')
                               .annotate(gross_weight=Sum('gross_weight'), total=Count('id')))
            for item in order_report_vn:
                customer_code = item.get('customer_code')
                if customer_code in order_data:
                    if customer_code not in data:
                        data[customer_code] = order_data[customer_code]

                    data[customer_code]['total_order_vn'] = item.get('total')
                    data[customer_code]['gross_weight_vn'] = item.get('gross_weight')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'customers': customers})
        return render(request, self.template_name,
                      {'message': self.message, 'customers': customers, 'order_data': data.values()})


class SaleView(View):
    template_name = 'statistic/sale.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            list_user_id = []
            order_data = {}
            customer_data = {}
            users = UserCache().get()
            customers = CustomerCache().get()
            for key, item in customers.items():
                customer_id = item.get('id')
                # nhân viên sale
                manager_id = item.get('manager_id')
                customer_data[customer_id] = manager_id

            for key, item in users.items():
                if item.get('privilege_id') == 5:
                    user_id = item.get('id')
                    list_user_id.append(user_id)
                    order_data[user_id] = {
                        'user_id': user_id,
                        'username': item.get('username'),
                        'amount': 0,
                        'total_fee': 0,
                        'gross_weight': 0
                    }

            if list_user_id:
                balance = BalanceModel.objects.filter(user_id__in=list_user_id).values()
                for item in balance:
                    user_id = item.get('user_id')
                    if user_id in order_data:
                        order_data[user_id]['amount'] = item.get('amount')

            order_report_cn = (filter(request, OrderModel.objects).filter(~Q(status=10))
                               .filter(imported_cn_wh_at__isnull=False).values('merchant_id')
                               .annotate(gross_weight=Sum('gross_weight'), total_fee=Sum('total_fee')))
            for item in order_report_cn:
                merchant_id = item.get('merchant_id')
                if merchant_id in customer_data:
                    user_id = customer_data[merchant_id]
                    if user_id in order_data:
                        # if user_id not in data:
                        # data[user_id] = order_data[user_id]

                        order_data[user_id]['total_fee'] += item.get('total_fee')
                        order_data[user_id]['gross_weight'] += item.get('gross_weight')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})
        return render(request, self.template_name,
                      {'message': self.message, 'order_data': order_data.values()})


class WHStaffView(View):
    template_name = 'statistic/wh_staff.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            list_user_id = []
            order_data = {}
            users = UserCache().get()

            for key, item in users.items():
                if item.get('privilege_id') == 4:
                    user_id = item.get('id')
                    list_user_id.append(user_id)
                    order_data[user_id] = {
                        'user_id': user_id,
                        'username': item.get('username'),
                        'amount': 0,
                        'gross_weight': 0
                    }

            if list_user_id:
                balance = BalanceModel.objects.filter(user_id__in=list_user_id).values()
                for item in balance:
                    user_id = item.get('user_id')
                    if user_id in order_data:
                        order_data[user_id]['amount'] = item.get('amount')

            order_report_vn = (filter(request, OrderModel.objects).filter(~Q(status=10))
                               .filter(imported_vn_wh_at__isnull=False).values('user_id_vn')
                               .annotate(gross_weight=Sum('gross_weight')))
            for item in order_report_vn:
                user_id_vn = item.get('user_id_vn')
                if user_id_vn in order_data:
                    order_data[user_id_vn]['gross_weight'] = item.get('gross_weight')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message})
        return render(request, self.template_name,
                      {'message': self.message, 'order_data': order_data.values()})

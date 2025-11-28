import math
import pandas as pd
from django.http.response import HttpResponse
from openpyxl.utils import get_column_letter
from django.http import JsonResponse
from rest_framework.exceptions import APIException
from rest_framework import status
from rest_framework.response import Response
from constants.caches import CustomerCache, UserCache
from constants.constant import MSG, TYPE_ORDER, CASH_STATUS, PAYMENT_STATUS
from constants.utility import get_item_from_dict, convert_currency, convert_datetime_to_string, invoice_total_fee, \
    gen_invoice_code, get_image_url


# Create your views here.
class ExportExcel:
    def bags(self, orders, bags, customers):
        try:
            i = 0
            data_stt = []
            data_bag_code = []
            data_product_name_vi = []
            data_product_name_cn = []
            data_total_amount = []
            data_total_amount_cn = []
            data_tracking_code = []
            data_tracking_code_vi = []
            data_quantity = []
            data_gross_weight = []
            data_customer_from_name = []
            data_customer_from_address = []
            data_customer_to_name = []
            data_customer_to_address = []
            data_customer_to_district = []
            data_customer_to_province = []
            data_customer_to_phone = []

            data_excel = {}
            total_weight = 0

            for item in orders:
                total_weight += item.get('gross_weight')
                i += 1
                data_stt.append(i)
                data_bag_code.append(get_item_from_dict(bags, item.get('bag_id'), 'bag_code'))
                data_product_name_vi.append(item.get('product_name_vi'))
                data_product_name_cn.append(item.get('product_name_cn'))
                data_total_amount.append(convert_currency(item.get('total_amount')))
                data_total_amount_cn.append('')
                data_tracking_code.append(item.get('tracking_code'))
                data_tracking_code_vi.append(item.get('tracking_code_vi'))
                data_quantity.append(convert_currency(item.get('total_quantity')))
                data_gross_weight.append(convert_currency(item.get('gross_weight') / 1000))
                data_customer_from_name.append(get_item_from_dict(customers, item.get('customer_id'), 'from_name'))
                data_customer_from_address.append(
                    get_item_from_dict(customers, item.get('customer_id'), 'from_address'))
                data_customer_to_name.append(
                    get_item_from_dict(customers, item.get('customer_id'), 'to_name'))
                data_customer_to_address.append(
                    get_item_from_dict(customers, item.get('customer_id'), 'to_address'))
                data_customer_to_district.append(
                    get_item_from_dict(customers, item.get('customer_id'), 'to_district'))
                data_customer_to_province.append(
                    get_item_from_dict(customers, item.get('customer_id'), 'to_province'))
                data_customer_to_phone.append(
                    get_item_from_dict(customers, item.get('customer_id'), 'to_phone'))

            data_excel['STT'] = data_stt
            data_excel['MÃ NGOÀI BAO'] = data_bag_code
            data_excel['TÊN HÀNG TIẾNG VIỆT CỦA TỪNG KiỆN'] = data_product_name_vi
            data_excel['TÊN HÀNG TIẾNG TRUNG CỦA TỪNG KiỆN'] = data_product_name_cn
            data_excel['GÍA TIỀN (tệ)'] = data_total_amount_cn
            data_excel['GÍA TIỀN (VNĐ)'] = data_total_amount
            data_excel['MÃ VẬN ĐƠN'] = data_tracking_code
            data_excel['MÃ VẬN ĐƠN VN'] = data_tracking_code_vi
            data_excel['SỐ LƯỢNG'] = data_quantity
            data_excel['SỐ CÂN'] = data_gross_weight
            data_excel['ĐỊA CHỈ KHO TQ (latinh)'] = data_customer_from_name
            data_excel['ĐỊA CHỈ CHI TiẾT KHO TQ (latinh)'] = data_customer_from_address
            data_excel['TÊN KHÁCH VN'] = data_customer_to_name
            data_excel['ĐỊA CHỈ KHÁCH HÀNG'] = data_customer_to_address
            data_excel['QuẬN / HUYỆN'] = data_customer_to_district
            data_excel['TỈNH / THÀNH PHỐ'] = data_customer_to_province
            data_excel['TÊN NGƯỜI NHẬN'] = data_customer_to_name
            data_excel['SỐ ĐiỆN THOẠI'] = data_customer_to_phone

            df = pd.DataFrame(data=data_excel, )
            filename = 'Danh_sach_buu-kien'
            response = HttpResponse(content_type='application/vnd.ms-excel')
            response['Content-Disposition'] = 'attachment; filename="' + filename + '.xlsx"'

            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, merge_cells=False, startrow=0, sheet_name='Sheet1')

                workbook = writer.book
                worksheet = workbook.active

                worksheet.merge_cells(start_row=(i + 2), start_column=1, end_row=(i + 2), end_column=9)
                worksheet.merge_cells(start_row=(i + 2), start_column=11, end_row=(i + 2), end_column=18)
                worksheet['J' + str(i + 2)] = convert_currency(total_weight / 1000)

                column_widths = [5, 20, 30, 35, 15, 15, 20, 20, 10, 10, 25, 35, 25, 35, 20, 20, 25, 20]
                for i, width in enumerate(column_widths):
                    column_letter = get_column_letter(i + 1)
                    worksheet.column_dimensions[column_letter].width = width

            return response
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def invoice(self, invoice, orders):
        try:
            type_order = TYPE_ORDER

            i = 0
            total_weight = 0
            total_money_collect = 0
            data_stt = []
            data_tracking_code = []
            data_imported_cn_wh_at = []
            data_type_order = []
            data_price_quotation = []
            data_gross_weight = []
            data_money_collect = []

            data_excel = {}

            for item in orders:
                i += 1
                total_weight += item.get('gross_weight')
                total_money_collect += invoice_total_fee(item.get('gross_weight'), invoice.price_quotation)
                data_stt.append(i)
                data_tracking_code.append(item.get('tracking_code'))
                data_imported_cn_wh_at.append(convert_datetime_to_string(item.get('imported_cn_wh_at')))
                data_type_order.append(get_item_from_dict(type_order, item.get('type_order')))
                data_price_quotation.append(convert_currency(invoice.price_quotation))
                data_gross_weight.append(convert_currency(item.get('gross_weight') / 1000))
                data_money_collect.append(invoice_total_fee(item.get('gross_weight'), invoice.price_quotation))

            data_excel['STT'] = data_stt
            data_excel['Mã Bưu Kiện'] = data_tracking_code
            data_excel['Ngày nhập kho TQ'] = data_imported_cn_wh_at
            data_excel['Phương thức vận chuyển'] = data_type_order
            data_excel['Đơn giá(Vnd)'] = data_price_quotation
            data_excel['Cân nặng(Kg)'] = data_gross_weight
            data_excel['Thành tiền(Vnd)'] = data_money_collect

            df = pd.DataFrame(data=data_excel, )
            filename = gen_invoice_code(invoice.id)
            response = HttpResponse(content_type='application/vnd.ms-excel')
            response['Content-Disposition'] = 'attachment; filename="' + filename + '.xlsx"'

            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, merge_cells=False, startrow=6, sheet_name='Sheet1')

                workbook = writer.book
                worksheet = workbook.active
                worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=4)
                worksheet.merge_cells(start_row=2, start_column=1, end_row=2, end_column=4)
                worksheet.merge_cells(start_row=(i + 8), start_column=1, end_row=(i + 8), end_column=5)
                worksheet.merge_cells(start_row=(i + 10), start_column=1, end_row=(i + 10), end_column=5)
                worksheet['A1'] = 'HÓA ĐƠN KIỂM PHIẾU XUẤT KHO - LEPHUONG LOGISTICS'
                worksheet['E1'] = 'Số phiếu: ' + str(gen_invoice_code(invoice.id))
                worksheet['A2'] = 'Ngày ' + convert_datetime_to_string('', '%Y/%m/%d')
                worksheet['A4'] = 'Người nhận: ' + invoice.to_name
                worksheet['C4'] = 'Điện thoại: ' + invoice.to_phone
                worksheet['E4'] = 'Địa chỉ: ' + invoice.to_address
                worksheet['A' + str(i + 8)] = 'Tổng'
                worksheet['F' + str(i + 8)] = convert_currency(total_weight / 1000)
                worksheet['G' + str(i + 8)] = convert_currency(total_money_collect)
                worksheet['A' + str(i + 10)] = 'Tổng tiền cả phiếu: %s VND| Tổng cân nặng cả phiếu: %s Kg' % (
                    str(convert_currency(invoice.gross_weight / 1000)), str(convert_currency(invoice.money_collect)))

                column_widths = [5, 30, 30, 35, 20, 20, 20]
                for i, width in enumerate(column_widths):
                    column_letter = get_column_letter(i + 1)
                    worksheet.column_dimensions[column_letter].width = width

            return response
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)

    def official_goods_invoice(self, invoice, orders):
        try:
            i = 0
            total_weight = 0
            total_volume = 0
            total_invoice_amount = 0
            weight_freight = 0
            oversized_freight = 0
            entrusted_freight = 0
            total_money_collect = 0
            data_stt = []
            data_tracking_code = []
            data_imported_cn_wh_at = []
            data_gross_weight = []
            data_weight_charge = []
            data_weight_freight = []
            data_volume = []
            data_oversized_charge = []
            data_oversized_freight = []
            data_invoice_amount = []
            data_entrusted_charge = []
            data_entrusted_freight = []
            data_money_collect = []

            data_excel = {}

            for item in orders:
                i += 1
                total_weight += item.get('gross_weight') / 1000
                total_volume += item.get('volume')
                total_invoice_amount += item.get('invoice_amount')

                item_gross_weight_freight = math.ceil(invoice.weight_charge * item.get('gross_weight') / 100000) * 100
                item_oversized_freight = math.ceil(invoice.oversized_charge * item.get('volume') / 100) * 100
                if item_gross_weight_freight > item_oversized_freight:
                    item_oversized_freight = 0
                else:
                    item_gross_weight_freight = 0

                weight_freight += item_gross_weight_freight
                oversized_freight += item_oversized_freight
                entrusted_freight += math.ceil(invoice.entrusted_charge * item.get('invoice_amount') / 100000) * 100
                total_money_collect += item_gross_weight_freight + item_oversized_freight + math.ceil(invoice.entrusted_charge * item.get(
                    'invoice_amount') / 100000) * 100

                data_stt.append(i)
                data_tracking_code.append(item.get('tracking_code'))
                data_imported_cn_wh_at.append(convert_datetime_to_string(item.get('imported_cn_wh_at')))
                data_gross_weight.append(convert_currency(item.get('gross_weight') / 1000))
                data_weight_charge.append(convert_currency(invoice.weight_charge))
                data_weight_freight.append(convert_currency(math.ceil(invoice.weight_charge * item.get('gross_weight') / 100000)*100))
                data_volume.append(item.get('volume'))
                data_oversized_charge.append(convert_currency(invoice.oversized_charge))
                data_oversized_freight.append(convert_currency(math.ceil(invoice.oversized_charge * item.get('volume')/100)*100))
                data_invoice_amount.append(convert_currency(item.get('invoice_amount')))
                data_entrusted_charge.append(convert_currency(invoice.entrusted_charge / 10))
                data_entrusted_freight.append(
                    convert_currency(math.ceil(invoice.entrusted_charge * item.get('invoice_amount') / 100000)*100))
                data_money_collect.append(
                    convert_currency(item_gross_weight_freight + item_oversized_freight + math.ceil(
                        invoice.entrusted_charge * item.get('invoice_amount') / 100000)*100))

            data_excel['STT'] = data_stt
            data_excel['Mã Bưu Kiện'] = data_tracking_code
            data_excel['Ngày nhập kho TQ'] = data_imported_cn_wh_at
            data_excel['Cân nặng(Kg)'] = data_gross_weight
            data_excel['Đơn giá - Cân nặng(Vnd)'] = data_weight_charge
            data_excel['Thành tiền - Cân nặng(Vnd)'] = data_weight_freight
            data_excel['Thể tích(m3)'] = data_volume
            data_excel['Đơn giá - Thể tích(Vnd)'] = data_oversized_charge
            data_excel['Thành tiền - Thể tích(Vnd)'] = data_oversized_freight
            data_excel['Giá trị khai báo(Vnd)'] = data_invoice_amount
            data_excel['Đơn giá(%) - Giá trị(Vnd)'] = data_entrusted_charge
            data_excel['Thành tiền - Giá trị(Vnd)'] = data_entrusted_freight
            data_excel['Tổng tiền(Vnd)'] = data_money_collect

            df = pd.DataFrame(data=data_excel, )
            filename = gen_invoice_code(invoice.id)
            response = HttpResponse(content_type='application/vnd.ms-excel')
            response['Content-Disposition'] = 'attachment; filename="' + filename + '.xlsx"'

            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, merge_cells=False, startrow=6, sheet_name='Sheet1')

                workbook = writer.book
                worksheet = workbook.active
                worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=4)
                worksheet.merge_cells(start_row=2, start_column=1, end_row=2, end_column=4)
                worksheet.merge_cells(start_row=(i + 8), start_column=1, end_row=(i + 8), end_column=3)
                worksheet.merge_cells(start_row=(i + 8), start_column=1, end_row=(i + 8), end_column=3)
                worksheet.merge_cells(start_row=(i + 10), start_column=1, end_row=(i + 10), end_column=13)
                worksheet['A1'] = 'HÓA ĐƠN KIỂM PHIẾU XUẤT KHO - LEPHUONG LOGISTICS'
                worksheet['E1'] = 'Số phiếu: ' + str(gen_invoice_code(invoice.id))
                worksheet['A2'] = 'Ngày ' + convert_datetime_to_string('', '%Y/%m/%d')
                worksheet['A4'] = 'Địa chỉ: ' + invoice.to_address
                worksheet['A' + str(i + 8)] = 'Tổng'
                worksheet['D' + str(i + 8)] = convert_currency(total_weight)
                worksheet['F' + str(i + 8)] = convert_currency(weight_freight)
                worksheet['G' + str(i + 8)] = convert_currency(total_volume)
                worksheet['I' + str(i + 8)] = convert_currency(oversized_freight)
                worksheet['J' + str(i + 8)] = convert_currency(total_invoice_amount)
                worksheet['L' + str(i + 8)] = convert_currency(entrusted_freight)
                worksheet['M' + str(i + 8)] = convert_currency(total_money_collect)
                worksheet['A' + str(i + 10)] = 'Tổng tiền cả phiếu: %s VND| Tổng cân nặng cả phiếu: %s Kg' % (
                    str(convert_currency(invoice.money_collect)), str(convert_currency(invoice.gross_weight / 1000)))

                column_widths = [5, 20, 20, 15, 25, 25, 20, 25, 25, 30, 25, 25, 30]
                for i, width in enumerate(column_widths):
                    column_letter = get_column_letter(i + 1)
                    worksheet.column_dimensions[column_letter].width = width
            return response
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)

    def cash_in(self, data):
        try:
            cash_status = CASH_STATUS
            payment_status = PAYMENT_STATUS
            customers = CustomerCache().get()
            users = UserCache().get()

            i = 0
            data_stt = []
            data_merchant = []
            data_amount = []
            data_type_payment = []
            data_created_at = []
            data_bank_name = []
            data_account_name = []
            data_account_number = []
            data_branch = []
            data_refer_code = []
            data_description = []
            data_status = []
            data_user = []
            data_accept_at = []

            data_excel = {}

            for item in data:
                i += 1
                data_stt.append(i)
                data_merchant.append(get_item_from_dict(customers, item.get('merchant_id'), 'username'))
                data_amount.append(convert_currency(item.get('amount')))
                data_type_payment.append(get_item_from_dict(payment_status, item.get('payment_method'), 'name'))
                data_created_at.append(convert_datetime_to_string(item.get('created_at')))
                data_bank_name.append(item.get('bank_name'))
                data_account_name.append(item.get('account_name'))
                data_account_number.append(item.get('account_number'))
                data_branch.append(item.get('branch'))
                data_refer_code.append("'" + str(item.get('refer_code')))
                data_description.append(item.get('description'))
                data_status.append(get_item_from_dict(cash_status, item.get('status'), 'name'))
                data_user.append(get_item_from_dict(users, item.get('user_id'), 'username'))
                data_accept_at.append(convert_datetime_to_string(item.get('accepted_at')))

            data_excel['STT'] = data_stt
            data_excel['Khách hàng'] = data_merchant
            data_excel['Hình thức nạp tiền'] = data_type_payment
            data_excel['Trạng thái'] = data_status
            data_excel['Số tiền'] = data_amount
            data_excel['Ngân hàng'] = data_bank_name
            data_excel['Tên tài khoản'] = data_account_name
            data_excel['Số tài khoản'] = data_account_number
            data_excel['Chi nhánh'] = data_branch
            data_excel['Số tham chiếu'] = data_refer_code
            data_excel['Ghi chú'] = data_description
            data_excel['NV cập nhật'] = data_user
            data_excel['Thời gian cập nhật'] = data_accept_at

            df = pd.DataFrame(data=data_excel, )
            filename = 'Lich_su_nap_tien'
            response = HttpResponse(content_type='application/vnd.ms-excel')
            response['Content-Disposition'] = 'attachment; filename="' + filename + '.xlsx"'

            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, merge_cells=False, startrow=0, sheet_name='Sheet1')

                workbook = writer.book
                worksheet = workbook.active

                column_widths = [5, 20, 20, 15, 15, 30, 30, 30, 30, 30, 30, 20, 20]
                for i, width in enumerate(column_widths):
                    column_letter = get_column_letter(i + 1)
                    worksheet.column_dimensions[column_letter].width = width

            return response
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)

    def cash_out(self, data):
        try:
            cash_status = CASH_STATUS
            payment_status = PAYMENT_STATUS
            customers = CustomerCache().get()
            users = UserCache().get()

            i = 0
            data_stt = []
            data_merchant = []
            data_amount = []
            data_type_payment = []
            data_created_at = []
            data_bank_name = []
            data_account_name = []
            data_account_number = []
            data_branch = []
            data_refer_code = []
            data_description = []
            data_status = []
            data_user = []
            data_accept_at = []

            data_excel = {}

            for item in data:
                i += 1
                data_stt.append(i)
                data_merchant.append(get_item_from_dict(customers, item.get('merchant_id'), 'username'))
                data_amount.append(convert_currency(item.get('amount')))
                data_type_payment.append(get_item_from_dict(payment_status, item.get('payment_method'), 'name'))
                data_created_at.append(convert_datetime_to_string(item.get('created_at')))
                data_bank_name.append(item.get('bank_name'))
                data_account_name.append(item.get('account_name'))
                data_account_number.append(item.get('account_number'))
                data_branch.append(item.get('branch'))
                data_refer_code.append("'" + str(item.get('refer_code')))
                data_description.append(item.get('description'))
                data_status.append(get_item_from_dict(cash_status, item.get('status'), 'name'))
                data_user.append(get_item_from_dict(users, item.get('user_id'), 'username'))
                data_accept_at.append(convert_datetime_to_string(item.get('accepted_at')))

            data_excel['STT'] = data_stt
            data_excel['Khách hàng'] = data_merchant
            data_excel['Hình thức rút tiền'] = data_type_payment
            data_excel['Trạng thái'] = data_status
            data_excel['Số tiền'] = data_amount
            data_excel['Ngân hàng'] = data_bank_name
            data_excel['Tên tài khoản'] = data_account_name
            data_excel['Số tài khoản'] = data_account_number
            data_excel['Chi nhánh'] = data_branch
            data_excel['Số tham chiếu'] = data_refer_code
            data_excel['Ghi chú'] = data_description
            data_excel['NV cập nhật'] = data_user
            data_excel['Thời gian cập nhật'] = data_accept_at

            df = pd.DataFrame(data=data_excel, )
            filename = 'Lich_su_rut_tien'
            response = HttpResponse(content_type='application/vnd.ms-excel')
            response['Content-Disposition'] = 'attachment; filename="' + filename + '.xlsx"'

            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, merge_cells=False, startrow=0, sheet_name='Sheet1')

                workbook = writer.book
                worksheet = workbook.active

                column_widths = [5, 20, 20, 15, 15, 30, 30, 30, 30, 30, 30, 20, 20]
                for i, width in enumerate(column_widths):
                    column_letter = get_column_letter(i + 1)
                    worksheet.column_dimensions[column_letter].width = width

            return response
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_200_OK)

    def official_goods(self, orders, status_cache):
        try:
            i = 0
            data_stt = []
            data_tracking_code = []
            data_sub_tracking_code = []
            data_sys_tracking_code = []
            data_customer_code = []
            data_to_address = []
            data_gross_weight = []
            data_volume = []
            data_product_name = []
            data_invoice_product_name = []
            data_description = []
            data_images = []
            data_product_url = []
            data_material = []
            data_size = []
            data_voltage = []
            data_manufacturer = []
            data_total_quantity = []
            data_invoice_amount = []
            data_item_unit = []
            data_VAT = []
            data_import_tax = []
            data_number_of_packages = []
            data_hs_code = []
            data_status = []

            data_excel = {}
            total_weight = 0
            total_volume = 0

            for item in orders:
                total_weight += item.get('gross_weight')
                if item.get('volume'):
                    total_volume += item.get('volume')

                i += 1
                data_stt.append(i)
                data_tracking_code.append(item.get('tracking_code'))
                data_sub_tracking_code.append(item.get('sub_tracking_code'))
                data_sys_tracking_code.append(item.get('sys_tracking_code'))
                data_customer_code.append(item.get('customer_code'))
                data_status.append(get_item_from_dict(status_cache, item.get('status'), 'name'))
                data_to_address.append(item.get('to_address'))
                data_gross_weight.append(convert_currency(item.get('gross_weight') / 1000))
                data_volume.append(convert_currency(item.get('volume')))
                data_product_name.append(item.get('product_name'))
                data_invoice_product_name.append(item.get('invoice_product_name'))
                data_description.append(item.get('description'))
                data_images.append(get_image_url(item.get('image_path')))
                data_product_url.append(item.get('product_url'))
                data_material.append(item.get('material'))
                data_size.append(item.get('size'))
                data_voltage.append(item.get('voltage'))
                data_manufacturer.append(item.get('manufacturer'))
                data_total_quantity.append(item.get('total_quantity'))
                data_invoice_amount.append(item.get('invoice_amount'))
                data_item_unit.append(item.get('item_unit'))
                data_VAT.append(item.get('VAT')*100 if item.get('VAT') else '')
                data_import_tax.append(item.get('import_tax')*100 if item.get('import_tax') else '')
                data_number_of_packages.append(item.get('number_of_packages'))
                data_hs_code.append(item.get('hs_code'))

            data_excel['STT'] = data_stt
            data_excel['Mã vận đơn'] = data_tracking_code
            data_excel['Mã vận đơn phụ'] = data_sub_tracking_code
            data_excel['Mã hệ thống'] = data_sys_tracking_code
            data_excel['Mã KH'] = data_customer_code
            data_excel['Trạng thái'] = data_status
            data_excel['Địa chỉ trả hàng'] = data_to_address
            data_excel['Tổng KG'] = data_gross_weight
            data_excel['Thể tích (CBM)'] = data_volume
            data_excel['Tên yêu cầu xuất hóa đơn'] = data_invoice_product_name
            data_excel['Tên thương mại'] = data_product_name
            data_excel['Mô tả sp'] = data_description
            data_excel['Hình ảnh sản phẩm'] = data_images
            data_excel['Link sản phẩm'] = data_product_url
            data_excel['Chất liệu'] = data_material
            data_excel['Kích thước'] = data_size
            data_excel['điện áp, công suất, Ma'] = data_voltage
            data_excel['Hiệu/ Nhà sản xuất'] = data_manufacturer
            data_excel['Số lượng'] = data_total_quantity
            data_excel['Giá xuất hóa đơn(VNĐ)'] = data_invoice_amount
            data_excel['Đơn vị sản phẩm'] = data_item_unit
            data_excel['Thuế VAT(%)'] = data_VAT
            data_excel['Thuế nhập khẩu(%)'] = data_import_tax
            data_excel['Số kiện'] = data_number_of_packages
            data_excel['Mã HS'] = data_hs_code

            df = pd.DataFrame(data=data_excel, )
            filename = 'Danh_sach_buu-kien-chinh-ngach'
            response = HttpResponse(content_type='application/vnd.ms-excel')
            response['Content-Disposition'] = 'attachment; filename="' + filename + '.xlsx"'

            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, merge_cells=False, startrow=0, sheet_name='Sheet1')

                workbook = writer.book
                worksheet = workbook.active

                worksheet.merge_cells(start_row=(i + 2), start_column=1, end_row=(i + 2), end_column=7)
                worksheet.merge_cells(start_row=(i + 2), start_column=10, end_row=(i + 2), end_column=23)
                worksheet['H' + str(i + 2)] = convert_currency(total_weight / 1000)
                worksheet['I' + str(i + 2)] = convert_currency(total_volume)

                column_widths = [5, 20, 20, 20, 15, 15, 40, 15, 15, 30, 30, 30, 30, 30, 25, 20, 20, 20, 20, 15, 20, 20, 20, 20,
                                 20, 20]
                for i, width in enumerate(column_widths):
                    column_letter = get_column_letter(i + 1)
                    worksheet.column_dimensions[column_letter].width = width

            return response
        except APIException as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)},
                                status=status.HTTP_500_INTERNAL_SERVER_ERROR)

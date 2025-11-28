CONFIG = {
}
MSG = {
    '200': {
        'code': 'success',
        'message': 'Thành công'
    },
    '201': {
        'code': 'success',
        'message': 'Tạo thành công'
    },
    '202': {
        'code': 'success',
        'message': 'Duyệt thành công'
    },
    '400': {
        'code': 'error',
        'message': 'Dữ liệu không hợp lệ, vui lòng thử lại'
    },
    '404': {
        'code': 'error',
        'message': 'Không tìm thấy dữ liệu'
    },
    '500': {
        'code': 'error',
        'message': 'Hệ thống đang gặp sự cố, hãy thử lại sau'
    }
}

ERROR_MESSAGES = {
    'required': {
        'code': 'error',
        'message': '%s không được trống!'
    },
    'blank': {
        'code': 'error',
        'message': '%s không được để trống!'
    },
    'null': {
        'code': 'error',
        'message': '%s không được để Null!'
    },
    'max_length': {
        'code': 'error',
        'message': '%s độ dài vượt quá giới hạn cho phép (%s ký tự)!'
    },
    'invalid': {
        'code': 'error',
        'message': '%s không hợp lệ!'
    },
    'invalid_choice': {
        'code': 'error',
        'message': '%s không hợp lệ!'
    },
    'max_value': {
        'code': 'error',
        'message': '%s giá trị vượt quá giới hạn cho phép (%s)!'
    },
    'min_value': {
        'code': 'error',
        'message': '%s không hợp lệ!'
    },
    'not_exist': {
        'code': 'error',
        'message': '%s không tồn tại'
    },
    'existed': {
        'code': 'error',
        'message': '%s đã tồn tại'
    },
    'closed': {
        'code': 'error',
        'message': '%s đã đóng'
    },
    'opened': {
        'code': 'error',
        'message': '%s đang ở trạng thái mở'
    },
    'invalid_image': {
        'code': 'error',
        'message': '%s không đúng định dạng'
    },
    'empty': {
        'code': 'error',
        'message': '%s không được để trống'
    },
    'not_a_list': {
        'code': 'error',
        'message': 'danh sách %s không hợp lệ'
    },
    'no_name': {
        'code': 'error',
        'message': 'tên %s không xác định'
    },
    'max_size': {
        'code': 'error',
        'message': 'kích thước %s quá lớn'
    },
    'max_quantity': {
        'code': 'error',
        'message': '%s vượt quá số lượng tối đa 10'
    },
    'over_three_month': {
        'code': 'error',
        'message': '%s không tồn tại hoặc quá 3 tháng'
    },
    'empty_cache': {
        'code': 'error',
        'message': 'Lỗi tải dữ liệu %s'
    },
    'not_exits': {
        'code': 'error',
        'message': 'Hệ thống chưa hỗ trợ %s này.'
    }
}
ERROR_MESSAGES = {
    'required': {
        'code': 'ERROR',
        'message': '%s không được trống!'
    },
    'blank': {
        'code': 'ERROR',
        'message': '%s không được để trống!'
    },
    'null': {
        'code': 'ERROR',
        'message': '%s không được để Null!'
    },
    'max_length': {
        'code': 'ERROR',
        'message': '%s độ dài vượt quá giới hạn cho phép (%s ký tự)!'
    },
    'invalid': {
        'code': 'ERROR',
        'message': '%s không hợp lệ!'
    },
    'invalid_choice': {
        'code': 'ERROR',
        'message': '%s không hợp lệ!'
    },
    'max_value': {
        'code': 'ERROR',
        'message': '%s giá trị vượt quá giới hạn cho phép (%s)!'
    },
    'min_value': {
        'code': 'ERROR',
        'message': '%s không hợp lệ!'
    },
    'not_exist': {
        'code': 'ERROR',
        'message': '%s không tồn tại'
    },
    'existed': {
        'code': 'ERROR',
        'message': '%s đã tồn tại'
    },
    'closed': {
        'code': 'ERROR',
        'message': '%s đã đóng'
    },
    'opened': {
        'code': 'ERROR',
        'message': '%s đang ở trạng thái mở'
    },
    'invalid_image': {
        'code': 'ERROR',
        'message': '%s không đúng định dạng'
    },
    'empty': {
        'code': 'ERROR',
        'message': '%s không được để trống'
    },
    'not_a_list': {
        'code': 'ERROR',
        'message': 'danh sách %s không hợp lệ'
    },
    'no_name': {
        'code': 'ERROR',
        'message': 'tên %s không xác định'
    },
    'max_size': {
        'code': 'ERROR',
        'message': 'kích thước %s quá lớn'
    },
    'max_quantity': {
        'code': 'ERROR',
        'message': '%s vượt quá số lượng tối đa 10'
    },
    'over_three_month': {
        'code': 'ERROR',
        'message': '%s không tồn tại hoặc quá 3 tháng'
    },
    'empty_cache': {
        'code': 'ERROR',
        'message': 'Lỗi tải dữ liệu %s'
    },
    'not_exits': {
        'code': 'ERROR',
        'message': 'Hệ thống chưa hỗ trợ %s này.'
    }
}

FIELD_NAME = {
    'bag_code': 'Mã bao hàng (包码)',
    'tracking_code': 'Mã bưu kiện (运货单)',
    'tracking_code_vi': 'Mã bưu kiện VN',
    'sub_tracking_code': 'Mã phụ',
    'status': 'Trạng thái (状态)',
    'from_date': 'Từ ngày (从那天)',
    'to_date': 'Đến ngày (到那天)',
    'customer_code': 'Mã khách hàng (客人代码)',
    'customer': 'Khách hàng',
    'product_name_cn': 'Tên hàng hóa (货名称)',
    'product_name_vi': 'Tên hàng hóa (货名称)',
    'gross_weight': 'Cân nặng (重量)',
    'total_quantity': 'Số lượng (数量)',
    'description': 'Ghi chú (笔记)',
    'total_amount': 'Tổng tiền (价格)',
    'created_at': 'Ngày tạo (创建日期)',
    'warehouse_code': 'Mã kho (仓库名称)',
    'warehouse_name': 'Tên kho',
    'warehouse_type': 'Loại kho',
    'staff_code': 'Mã nhân viên (处理人员)',
    'total_fee': 'Phí ship(tệ)',
    'ID': 'ID',
    'action': 'Thao tác',
    'stt': 'STT',
    'user_created': 'Người tạo',
    'username': 'Tên đăng nhập',
    'phone': 'Số điện thoại',
    'privilege': 'Quyền hạn',
    'warehouse': 'Kho VN trực thuộc',
    'fullname': 'Họ và tên',
    'first_name': 'Tên',
    'last_name': 'Họ',
    'password': 'Mật khẩu',
    'repeat_password': 'Nhập lai mật khẩu',
    'staff': 'Nhân viên',
    'rate': 'Tỉ giá TQ - VN',
    'commission': 'Phần trăm nhân viên đặt hàng',
    'insurance': 'Phần trăm tiền bảo hiểm đơn hàng',
    'totallink': 'Số lượng link trong 1 đơn',
    'field_name': 'Tên trường dữ liệu',
    'value': 'Giá trị',
    'from_warehouse': 'Từ kho',
    'to_warehouse': 'Đến kho',
    'from_weight': 'Cân nặng từ',
    'to_weight': 'Cân nặng đến',
    'from_amount': 'Giá từ',
    'to_amount': 'Giá đến',
    'from_quantity': 'Số lượng từ',
    'to_quantity': 'Số lượng đến',
    'type': 'Loại',
    'percent': 'Phần trăm',
    'fee': 'Phí',
    'fee_vn': 'Giá(Vnd)',
    'type_service': 'Hình thức VC',
    'type_order': 'Loại đơn hàng',
    'vip0': 'VIP 0',
    'vip1': 'VIP 1',
    'vip2': 'VIP 2',
    'vip3': 'VIP 3',
    'vip4': 'VIP 4',
    'vip5': 'VIP 5',
    'vip6': 'VIP 6',
    'vip7': 'VIP 7',
    'vip8': 'VIP 8',
    'bank': 'Ngân hàng',
    'bank_name': 'Tên ngân hàng',
    'account_name': 'Chủ tài khoản',
    'account_number': 'Số tài khoản',
    'branch': 'Chi nhánh',
    'updated_at': 'Thời gian cập nhật',
    'domestic_fee': 'Phí nội địa',
    'level': 'Level',
    'seller': 'Nhân viên kinh doanh',
    'balance': 'Số dư',
    'size': 'Kích thước',
    'to_name': 'Người nhận',
    'to_phone': 'Điện thoại nhận',
    'price_quotation': 'Đơn giá',
    'invoice_code': 'Mã phiếu xuất',
    'refer_code': 'Mã tham chiếu',
    'payment_method': 'Phương thức thanh toán',
    'email': 'Email',
    'to_address': 'Địa chỉ trả hàng',
    'number_of_packages': 'Số kiện',
    'product_name': 'Tên tiếng Trung',
    'invoice_product_name': 'Tên yêu cầu xuất hoá đơn',
    'hs_code': 'Mã HSCODE',
    'product_url': 'Link sản phẩm',
    'material': 'Chất liệu',
    'voltage': 'Điện áp, công suất',
    'manufacturer': 'Nhà sản xuất',
    'invoice_amount': 'Giá xuất hoá đơn',
    'item_unit': 'Đơn vị tính',
    'vat': 'Thuế VAT',
    'import_tax': 'Thuế nhập khẩu',
    'volume': 'Thể tích',
    'exchange_rate': 'Tỉ giá',
    'weight_fee': 'Phí cân nặng',
    'payment_handling_fee': 'Phí mua hàng',
    'address': 'Địa chỉ'
}

BTN_FIELD_NAME = {
    ':users': {
        1: 'Thêm nhân viên',
        2: 'Tìm kiếm',
        3: 'Cập nhật'
    },
    ':customers': {
        1: 'Thêm khách hàng',
        2: 'Tìm kiếm',
        3: 'Cập nhật'
    },
    ':profile': {
        1: 'Cập nhật',
        2: 'Đổi mật khẩu'
    },
    'orders:create': {
        1: 'Lưu thông tin'
    },
    'orders:cont-create': {
        1: 'Lưu thông tin'
    },
    'orders:bag-create': {
        1: 'Đóng bao: 包装',
        2: 'Xóa bưu kiện: 取消运单号'
    },
    'orders:customer-update': {
    },
    'orders:imported-cnwh': {
        1: 'Thêm bưu kiện - 加运单号',
        2: 'Lưu nhập kho - 进仓库'
    },
    'orders:imported-vnwh': {
        1: 'Thêm bưu kiện - 加运单号',
        2: 'Lưu nhập kho - 进仓库'
    },
    'bags:list': {
        1: 'Tìm kiếm',
        2: 'Chi tiết: 包号新题',
        3: 'Xoá',
        4: 'In tem bao: 包裝印刷',
        5: 'In tem kiện: 运单号印刷',
        6: 'Xuất kho TQ：出中国仓库',
        7: 'Nhập kho VN：进越南仓库',
        8: 'Xuất file TMDT：电子包裹文件'
    },
    'orders:list': {
        1: 'Tìm kiếm'
    },
    'orders:loci': {
        1: 'Tìm kiếm'
    },
    'orders:to-deliver': {
        1: 'Lấy kiện',
        2: 'Xuất kho các kiện',
        3: 'Xoá'
    },
    'bags:detail': {
        1: 'Cập nhật kho'
    },
    'config:warehouse': {
        1: 'Tạo kho'
    },
    'config:delivery': {
        1: 'Thêm',
        2: 'Tìm kiếm',
        3: 'Xoá'
    },
    'config:tallyfee': {
        1: 'Tạo mới',
        2: 'Xoá'
    },
    'config:payonbehalffee': {
        1: 'Tạo mới',
        2: 'Xoá'
    },
    'config:cash_in': {
        1: 'Tìm kiếm',
        2: 'Xuất Excel',
        3: 'In phiếu thu',
        4: 'Nạp tiền'
    },
    'config:cash_out': {
        1: 'Tìm kiếm',
        2: 'Xuất Excel',
        3: 'In phiếu chi',
        4: 'Rút tiền'
    },
    'config:bank': {
        1: 'Thêm',
        2: 'Xoá'
    },
    'invoice:list': {
        1: 'Tìm kiếm',
        2: 'Chi tiết',
        3: 'Thanh toán',
        4: 'Xoá',
        5: 'Thanh toán',
    },
    'invoice:detail': {
        1: 'Cập nhật',
        2: 'In Phiếu',
        3: 'Xuất Excel',
        4: 'Xoá'
    },
    'invoice:official_goods_list': {
        1: 'Tìm kiếm',
        2: 'Chi tiết',
        3: 'Thanh toán',
        4: 'Xoá',
        5: 'Thanh toán',
    },
    'invoice:official_goods_detail': {
        1: 'Cập nhật',
        2: 'In Phiếu',
        3: 'Xuất Excel',
        4: 'Xoá'
    },
    'statistic:cash': {
        1: 'Tìm kiếm'
    },
    'statistic:amount': {
        1: 'Tìm kiếm',
    },
    'statistic:transaction': {
        1: 'Tìm kiếm',
    },
    'statistic:warehouse': {
        1: 'Tìm kiếm',
    },
    'statistic:inventory': {
        1: 'Tìm kiếm',
    },
    'statistic:consignment': {
        1: 'Tìm kiếm',
    },
    'statistic:official-goods-consignment': {
        1: 'Tìm kiếm',
    },
    'statistic:sale': {
        1: 'Tìm kiếm',
    },
    'statistic:ordering': {
        1: 'Tìm kiếm',
    },
    'statistic:wh_staff': {
        1: 'Tìm kiếm',
    },
    'official_goods:create': {
        1: 'Lưu',
        2: 'Lưu và thêm mới'
    },
    'official_goods:list': {
        1: 'Tìm kiếm',
        2: 'Xuất Excel',
        3: 'Copy',
        4: 'Xoá bản ghi',
        5: 'Cập nhật'
    },
    'official_goods:search': {
        1: 'Tìm kiếm',
    },
    'official_goods:search_list': {
        1: 'Tìm kiếm',
    },
    'official_goods:imported-cnwh': {
        1: 'Thêm bưu kiện - 加运单号',
        2: 'Lưu nhập kho - 进仓库'
    },
    'official_goods:list_cnwh': {
        1: 'Tìm kiếm',
        2: 'Xuất Excel',
        3: 'Xoá',
        4: 'In tem kiện: 运单号印刷',
        5: 'Sửa thông tin',
        6: 'Xuất kho TQ：出中国仓库'
    },
    'official_goods:exported-cnwh': {
        1: 'Thêm bưu kiện - 加运单号',
        2: 'Lưu Xuất kho'
    },
    'official_goods:imported-vnwh': {
        1: 'Thêm bưu kiện - 加运单号',
        2: 'Lưu nhập kho - 进仓库'
    },
    'official_goods:to-deliver': {
        1: 'Lấy kiện',
        2: 'Xuất kho các kiện',
        3: 'Xoá'
    },
    'official_goods:invoice': {
        1: 'Tìm kiếm',
        2: 'Chi tiết',
        3: 'Thanh toán',
        4: 'Xoá',
        5: 'Thanh toán',
    },
    'official_goods:loci': {
        1: 'Tìm kiếm'
    },
}

LABEL_FIELD_NAME = {
    ':users': {
        0: 'Danh sách nhân viên'
    },
    ':customers': {
        0: 'Danh sách khách hàng'
    },
    ':profile': {
        0: 'Thông tin tài khoản'
    },
    'orders:create': {
        0: 'Khai báo bưu kiện ký gửi line Thương Mại Điện Tử: 电子包裹申报',
        1: 'Tổng số kiện đã khai báo',
        2: 'Tổng số cân nặng đã khai báo'
    },
    'orders:cont-create': {
        0: 'Khai báo bưu kiện xếp cont : 走山路货品申报',
        1: 'Tổng số kiện đã khai báo',
        2: 'Tổng số cân nặng đã khai báo'
    },
    'orders:bag-create': {
        0: 'Danh sách bưu kiện chưa đóng bao: 包裹集包',
        1: 'Tổng số cân đã chọn'
    },
    'orders:print': {
        0: 'In bưu kiện',
    },
    'orders:customer-update': {
        0: 'Gán kiện vận chuyển cho khách',
        1: 'Tổng số'
    },
    'orders:imported-cnwh': {
        0: 'Nhập kho Trung Quốc - Ký Gửi: 货品进入中国仓库 - 托运',
        1: 'Tổng số'
    },
    'orders:imported-vnwh': {
        0: 'Kiểm hàng Việt Nam',
        1: 'Tổng số'
    },
    'orders:list': {
        0: 'Danh sách bưu kiện',
    },
    'orders:loci': {
        0: 'Danh sách bưu kiện không tên',
    },
    'orders:to-deliver': {
        0: 'Xuất trả khách',
        1: 'Số lượng kiện ở kho VN',
        2: 'Số lượng kiện đã scan'
    },
    'bags:list': {
        0: 'Danh sách bao hàng : 大包总系',
        1: 'Tổng số bao đã chọn',
    },
    'bags:detail': {
        0: 'Chi tiết bao hàng',
        1: 'Cập nhật bao hàng',
        2: 'Danh sách mã vận đơn'
    },
    'bags:print': {
        0: 'In bưu kiện',
    },
    'config:index': {
        0: 'Cấu hình tỉ giá và hoa hồng'
    },
    'config:warehouse': {
        0: 'Cấu hình kho Trung Quốc, Việt Nam',
        1: 'Danh sách kho Trung Quốc',
        2: 'Danh sách kho Việt Nam'
    },
    'config:delivery': {
        0: 'Cấu Hình Phí Vận Chuyển TQ - VN'
    },
    'config:purchasefee': {
        0: 'Cấu hình phí dịch vụ mua hàng'
    },
    'config:tallyfee': {
        0: 'Cấu hình phí đếm kiểm'
    },
    'config:payonbehalffee': {
        0: 'Cấu hình phí thanh toán hộ'
    },
    'config:bank': {
        0: 'Danh sách ngân hàng'
    },
    'config:cash_in': {
        0: 'Danh sách nạp tiền'
    },
    'config:cash_out': {
        0: 'Danh sách rút tiền'
    },
    'config:cash_in_print': {
        0: 'Phiếu thu tiền'
    },
    'invoice:list': {
        0: 'Thanh toán xuất kho'
    },
    'invoice:detail': {
        0: 'Chi tiết thanh toán xuất kho',
        1: 'Tổng tiền thanh toán:'
    },
    'invoice:official_goods_list': {
        0: 'Thanh toán xuất kho - Bưu gửi chính ngạch'
    },
    'invoice:official_goods_detail': {
        0: 'Chi tiết thanh toán xuất kho - Bưu gửi chính ngạch',
        1: 'Tổng tiền thanh toán:'
    },
    'statistic:cash': {
        0: 'Thống kê nạp tiền - rút tiền'
    },
    'statistic:amount': {
        0: 'Thống kê số dư'
    },
    'statistic:transaction': {
        0: 'Thống kê giao dịch',
    },
    'statistic:warehouse': {
        0: 'Thống kê bưu kiện',
    },
    'statistic:inventory': {
        0: 'Thống kê hàng tồn kho',
    },
    'statistic:consignment': {
        0: 'Thống kê khách hàng ký gửi'
    },
    'statistic:official-goods-consignment': {
        0: 'Thống kê khách hàng chính ngạch'
    },
    'statistic:sale': {
        0: 'Thống kê doanh thu nhân viên kinh doanh'
    },
    'statistic:ordering': {
        0: 'Thống kê doanh thu nhân viên đặt hàng',
    },
    'statistic:wh_staff': {
        0: 'Thống kê doanh thu nhân viên kho VN',
    },
    'official_goods:create': {
        0: 'Tạo bưu kiện chính ngạch',
    },
    'official_goods:list': {
        0: 'Danh sách bưu kiện chính ngạch',
    },
    'official_goods:search': {
        0: 'Tra cứu chi tiết bưu kiện chính ngach',
    },
    'official_goods:search_list': {
        0: 'Tra cứu bưu kiện chính ngach',
    },
    'official_goods:imported-cnwh': {
        0: 'Nhập kho Trung Quốc - Chính ngạch: 货品进入中国仓库',
        1: 'Tổng số',
        2: 'Tổng Kg',
        3: 'Tổng khối'
    },
    'official_goods:list_cnwh': {
        0: 'Quản lý bưu kiện'
    },
    'official_goods:exported-cnwh': {
        0: 'Xuất kho Trung Quốc - Chính ngạch',
        1: 'Tổng số',
        2: 'Tổng Kg',
        3: 'Tổng khối'
    },
    'official_goods:imported-vnwh': {
        0: 'Nhập kho Việt Nam',
        1: 'Tổng số',
        2: 'Tổng Kg',
        3: 'Tổng khối'
    },
    'official_goods:to-deliver': {
        0: 'Xuất trả khách',
        1: 'Số lượng kiện ở kho VN',
        2: 'Số lượng kiện đã scan'
    },
    'official_goods:invoice': {
        0: 'Xuất phiếu đơn hàng'
    },
    'official_goods:loci': {
        0: 'Danh sách bưu kiện không tên',
    },
    'official_goods:print': {
        0: 'In bưu kiện',
    }
}

TYPE_ORDER = {
    1: 'Đơn mua hộ',
    2: 'Đơn ký gửi'
}

EDITABLE_TYPE_ORDER = [
    {'text': 'Đơn mua hộ', 'value': 1},
    {'text': 'Đơn ký gửi', 'value': 2}
]

TYPE_SERVICE = {
    1: 'Thương mại điện tử',
    2: 'Xếp/ghép Cont'
}

EDITABLE_TYPE_SERVICE = [
    {'text': 'Thương mại điện tử', 'value': 1},
    {'text': 'Xếp/ghép Cont', 'value': 2}
]

STATUS_DATA = {
    1: {'id': 1, 'name': 'Đang hoạt động'},
    0: {'id': 0, 'name': 'Ngưng hoạt động'},
}

EDITABLE_STATUS_DATA = [
    {'text': 'Ngừng hoạt động', 'value': 0},
    {'text': 'Đang hoạt động', 'value': 1}
]

TALLY_FEE_TYPE = {
    1: {'id': 1, 'name': 'Dưới 10 tệ'},
    2: {'id': 2, 'name': 'Trên 10 tệ'},
}

EDITABLE_TALLY_FEE_TYPE = [
    {'text': 'Dưới 10 tệ', 'value': 1},
    {'text': 'Trên 10 tệ', 'value': 2}
]

PAYMENT_STATUS = {
    0: {'id': 0, 'name': 'Chưa thanh toán'},
    1: {'id': 1, 'name': 'Thanh toán - Tiền măt'},
    2: {'id': 2, 'name': 'Thanh toán - Ví điện tử'},
    5: {'id': 5, 'name': 'Đã xoá'},
}

PAYMENT_METHOD = {
    1: {'id': 1, 'name': 'Thanh toán - Tiền măt'},
    2: {'id': 2, 'name': 'Thanh toán - Ví điện tử'},
}

CASH_STATUS = {
    0: {'id': 0, 'name': 'Mới tạo'},
    1: {'id': 1, 'name': 'Đã duyệt'},
    2: {'id': 2, 'name': 'Đã Huỷ'}
}

EDITABLE_CASH_STATUS = [
    {'text': 'Mới tạo', 'value': 0},
    {'text': 'Duyệt', 'value': 1},
    {'text': 'Huỷ', 'value': 2}
]

TRANSACTION_TYPE = {
    1: {'id': 1, 'name': 'Nạp tiền'},
    2: {'id': 2, 'name': 'Rút tiền'},
    3: {'id': 3, 'name': 'Thanh toán hoá đơn'},
    4: {'id': 4, 'name': 'Đặt cọc'},
    5: {'id': 5, 'name': 'Nhận tiền khiếu nại'},
    6: {'id': 6, 'name': 'Thanh toán hộ'},
    7: {'id': 7, 'name': 'Nhận lại tiền vận chuyển hộ'},
}

# DVT = [
#     {'code': 'ADMT', 'name': 'Air Dry Met Ton'},
#     {'code': 'AUD', 'name': 'Dollar Australia'},
#     {'code': 'BAG', 'name': 'Túi'},
#     {'code': 'BAN', 'name': 'Bán'},
#     {'code': 'BANG', 'name': 'Bảng'},
#     {'code': 'BBL', 'name': 'Barrel'},
#     {'code': 'BICH', 'name': 'Bịch'},
#     {'code': 'BRL', 'name': 'Real Brasil'},
#     {'code': 'CAD', 'name': 'Dollar Canada'},
#     {'code': 'CEN', 'name': 'Cen ti mét'},
#     {'code': 'CHF', 'name': 'Franc Thụy Sỹ'},
#     {'code': 'CHI', 'name': 'CHI'},
#     {'code': 'CM2', 'name': 'cm2'},
#     {'code': 'CM3', 'name': 'cm3'},
#     {'code': 'CNY', 'name': 'Nhân dân tệ'},
#     {'code': 'CONT', 'name': 'CONTAINER'},
#     {'code': 'CT', 'name': 'Cara'},
#     {'code': 'CUC', 'name': 'Cuc'},
#     {'code': 'CUM', 'name': 'Cụm'},
#     {'code': 'DKK', 'name': 'Krone Đan Mạch'},
#     {'code': 'DM', 'name': 'dm'},
#     {'code': 'DM2', 'name': 'dm2'},
#     {'code': 'DMTR', 'name': '10 mét'},
#     {'code': 'DPCE', 'name': '10 chiếc'},
#     {'code': 'DPT', 'name': 'Trọng tải'},
#     {'code': 'DUNK', 'name': '10 BAO'},
#     {'code': 'DZN', 'name': 'Tá'},
#     {'code': 'EUR', 'name': 'EUR'},
#     {'code': 'FOT', 'name': 'Phút'},
#     {'code': 'FTK', 'name': 'Phút vuông'},
#     {'code': 'FTQ', 'name': 'Phút khối'},
#     {'code': 'GBP', 'name': 'Bảng Anh'},
#     {'code': 'GDW', 'name': 'Gam (trọng lượng khô)'},
#     {'code': 'GIC', 'name': 'Gam (gồm container)'},
#     {'code': 'GII', 'name': 'Gam (gồm bao bì)'},
#     {'code': 'GLL', 'name': 'Galông rượu'},
#     {'code': 'GMC', 'name': 'Gam (hàm lượng KL)'},
#     {'code': 'GRM', 'name': 'Gam'},
#     {'code': 'GRO', 'name': 'Tổng trọng lượng'},
#     {'code': 'GT', 'name': 'Tổng trọng tải'},
#     {'code': 'HFT', 'name': '100 FT'},
#     {'code': 'HGRM', 'name': '100 GRAMME'},
#     {'code': 'HKD', 'name': 'Dollar HongKong'},
#     {'code': 'HKGM', 'name': 'Tạ (100kg)'},
#     {'code': 'HLTR', 'name': 'Hectolit'},
#     {'code': 'HMTR', 'name': '100 mét'},
#     {'code': 'HPCE', 'name': '100 chiếc'},
#     {'code': 'HUNV', 'name': '100 viên/hạt'},
#     {'code': 'IDR', 'name': 'Rupiah Indonesia'},
#     {'code': 'INC', 'name': 'Inch'},
#     {'code': 'INC2', 'name': 'Inch2'},
#     {'code': 'INR', 'name': 'Rupee Ấn Độ'},
#     {'code': 'JPY', 'name': 'Yên Nhật'},
#     {'code': 'KDW', 'name': 'Kilogam (trọng lượng khô)'},
#     {'code': 'KGM', 'name': 'Kilogam'},
#     {'code': 'KHR', 'name': 'Riel Cambodia'},
#     {'code': 'KHW', 'name': 'Kilô/oắt giờ'},
#     {'code': 'KIC', 'name': 'Kilogam (gồm container)'},
#     {'code': 'KII', 'name': 'Kilogam (gồm bao bì)'},
#     {'code': 'KIT', 'name': 'KIT'},
#     {'code': 'KL', 'name': 'Kilo lít'},
#     {'code': 'KMC', 'name': 'Kilogam (hàm lượng KL)'},
#     {'code': 'KMTK', 'name': '1000 M2'},
#     {'code': 'KMTQ', 'name': '1000m2'},
#     {'code': 'KMTR', 'name': 'Kilo mét (1000 mét)'},
#     {'code': 'KPCE', 'name': '1000 cái/chiếc'},
#     {'code': 'KPIP', 'name': '1000 ống'},
#     {'code': 'KPKG', 'name': '1000 gói'},
#     {'code': 'KPR', 'name': '1000 đôi/cặp'},
#     {'code': 'KPRO', 'name': '1000 sản phẩm'},
#     {'code': 'KROL', 'name': '1000 cuộn'},
#     {'code': 'KRW', 'name': 'Won Hàn Quốc'},
#     {'code': 'KSET', 'name': '1000 bộ/hệ thống'},
#     {'code': 'KUNC', 'name': '1000 con'},
#     {'code': 'KUNK', 'name': '1000 kiện/hộp/bao'},
#     {'code': 'KUNQ', 'name': '1000 quả'},
#     {'code': 'KUNV', 'name': '1000 viên'},
#     {'code': 'KVA', 'name': 'KVA'},
#     {'code': 'KWH', 'name': 'KILOWATT HOUR'},
#     {'code': 'LAK', 'name': 'Kip Lào'},
#     {'code': 'LBR', 'name': 'Pao'},
#     {'code': 'LBS', 'name': 'LBS'},
#     {'code': 'LC', 'name': 'Hàm lượng lactoza'},
#     {'code': 'LDW', 'name': 'Pao (trọng lượng khô)'},
#     {'code': 'LIC', 'name': 'Pao (gồm container)'},
#     {'code': 'LIEU', 'name': 'Liều'},
#     {'code': 'LII', 'name': 'Pao (gồm bao bì)'},
#     {'code': 'LMC', 'name': 'Pao (hàm lượng KL)'},
#     {'code': 'LOT', 'name': 'Lô (nhiều cái)'},
#     {'code': 'LTN', 'name': 'Tấn dài'},
#     {'code': 'LTR', 'name': 'Lít'},
#     {'code': 'MDW', 'name': 'Tấn (trọng lượng khô)'},
#     {'code': 'MGRM', 'name': 'Mili gram'},
#     {'code': 'MIC', 'name': 'Tấn (gồm container)'},
#     {'code': 'MII', 'name': 'Tấn (gồm bao bì)'},
#     {'code': 'MLT', 'name': 'Mili lít'},
#     {'code': 'MM2', 'name': 'mm2'},
#     {'code': 'MM3', 'name': 'mm3'},
#     {'code': 'MMC', 'name': 'Tấn (hàm lượng KL)'},
#     {'code': 'MMTR', 'name': 'Mili mét'},
#     {'code': 'MOP', 'name': 'Pataca MaCao'},
#     {'code': 'MTK', 'name': 'Mét vuông'},
#     {'code': 'MTQ', 'name': 'Mét khối'},
#     {'code': 'MTR', 'name': 'Mét'},
#     {'code': 'MYR', 'name': 'Ringgit Malaysia'},
#     {'code': 'NOK', 'name': 'Krone Na Uy'},
#     {'code': 'NZD', 'name': 'Dollar New Zealand'},
#     {'code': 'ODW', 'name': 'Ao/xơ (trọng lượng khô)'},
#     {'code': 'OIC', 'name': 'Ao/xơ (gồm container)'},
#     {'code': 'OII', 'name': 'Ao/xơ (gồm bao bì)'},
#     {'code': 'OMC', 'name': 'Ao/xơ (hàm lượng KL)'},
#     {'code': 'ONZ', 'name': 'Ao/xơ'},
#     {'code': 'OZI', 'name': 'Ao/xơ đong'},
#     {'code': 'PAIL', 'name': 'Thùng'},
#     {'code': 'PAL', 'name': 'Pallet'},
#     {'code': 'PCE', 'name': 'Cái/Chiếc'},
#     {'code': 'PIP', 'name': 'Ống'},
#     {'code': 'PKG', 'name': 'Gói'},
#     {'code': 'PR', 'name': 'Đôi/Cặp'},
#     {'code': 'PRO', 'name': 'Sản phẩm'},
#     {'code': 'PTI', 'name': 'Panh'},
#     {'code': 'QT', 'name': 'Lít Anh'},
#     {'code': 'RAM', 'name': 'RAM'},
#     {'code': 'ROL', 'name': 'Cuộn'},
#     {'code': 'RUB', 'name': 'Ruble Nga'},
#     {'code': 'SEK', 'name': 'Krona Thụy Điển'},
#     {'code': 'SET', 'name': 'Bộ'},
#     {'code': 'SGD', 'name': 'Dollar Singapore'},
#     {'code': 'SOI', 'name': 'Sợi'},
#     {'code': 'STER', 'name': 'Ster'},
#     {'code': 'STN', 'name': 'Tấn ngắn'},
#     {'code': 'SYS', 'name': 'Hệ thống'},
#     {'code': 'TAM', 'name': 'Tấm'},
#     {'code': 'TH', 'name': 'Nghìn'},
#     {'code': 'THB', 'name': 'Baht Thái Lan'},
#     {'code': 'TNE', 'name': 'Tấn'},
#     {'code': 'TO', 'name': 'Tờ'},
#     {'code': 'TRO', 'name': 'Troi ao/xơ'},
#     {'code': 'TRY', 'name': 'Lira Thổ Nhĩ Kỳ'},
#     {'code': 'TWD', 'name': 'Dollar Đài Loan'},
#     {'code': 'UNA', 'name': 'Chai/Lọ/Tuýp'},
#     {'code': 'UNB', 'name': 'Quyển/Tập'},
#     {'code': 'UNC', 'name': 'Con'},
#     {'code': 'UND', 'name': 'Tút'},
#     {'code': 'UNH', 'name': 'Cành'},
#     {'code': 'UNIT', 'name': 'UNIT'},
#     {'code': 'UNK', 'name': 'Kiện/Hộp/Bao/Gói'},
#     {'code': 'UNL', 'name': 'Lon/Can'},
#     {'code': 'UNN', 'name': 'Cuốn'},
#     {'code': 'UNQ', 'name': 'Quả'},
#     {'code': 'UNT', 'name': 'Thanh/Mảnh/Miếng'},
#     {'code': 'UNU', 'name': 'Củ'},
#     {'code': 'UNV', 'name': 'Viên/Hạt'},
#     {'code': 'UNY', 'name': 'Cây'},
#     {'code': 'USD', 'name': 'USD'},
#     {'code': 'VI', 'name': 'Vỉ'},
#     {'code': 'XX', 'name': 'Không xác định'},
#     {'code': 'YDK', 'name': 'I/át vuông'},
#     {'code': 'YDQ', 'name': 'I/át khối'},
#     {'code': 'YRD', 'name': 'I/át'}
# ]

DVT = [
    {'code': 'PCE', 'name': 'Cái/Chiếc'},
    {'code': 'SET', 'name': 'Bộ'},
    {'code': 'PR', 'name': 'Đôi/Cặp'},
    {'code': 'KGM', 'name': 'Kilogam'},
    {'code': 'MTR', 'name': 'Mét'},
    {'code': 'MTK', 'name': 'Mét vuông'},
    {'code': 'MTQ', 'name': 'Mét khối'},
    {'code': 'LTR', 'name': 'Lít'}
]


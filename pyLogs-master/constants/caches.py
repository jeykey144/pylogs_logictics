from django.core.cache import cache
from warehouse.models import PrivilegeModel
from warehouse.models import WareHouseModel, StatusModel, BagStatusModel
from config.models import BankModel
from django.contrib.auth import get_user_model

UserModel = get_user_model()


class ConstantCache:
    KEY_ALL_USER = 'ph_all_user_cache'
    KEY_USER = 'ph_user_cache'
    KEY_USER_BY_CUSTOMERCODE = 'ph_user_by_customercode_cache'
    KEY_CUSTOMER = 'ph_customer_cache'
    KEY_USER_STATUS = 'ph_user_status_cache'
    KEY_WAREHOUSE = 'ph_warehouse_cache'
    KEY_WAREHOUSE_CN = 'ph_warehouse_cn_cache'
    KEY_WAREHOUSE_VN = 'ph_warehouse_vn_cache'
    KEY_STATUS = 'ph_status_cache'
    KEY_BAG_STATUS = 'ph_bag_status_cache'
    KEY_PRIVILEGE = 'ph_privilege_cache'
    KEY_BANK = 'ph_bank_cache'


class CustomCache:
    def __init__(self, cache_name, data):
        self.cache_name = cache_name
        self.data = data

    def get(self):
        try:
            data = cache.get_or_set(self.cache_name, self.data)
        except Exception as e:
            return None
        else:
            return data

    def destroy(self):
        try:
            cache.delete(self.cache_name)
        except Exception as e:
            return None
        else:
            return True


class WarehouseCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_WAREHOUSE, self.data)

    def data(self):
        try:
            data = {}
            list = WareHouseModel.objects.values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class WarehouseVNCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_WAREHOUSE_VN, self.data)

    def data(self):
        try:
            data = {}
            list = WareHouseModel.objects.values()
            for item in list:
                if item.get('status') == 1:
                    if item.get('type') == 1:
                        data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class WarehouseCNCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_WAREHOUSE_CN, self.data)

    def data(self):
        try:
            data = {}
            list = WareHouseModel.objects.values()
            for item in list:
                if item.get('status') == 1:
                    if item.get('type') == 2:
                        data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class StatusCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_STATUS, self.data)

    def data(self):
        try:
            data = {}
            list = StatusModel.objects.values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class BagStatusCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_BAG_STATUS, self.data)

    def data(self):
        try:
            data = {}
            list = BagStatusModel.objects.values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class PrivilegeCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_PRIVILEGE, self.data)

    def data(self):
        try:
            data = {}
            list = PrivilegeModel.objects.values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class AllUserCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_ALL_USER, self.data)

    def data(self):
        try:
            data = {}
            list = UserModel.objects.values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class UserCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_USER, self.data)

    def data(self):
        try:
            data = {}
            list = UserModel.objects.filter(is_staff=1).values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class UserByCustomerCodeCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_USER_BY_CUSTOMERCODE, self.data)

    def data(self):
        try:
            data = {}
            list = UserModel.objects.filter(is_staff=0).values()
            for item in list:
                if item.get('customer_code'):
                    data[item.get('customer_code')] = item
        except Exception as e:
            return None
        else:
            return data


class CustomerCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_CUSTOMER, self.data)

    def data(self):
        try:
            data = {}
            list = UserModel.objects.filter(is_staff=0).values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data


class UserStatusCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_USER_STATUS, self.data)

    def data(self):
        try:
            data = {
                1: {'id': 1, 'name': 'Đang hoạt động'},
                0: {'id': 0, 'name': 'Ngưng hoạt động'},
            }
        except Exception as e:
            return None
        else:
            return data


class BankCache(CustomCache):
    def __init__(self):
        super().__init__(ConstantCache.KEY_BANK, self.data)

    def data(self):
        try:
            data = {}
            list = BankModel.objects.values()
            for item in list:
                data[item.get('id')] = item
        except Exception as e:
            return None
        else:
            return data

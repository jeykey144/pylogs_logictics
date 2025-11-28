from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.views import View
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from constants.caches import WarehouseVNCache, PrivilegeCache, UserStatusCache, UserCache, CustomerCache, \
    UserByCustomerCodeCache, AllUserCache
from Auth.models import SearchUserForm, CreateUserForm, CreateCustomerForm, ProfileForm, UpdatePasswordForm
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from rest_framework.exceptions import APIException
from constants.constant import ERROR_MESSAGES, FIELD_NAME
from constants.utility import convert_serializer_errors, is_already_exists, permission_validator
from django.template.loader import render_to_string
from config.models import BalanceModel

# Create your views here.


UserModel = get_user_model()


def sign_in(request):
    try:
        if request.method == "POST":
            username = None
            if request.POST["username"]:
                username = str(request.POST["username"]).strip()
            else:
                raise Exception('Tên đăng nhập không được để trống')

            password = None
            if request.POST["password"]:
                password = request.POST["password"]
            else:
                raise Exception('Mật khẩu không được để trống')

            user = authenticate(request, username=username, password=password)

            if user is not None:
                # check user chưa add mã kh
                if user.is_staff == 0 and not user.customer_code:
                    raise Exception(
                        'Tài khoản của bạn đang trong quá trình xác nhận thông tin, liên hệ bộ phân kinh doanh để kích hoạt ngay')

                login(request, user)

                if permission_validator(request.user, 'official_goods:create'):
                    return HttpResponseRedirect(reverse("official_goods:create"))
                else:
                    return HttpResponseRedirect(reverse("orders:default"))
            else:
                raise Exception('Tài khoản hoặc mật khẩu không chính xác')
        else:
            logout(request)
            context = {
                "message": None,
            }

    except Exception as e:
        context = {
            'message': str(e),
        }
    return render(request, "auth/login.html", context)


def sign_out(request):
    logout(request)
    return HttpResponseRedirect(reverse("sign_in"))


def bad_request(request, exception):
    return redirect(reverse('sign_in'))


def get_register(request):
    return JsonResponse({'code': 'success', 'message': 'Thành công',
                         'html': render_to_string("auth/register_modal.html", request=request)})


def post_register(request):
    try:
        updated_request = request.POST.copy()
        updated_request.update({'level': 0})
        form = CreateCustomerForm(updated_request)
        if not form.is_valid():
            raise Exception(convert_serializer_errors(form.errors))

        email = str(form.cleaned_data["email"]).strip().lower()
        customer = UserModel.objects.filter(is_staff=0).filter(email=email).first()

        if 'id' in updated_request and updated_request['id']:
            # Update
            if customer and customer.id != int(updated_request['id']):
                raise Exception(ERROR_MESSAGES['existed']['message'] % FIELD_NAME['email'])

            user = UserModel.objects.filter(is_staff=0).get(pk=updated_request['id'])
            if not user:
                raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['customer'])

            if form.cleaned_data["password"] and form.cleaned_data["repeat_password"]:
                user.set_password(form.cleaned_data["password"])
            elif not form.cleaned_data["password"] and not form.cleaned_data["repeat_password"]:
                1
            else:
                raise Exception(ERROR_MESSAGES['blank']['message'] % FIELD_NAME['password'])

            user.username = form.cleaned_data["username"]
            user.phone = form.cleaned_data["phone"]
            user.last_name = form.cleaned_data["last_name"]
            user.first_name = form.cleaned_data["first_name"]
            user.email = form.cleaned_data["email"]
            user.birthday = form.cleaned_data['birthday']
            user.save()
        else:
            if customer:
                raise Exception(ERROR_MESSAGES['existed']['message'] % FIELD_NAME['email'])

            # Create
            if not form.cleaned_data["password"] or not form.cleaned_data["repeat_password"]:
                raise Exception(ERROR_MESSAGES['required']['message'] % FIELD_NAME['password'])

            with transaction.atomic():
                data = UserModel.objects.create_user(
                    username=form.cleaned_data["username"], first_name=form.cleaned_data["first_name"],
                    last_name=form.cleaned_data["last_name"], phone=form.cleaned_data["phone"],
                    privilege_id=None, warehouse_id=None, level=form.cleaned_data["level"],
                    email=form.cleaned_data["email"],
                    is_staff=0, password=form.cleaned_data["password"], price_quotation=0,
                    birthday=form.cleaned_data['birthday']
                )
                BalanceModel.objects.create(user_id=data.id, amount=0)
    except Exception as e:
        if is_already_exists(str(e)):
            message = ERROR_MESSAGES['existed']['message'] % FIELD_NAME['username']
        else:
            message = str(e)
        return JsonResponse({'code': 'error', 'message': message})

    # clear cache
    CustomerCache().destroy()
    AllUserCache().destroy()
    UserByCustomerCodeCache().destroy()
    return JsonResponse({'code': 'success', 'message': 'Thành Công'})


def get_forgotpassword(request):
    return JsonResponse({'code': 'success', 'message': 'Thành công',
                         'html': render_to_string("auth/forgotpassword_modal.html", request=request)})


def post_forgotpassword(request):
    try:
        if request.POST["email"]:
            email = str(request.POST["email"]).strip().lower()
        else:
            raise Exception('Email không được để trống')

        if not UserModel.objects.filter(is_staff=0).filter(email=email).exists():
            raise Exception('Email không tồn tại, vui lòng kiểm tra lại')
    except Exception as e:
        return JsonResponse({'code': 'error', 'message': str(e)})
    return JsonResponse({'code': 'success',
                         'message': 'Mật khẩu đã được gửi đến email của bạn. Bạn vui lòng kiểm tra hộp thư đến (inbox) hoặc thư mục spam/junk của email để tìm email chứa thông tin tài khoản.'})


def filter(request):
    updated_request = request.GET.copy()
    form = SearchUserForm(updated_request)
    if form.is_valid():
        if form.cleaned_data["username"]:
            username_query = Q(username=str(form.cleaned_data["username"]).strip().lower())
        else:
            username_query = Q()

        if form.cleaned_data["phone"]:
            phone_query = Q(phone__contains=str(form.cleaned_data["phone"]).strip().lower())
        else:
            phone_query = Q()

        if form.cleaned_data["privilege_id"]:
            privilege_query = Q(privilege_id=int(form.cleaned_data["privilege_id"]))
        else:
            privilege_query = Q()

        if form.cleaned_data["warehouse_id"]:
            warehouse_query = Q(warehouse_id=int(form.cleaned_data["warehouse_id"]))
        else:
            warehouse_query = Q()

        if form.cleaned_data["status"] or form.cleaned_data["status"] == 0:
            status_query = Q(is_active=int(form.cleaned_data["status"]))
        else:
            status_query = Q()

        if form.cleaned_data["customer_code"]:
            customer_code_query = Q(customer_code=str(form.cleaned_data["customer_code"]).strip().lower())
        else:
            customer_code_query = Q()

        if form.cleaned_data["manager_id"]:
            manager_id_query = Q(manager_id=int(form.cleaned_data["manager_id"]))
        else:
            manager_id_query = Q()

        if form.cleaned_data["level"]:
            level_query = Q(level=int(form.cleaned_data["level"]))
        else:
            level_query = Q()

        return UserModel.objects.filter(
            username_query & phone_query & privilege_query & warehouse_query & status_query & customer_code_query & manager_id_query & level_query)
    else:
        raise APIException(convert_serializer_errors(form.errors))


@require_http_methods(["GET"])
def get_user_modal(request):
    try:
        user_data = None
        warehouses = WarehouseVNCache().get()
        privileges = PrivilegeCache().get()
        user_status = UserStatusCache().get()
        if 'id' in request.GET and request.GET["id"]:
            user_data = UserModel.objects.filter(is_staff=1).get(pk=request.GET["id"])
    except Exception as e:
        return JsonResponse({'code': 'error', 'message': str(e)})

    return JsonResponse({'code': 'success', 'message': 'Thành công',
                         'html': render_to_string("auth/user_modal.html", request=request,
                                                  context={'user_data': user_data, 'warehouses': warehouses,
                                                           'user_status': user_status, 'privileges': privileges})})


class UserView(View):
    template_name = 'auth/list.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            warehouses = WarehouseVNCache().get()
            privileges = PrivilegeCache().get()
            user_status = UserStatusCache().get()
            model = filter(request)
            users = model.filter(is_staff=1).all().order_by('-id')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'privileges': privileges, 'warehouses': warehouses,
                           'user_status': user_status})

        return render(request, self.template_name,
                      {'message': self.message, 'privileges': privileges, 'warehouses': warehouses,
                       'user_status': user_status, 'users': users})

    def post(self, request, *args, **kwargs):
        try:
            updated_request = request.POST.copy()
            form = CreateUserForm(updated_request)
            if not form.is_valid():
                raise Exception(convert_serializer_errors(form.errors))

            if 'id' in updated_request and updated_request['id']:
                # Update
                user = UserModel.objects.filter(is_staff=1).get(pk=updated_request['id'])
                if not user:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['staff'])

                if form.cleaned_data["password"] and form.cleaned_data["repeat_password"]:
                    user.set_password(form.cleaned_data["password"])
                elif not form.cleaned_data["password"] and not form.cleaned_data["repeat_password"]:
                    1
                else:
                    raise Exception(ERROR_MESSAGES['blank']['message'] % FIELD_NAME['password'])

                user.username = form.cleaned_data["username"]
                user.phone = form.cleaned_data["phone"]
                user.last_name = form.cleaned_data["last_name"]
                user.first_name = form.cleaned_data["first_name"]
                user.privilege_id = form.cleaned_data["privilege_id"]
                user.warehouse_id = form.cleaned_data["warehouse_id"]
                user.is_active = form.cleaned_data["status"]

                user.save()
            else:
                # Create
                if not form.cleaned_data["password"] or not form.cleaned_data["repeat_password"]:
                    raise Exception(ERROR_MESSAGES['required']['message'] % FIELD_NAME['password'])
                with transaction.atomic():
                    self.data = UserModel.objects.create_user(
                        username=form.cleaned_data["username"], first_name=form.cleaned_data["first_name"],
                        last_name=form.cleaned_data["last_name"], phone=form.cleaned_data["phone"],
                        privilege_id=form.cleaned_data["privilege_id"], warehouse_id=form.cleaned_data["warehouse_id"],
                        customer_code=str(form.cleaned_data["username"]).strip().lower() + '_staff',
                        is_staff=1, password=form.cleaned_data["password"], level=0
                    )
                    BalanceModel.objects.create(user_id=self.data.id, amount=0)
        except Exception as e:
            self.code = 'error'
            if is_already_exists(str(e)):
                self.message = ERROR_MESSAGES['existed']['message'] % FIELD_NAME['username']
            else:
                self.message = str(e)

            return JsonResponse({'code': self.code, 'message': self.message})

        # clear cache
        UserCache().destroy()
        UserByCustomerCodeCache().destroy()
        AllUserCache().destroy()
        return JsonResponse({'code': self.code, 'message': self.message})


class CustomerView(View):
    template_name = 'auth/customers.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        try:
            user_status = UserStatusCache().get()
            user_cache = UserCache().get()
            model = filter(request)
            customers = model.filter(is_staff=0).select_related('balance_user').all().order_by('-id')
        except Exception as e:
            self.code = 'error'
            self.message = str(e)
            return render(request, self.template_name,
                          {'message': self.message, 'user_cache': user_cache, 'user_status': user_status})

        return render(request, self.template_name,
                      {'message': self.message, 'user_cache': user_cache,
                       'user_status': user_status, 'customers': customers})

    def post(self, request, *args, **kwargs):
        try:
            updated_request = request.POST.copy()
            form = CreateCustomerForm(updated_request)
            if not form.is_valid():
                raise Exception(convert_serializer_errors(form.errors))

            customer_code = str(form.cleaned_data["customer_code"]).strip().lower()
            # check customer_code
            customer = UserModel.objects.filter(is_staff=0).filter(customer_code=customer_code).first()
            # print("customer_code repr:", repr(customer_code))
            if 'id' in updated_request and updated_request['id']:
                # Update
                user = UserModel.objects.filter(is_staff=0).get(pk=updated_request['id'])
                print(user.__dict__)
                if not user:
                    raise Exception(ERROR_MESSAGES['not_exist']['message'] % FIELD_NAME['customer'])

                if customer and customer.id != int(updated_request['id']):
                    raise Exception(ERROR_MESSAGES['existed']['message'] % FIELD_NAME['customer_code'])

                if form.cleaned_data["password"] and form.cleaned_data["repeat_password"]:
                    user.set_password(form.cleaned_data["password"])
                elif not form.cleaned_data["password"] and not form.cleaned_data["repeat_password"]:
                    1
                else:
                    raise Exception(ERROR_MESSAGES['blank']['message'] % FIELD_NAME['password'])

                user.username = form.cleaned_data["username"]
                user.customer_code = customer_code
                user.phone = form.cleaned_data["phone"]
                user.last_name = form.cleaned_data["last_name"]
                user.first_name = form.cleaned_data["first_name"]
                user.is_active = form.cleaned_data["status"]
                # user.level = form.cleaned_data["level"]
                user.manager_id = form.cleaned_data["manager_id"]
                user.birthday = form.cleaned_data['birthday']
                user.address = form.cleaned_data['address']

                if form.cleaned_data["price_quotation"] and form.cleaned_data["price_quotation"] > 0:
                    user.price_quotation = form.cleaned_data["price_quotation"]
                else:
                    user.price_quotation = 0

                if form.cleaned_data["exchange_rate"] and form.cleaned_data["exchange_rate"] > 0:
                    user.exchange_rate = form.cleaned_data["exchange_rate"]
                else:
                    user.exchange_rate = None

                if form.cleaned_data["weight_fee"] and form.cleaned_data["weight_fee"] > 0:
                    user.weight_fee = form.cleaned_data["weight_fee"]
                else:
                    user.weight_fee = None

                if form.cleaned_data["payment_handling_fee"] and form.cleaned_data["payment_handling_fee"] > 0:
                    user.payment_handling_fee = form.cleaned_data["payment_handling_fee"]
                else:
                    user.payment_handling_fee = None

                user.save()
            else:
                # Create
                if not form.cleaned_data["password"] or not form.cleaned_data["repeat_password"]:
                    raise Exception(ERROR_MESSAGES['required']['message'] % FIELD_NAME['password'])

                if customer:
                    raise Exception(ERROR_MESSAGES['existed']['message'] % FIELD_NAME['customer_code'])

                if form.cleaned_data["price_quotation"] and form.cleaned_data["price_quotation"] > 0:
                    price_quotation = form.cleaned_data["price_quotation"]
                else:
                    price_quotation = 0

                if form.cleaned_data["exchange_rate"] and form.cleaned_data["exchange_rate"] > 0:
                    exchange_rate = form.cleaned_data["exchange_rate"]
                else:
                    exchange_rate = None

                if form.cleaned_data["weight_fee"] and form.cleaned_data["weight_fee"] > 0:
                    weight_fee = form.cleaned_data["weight_fee"]
                else:
                    weight_fee = None

                if form.cleaned_data["payment_handling_fee"] and form.cleaned_data["payment_handling_fee"] > 0:
                    payment_handling_fee = form.cleaned_data["payment_handling_fee"]
                else:
                    payment_handling_fee = None

                with transaction.atomic():
                    self.data = UserModel.objects.create_user(
                        username=form.cleaned_data["username"], first_name=form.cleaned_data["first_name"],
                        customer_code=customer_code, manager_id=form.cleaned_data["manager_id"],
                        last_name=form.cleaned_data["last_name"], phone=form.cleaned_data["phone"],
                        email=form.cleaned_data["email"], address=form.cleaned_data['address'],
                        privilege_id=None, warehouse_id=None, level=form.cleaned_data["level"],
                        is_staff=0, password=form.cleaned_data["password"], price_quotation=price_quotation,
                        birthday=form.cleaned_data['birthday'], exchange_rate=exchange_rate, weight_fee=weight_fee,
                        payment_handling_fee=payment_handling_fee
                    )
                    BalanceModel.objects.create(user_id=self.data.id, amount=0)
        except Exception as e:
            self.code = 'error'
            if is_already_exists(str(e)):
                self.message = ERROR_MESSAGES['existed']['message'] % FIELD_NAME['username']
            else:
                self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        # clear cache
        CustomerCache().destroy()
        AllUserCache().destroy()
        UserByCustomerCodeCache().destroy()
        return JsonResponse({'code': self.code, 'message': self.message})

    @require_http_methods(["GET"])
    def get_customer_modal(request):
        try:
            user_data = None
            user_cache = UserCache().get()
            user_status = UserStatusCache().get()
            if 'id' in request.GET and request.GET["id"]:
                user_data = UserModel.objects.filter(is_staff=0).get(pk=request.GET["id"])
        except Exception as e:
            return JsonResponse({'code': 'error', 'message': str(e)})

        return JsonResponse({'code': 'success', 'message': 'Thành công',
                             'html': render_to_string("auth/customer_modal.html", request=request,
                                                      context={'user_data': user_data, 'user_cache': user_cache,
                                                               'user_status': user_status})})


class ProfileView(View):
    template_name = 'auth/profile.html'
    code = 'success'
    message = None
    data = None

    def get(self, request, *args, **kwargs):
        current_user = request.user
        return render(request, self.template_name,
                      {'message': self.message, 'current_user': current_user})

    def post(self, request, *args, **kwargs):
        try:
            updated_request = request.POST.copy()
            # print(updated_request)
            if 'type' in updated_request and updated_request['type']:
                if int(updated_request['type']) == 1:
                    form = ProfileForm(updated_request)
                    print(f'form {form}')
                    if not form.is_valid():
                        raise Exception(convert_serializer_errors(form.errors))
                    # Update
                    user = UserModel.objects.get(pk=request.user.id)
                    print(user)
                    if not user:
                        raise Exception(ERROR_MESSAGES['not_exist']['message'] % 'Tài khoản')

                    user.phone = form.cleaned_data["phone"]
                    user.last_name = form.cleaned_data["last_name"]
                    user.first_name = form.cleaned_data["first_name"]
                    user.birthday = form.cleaned_data['birthday']
                    # Add 03.11.2025 - Update email can edit
                    user.email = form.cleaned_data['email']
                    user.save()
                else:
                    form = PasswordChangeForm(request.user, updated_request)
                    if form.is_valid():
                        user = form.save()
                        update_session_auth_hash(request, user)
                    else:
                        raise Exception(convert_serializer_errors(form.errors))
        except Exception as e:
            self.code = 'error'
            if is_already_exists(str(e)):
                self.message = ERROR_MESSAGES['existed']['message'] % FIELD_NAME['username']
            else:
                self.message = str(e)
            return JsonResponse({'code': self.code, 'message': self.message})

        # clear cache
        CustomerCache().destroy()
        AllUserCache().destroy()
        UserByCustomerCodeCache().destroy()
        return JsonResponse({'code': self.code, 'message': self.message})

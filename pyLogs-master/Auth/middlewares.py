from django.shortcuts import redirect
from django.urls import reverse,path
from constants.utility import permission_validator
# Add them 
from django.conf import settings

class PermissionMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response
        # One-time configuration and initialization.

    def __call__(self, request):
        # Code to be executed for each request before
        # the view (and later middleware) are called.
        response = self.get_response(request)

        # #---------------------------------
        # if (
        #     (settings.DEBUG and settings.STATIC_URL and path.startswith(settings.STATIC_URL)) or
        #     (getattr(settings, "MEDIA_URL", None) and path.startswith(settings.MEDIA_URL)) or
        #     path.startswith("/admin/") or
        #     path.startswith("/auth/login") or
        #     path.startswith("/auth/logout")
        # ):
        #     return self.get_response(request)
        # #---------------------------------



        if not request.resolver_match:
            return response

        current_url = request.resolver_match.app_name + ':' + request.resolver_match.url_name
        if current_url not in [':tracking', ':tracking1', ':tracking_content', ':sign_in', ':sign_out', ':register', ':post_register', ':get_forgotpassword',
                               ':post_forgotpassword', 'orders:default', ':profile', 'translate:trans']:
            if request.user.is_authenticated and permission_validator(request.user, current_url):
                return response
            else:
                return redirect(reverse('sign_in'))
        else:
            return response
        # Code to be executed for each request/response after
        # the view is called.

    def process_exception(self, request, exception):
        pass

    def process_template_response(self, request, response):
        pass

from django.views import View
from django.http import JsonResponse
from googletrans import Translator
from constants.constant import MSG


# Create your views here.
class TranslateView(View):
    def get(self, request, *args, **kwargs):
        try:
            str_value = ''
            if 'text' in request.GET and request.GET.get("text"):
                translator = Translator()
                str_value = translator.translate(request.GET.get("text"), dest='vi')
        except Exception as e:
            return JsonResponse({'code': MSG['500']['code'], 'message': str(e)})

        return JsonResponse(
            {'code': MSG['200']['code'], 'message': MSG['200']['message'], 'data': str_value.text})

from django.http import JsonResponse
from service.models import CustomUser, UserToken
from django.shortcuts import render, redirect

EXCLUDED_PATHS = ["/login", "/signup"]

class CustomTokenAuthenticationMiddlware:
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request, *args, **kwds):

        if request.path in EXCLUDED_PATHS or request.path.startswith("/admin/"):
            return self.get_response(request)

        token = request.COOKIES.get("auth_token")
        if not token:
            return redirect("login")
        
        try:
            auth_token = UserToken.objects.filter(token=token).exists()
            if auth_token:
                get_auth_token = UserToken.objects.get(token=token)
                if get_auth_token.token == token:
                    return self.get_response(request)
                else:
                    return redirect("login")
            else:
                return redirect("login")
        except:
            return redirect("login")

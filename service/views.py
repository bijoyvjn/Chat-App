from django.shortcuts import render, redirect
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from .models import *
from django.db.models import Q
from django.views import View
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
import random, string
from django.contrib.auth.mixins import LoginRequiredMixin


class UserLogin(View):
    def get(self, request):
        return render(request, 'loginpage.html')
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        csrfmiddlewaretoken = request.POST.get('csrfmiddlewaretoken')
        # print(username, password, csrfmiddlewaretoken)
        user = authenticate(request, username=username, password=password)
        # print(user)
        if user is not None:
            login(request, user)
            chars = string.ascii_letters + string.digits
            secure_token = "".join(random.choices(chars, k=64))
            print(secure_token)

            if UserToken.objects.filter(user=user).exists():
                UserToken.objects.update(
                    token=secure_token)
            else:
                UserToken.objects.create(
                    user=user,
                    token=secure_token)
            
            response = JsonResponse({"status": "success"})

            response.set_cookie(
                "auth_token",
                secure_token,
                # samesite="Lax", # Prevents CSRF issues
                max_age=1 * 24 * 60 * 60,  # 7 days
            )

            return response
        else:
            return JsonResponse({"status": "error"})


class UserSignup(View):
    def post(self, request):
        sign_username = request.POST.get('username')
        sign_phone = request.POST.get('phone')
        sign_password = request.POST.get('password')
        sign_confirm_password = request.POST.get('confirmpassword')
        print("datas:::::::::", sign_username, sign_phone, sign_password, sign_confirm_password)

        error = {'username_error': '', 'phone_error':'', 'pass_error': '', 'add_pass_error': '', 'data_error': ''}
        error_val = 0
        # username validation
        username_already_check = CustomUser.objects.filter(username = sign_username).exists()
        if username_already_check:
            error['username_error'] = "Username already exists !"
            error_val = 1

        # phone validation 
        if len(sign_phone) < 10 or len(sign_phone) > 12:
            error['phone_error'] = "Phone number not valid !"
            error_val = 1

        # password validation
        if sign_password != sign_confirm_password:
            error['pass_error'] = "passwords not matching !"
            error_val = 1
        else:
            try:
                validate_password(sign_password)
            except ValidationError as e:
                new_pass_error = " ".join(e.messages)
                error['add_pass_error'] = new_pass_error
                error_val = 1

        if error_val == 0:
            try:
                user = CustomUser.objects.create_user(username=sign_username, phone=sign_phone, password=sign_password)
                user.save()
            except Exception as e:
                print(str(e))
                error['data_error'] = 'Something went wrong, Please try again !'
                error_val = 1

        if error_val == 0:
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "failed", "error": error})


class UserLogout(View):
    def get(self, request):
        response = render(request, 'loginpage.html')
        for key in request.COOKIES:
            response.delete_cookie(key)
        logout(request)
        return response


class GetAllChatRooms(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        user = request.user
        data_obj = ChatRoom.objects.filter(Q(user_1__username = user) | Q(user_2__username = user))
        context = {'data': data_obj}
        return render(request, 'chathome.html', context)


class GetAllMessages(View):
    def get(self, request, pk):
        user = request.user
        allchat = ChatRoom.objects.filter(Q(user_1__username = user) | Q(user_2__username = user))
        data_obj = Message.objects.filter(room__uid=pk)
        room_name = ChatRoom.objects.get(uid=pk).name
        companion = ChatRoom.objects.get(uid=pk)
        if companion.user_1 != request.user:
            com = companion.user_1
        else:
            com = companion.user_2
        context = {'data': allchat, 'messages': data_obj, 'comp': com, 'room_id': pk}
        return render(request, 'chathome.html', context)


class MessageSendAjax(View):
    def get(self, request):
        print(request.GET['msg'], request.GET['comp'])

        message = request.GET['msg']
        comp = request.GET['comp']
        current_user = request.user

        room = ChatRoom.objects.filter(Q(user_1__username = current_user, user_2__username = comp)| Q(user_1__username = comp, user_2__username = current_user)).exists()

        if room:
            room = ChatRoom.objects.get(Q(user_1__username = current_user, user_2__username = comp)| Q(user_1__username = comp, user_2__username = current_user))
            room_creation = Message.objects.create(
                sender = CustomUser.objects.get(username = current_user),
                room = room,
                content = message
            )
            if room_creation:
                result = "success"
            else:
                result = "failed"
        else:
            result = "room not available"
        data = {'result': result, 'message': message}
        return JsonResponse(data)


class SearchCaht(View):
    def get(self, request):
        return render(request, 'ChatSearch.html')

    def post(self, request):
        phn = request.POST.get('searchterm')
        user = CustomUser.objects.filter(phone = phn).exists()
        if user:
            user = CustomUser.objects.get(phone = phn)
            return JsonResponse({'status': "success" , "data" : {"name": user.username, "status": user.status}})
        else:
            return JsonResponse({'status':"failed"})


class AddFriend(View):
    def post(self, request):
        user = request.user
        frnd = request.POST.get("frnd")
        frnd = "1212343456"
        
        user_instance = CustomUser.objects.get(username=user)
        frnd_instance = CustomUser.objects.get(phone=frnd)
        print(user_instance, frnd_instance)
        exis = ChatRoom.objects.filter(user_1=user_instance,user_2=frnd_instance).exists()
        print(exis)
        if not exis:
            try:
                ChatRoom.objects.create(user_1=user_instance,user_2=frnd_instance)
                return JsonResponse({"status": "Success","friend": frnd_instance.username})
            except:
                return JsonResponse({"status": "Failed"})
        else:
            return JsonResponse({"status": "Success"})
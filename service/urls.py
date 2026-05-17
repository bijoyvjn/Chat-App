from django.urls import path
from .views import *

urlpatterns =[
    path('', GetAllChatRooms.as_view() , name='all-chats'),
    path('all-messages/<str:pk>', GetAllMessages.as_view() , name='allmessages'),
    path('send-messages', MessageSendAjax.as_view() , name='sendmessages'),
    path('add-friend', AddFriend.as_view() , name='add-friend'),
    
    path('login', UserLogin.as_view() , name='login'),
    path('signup', UserSignup.as_view(), name='signup'),
    path('logout', UserLogout.as_view(), name='logout'),
    path('chat-search', SearchCaht.as_view(), name='chat-search'),
]
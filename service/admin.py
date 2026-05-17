from django.contrib import admin
from .models import *

admin.site.register(CustomUser),
admin.site.register(UserToken),
admin.site.register(ChatRoom),
admin.site.register(Message),


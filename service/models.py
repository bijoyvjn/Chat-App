from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

class CustomUser(AbstractUser):
    Online_Choices = (
        ('Online', 'Online'),
        ('Offline', 'Offline'),
    )
    online_status = models.CharField(max_length=10, choices=Online_Choices, default='Offline')
    last_seen = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    status = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return str(self.username)


class BaseModel(models.Model):
    uid = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    created_at = models.CharField(max_length=50, null=True, blank=True)
    created_by = models.CharField(max_length=50, null=True, blank=True)
    updated_at = models.CharField(max_length=50, null=True, blank=True)
    updated_by = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        abstract = True


class UserToken(models.Model):
    token = models.CharField(max_length=100, null=True, blank=True)
    user = models.ForeignKey('service.CustomUser', on_delete=models.CASCADE, related_name="custtoken", null=True, blank=True)

    def __str__(self):
        return str(self.user)

class ChatRoom(BaseModel):
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    user_1 = models.ForeignKey('service.CustomUser', on_delete=models.SET_NULL, related_name="chatuser1", null=True, blank=True)
    user_2 = models.ForeignKey('service.CustomUser', on_delete=models.SET_NULL, related_name="chatuser2", null=True, blank=True)

    def save(self, *args, **kwargs):
        self.name = str(self.user_1.username)+"-"+str(self.user_2.username)
        super().save(*args, **kwargs)

    def __str__(self):
        return str(self.name)


class Message(BaseModel):
    sender = models.ForeignKey('service.CustomUser', on_delete=models.SET_NULL, null=True, blank=True)
    room = models.ForeignKey('service.ChatRoom', on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return str(self.sender)
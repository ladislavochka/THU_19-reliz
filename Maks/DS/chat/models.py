import os
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
from datetime import timedelta


class Profile(models.Model):
    STATUS_CHOICES = [
        ('online', 'В мережі'),
        ('idle', 'Неактивний'),
        ('dnd', 'Не турбувати'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='online')
    last_seen = models.DateTimeField(default=timezone.now)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    @property
    def effective_status(self):
        if timezone.now() - self.last_seen > timedelta(seconds=10):
            return 'offline'
        return self.status


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        Profile.objects.get_or_create(user=instance)


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    text = models.TextField(blank=True)
    file = models.FileField(upload_to='chat_files/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    @property
    def file_type(self):
        if not self.file:
            return ''
        ext = os.path.splitext(self.file.name)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            return 'image'
        if ext in ['.mp4', '.webm', '.ogg', '.mov']:
            return 'video'
        if ext in ['.mp3', '.wav', '.m4a', '.flac']:
            return 'audio'
        return 'other'

    @property
    def file_name(self):
        return os.path.basename(self.file.name) if self.file else ''

    def __str__(self):
        return f'{self.sender.username} -> {self.receiver.username}: {self.text[:20]}'
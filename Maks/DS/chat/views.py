from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from .models import Message, Profile


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'chat/register.html', {'form': form})


@login_required
def home(request, user_id=None):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.last_seen = timezone.now()
    profile.save(update_fields=['last_seen'])

    users = User.objects.exclude(id=request.user.id)
    for u in users:
        Profile.objects.get_or_create(
            user=u,
            defaults={'last_seen': timezone.now() - timezone.timedelta(minutes=5)}
        )

    selected_user = None
    messages = []

    if user_id:
        selected_user = get_object_or_404(User, id=user_id)
        if request.method == 'POST':
            text = request.POST.get('text', '').strip()
            uploaded_file = request.FILES.get('file')
            if text or uploaded_file:
                Message.objects.create(
                    sender=request.user,
                    receiver=selected_user,
                    text=text,
                    file=uploaded_file
                )
            return redirect('chat_detail', user_id=selected_user.id)

        messages = Message.objects.filter(
            Q(sender=request.user, receiver=selected_user) |
            Q(sender=selected_user, receiver=request.user)
        )

    return render(request, 'chat/index.html', {
        'users': users,
        'selected_user': selected_user,
        'messages': messages,
        'my_status': profile.status,
    })


@login_required
def get_messages_api(request, user_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.last_seen = timezone.now()
    profile.save(update_fields=['last_seen'])

    selected_user = get_object_or_404(User, id=user_id)
    messages = Message.objects.filter(
        Q(sender=request.user, receiver=selected_user) |
        Q(sender=selected_user, receiver=request.user)
    )
    msg_data = [
        {
            'id': msg.id,
            'sender': msg.sender.username,
            'avatar': msg.sender.profile.avatar.url if hasattr(msg.sender, 'profile') and msg.sender.profile.avatar else '',
            'text': msg.text,
            'file_url': msg.file.url if msg.file else '',
            'file_type': msg.file_type,
            'file_name': msg.file_name,
            'timestamp': msg.timestamp.strftime('%H:%M'),
            'is_me': msg.sender == request.user
        }
        for msg in messages
    ]

    users = User.objects.exclude(id=request.user.id)
    statuses = {u.id: u.profile.effective_status for u in users}

    return JsonResponse({'messages': msg_data, 'statuses': statuses})


@login_required
def update_status_api(request):
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['online', 'idle', 'dnd']:
            profile, _ = Profile.objects.get_or_create(user=request.user)
            profile.status = new_status
            profile.last_seen = timezone.now()
            profile.save()
            return JsonResponse({'ok': True, 'status': new_status})
    return JsonResponse({'ok': False}, status=400)


@login_required
def delete_message_api(request, msg_id):
    if request.method == 'POST':
        msg = get_object_or_404(Message, id=msg_id, sender=request.user)
        msg.delete()
        return JsonResponse({'ok': True})
    return JsonResponse({'ok': False}, status=400)


@login_required
def update_profile_api(request):
    if request.method == 'POST':
        new_username = request.POST.get('username', '').strip()
        if new_username and new_username != request.user.username:
            if User.objects.filter(username=new_username).exists():
                return JsonResponse({'ok': False, 'error': 'Цей нікнейм вже зайнятий'}, status=400)
            request.user.username = new_username
            request.user.save()

        profile, _ = Profile.objects.get_or_create(user=request.user)
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
            profile.save()

        return JsonResponse({'ok': True})
    return JsonResponse({'ok': False}, status=400)
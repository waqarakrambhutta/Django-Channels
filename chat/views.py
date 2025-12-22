from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Message

def lobby_view(request):
    if request.method == 'POST':
        nickname = request.POST.get('nickname')
        if nickname:
            request.session['nickname'] = nickname
            return redirect('user_list')
    return render(request, 'chat/lobby.html')

def user_list_view(request):
    nickname = request.session.get('nickname')
    if not nickname:
        return redirect('lobby')
    
    # In a real anonymous app, we might show "active" users from cache or just recent messages
    # For this demo, let's just show a list of recent unique senders/receivers
    recent_users = Message.objects.values_list('sender', flat=True).distinct()
    return render(request, 'chat/user_list.html', {
        'nickname': nickname,
        'recent_users': recent_users
    })

def chat_room_view(request, username):
    nickname = request.session.get('nickname')
    if not nickname:
        return redirect('lobby')
    
    other_user = username
    
    # Get message history
    messages_history = Message.objects.filter(
        (Q(sender=nickname) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=nickname))
    ).order_by('timestamp')
    
    return render(request, 'chat/chat_room.html', {
        'nickname': nickname,
        'other_user': other_user,
        'messages_history': messages_history
    })

def logout_view(request):
    request.session.flush()
    return redirect('lobby')

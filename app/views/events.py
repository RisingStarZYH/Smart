from flask import session, request
from flask_socketio import emit, join_room, leave_room
from app import socketio
import eventlet
from app.globals import online_users
from app.views.bot_helpers import (
    handle_bot_response, handle_movie_response, handle_music_response,
    handle_music_search, handle_weather_response, handle_qr_login_request,
    get_current_time, get_users_in_room
)
from config import Config

BOT_NAMES = ['成小理', '音乐一下', '电影爱好者', '天气播报员', '新闻速递', '小视频分享']

@socketio.on('connect')
def handle_connect():
    # Check if this is a chat session
    if 'nickname' in session and 'server' in session:
        server = session['server']
        nickname = session['nickname']
        room = server
        
        join_room(room)
        
        # Initialize server storage if not exists
        if server not in online_users:
            online_users[server] = {}
            # Re-add bots
            for i, name in enumerate(BOT_NAMES):
                online_users[server][f'bot_{i}'] = {'nickname': name}
            
        # Add user
        online_users[server][request.sid] = {'nickname': nickname}
        
        # Broadcast system message: User joined
        emit('message', {
            'type': 'system',
            'content': f'欢迎 {nickname} 加入 {server} 聊天室',
            'timestamp': get_current_time()
        }, room=room)
        
        # Broadcast updated user list
        emit('update_users', get_users_in_room(server), room=room)
    else:
        # Allow connection for other pages (like collection) without joining a chat room
        pass

@socketio.on('disconnect')
def handle_disconnect():
    if 'nickname' in session and 'server' in session:
        server = session['server']
        nickname = session['nickname']
        room = server
        
        # Remove user
        if server in online_users and request.sid in online_users[server]:
            del online_users[server][request.sid]
            
        leave_room(room)
        
        # Broadcast system message: User left
        emit('message', {
            'type': 'system',
            'content': f'{nickname} 离开了聊天室',
            'timestamp': get_current_time()
        }, room=room)
        
        # Broadcast updated user list
        emit('update_users', get_users_in_room(server), room=room)

@socketio.on('send_message')
def handle_message(data):
    if 'nickname' not in session or 'server' not in session:
        return
        
    server = session['server']
    nickname = session['nickname']
    content = data.get('content')
    
    if not content:
        return

    # Broadcast message
    emit('message', {
        'type': 'user',
        'nickname': nickname,
        'content': content,
        'timestamp': get_current_time(),
        'is_me': False # Frontend will decide based on name
    }, room=server)
    
    # Check for bot mention (Cheng Xiaoli)
    if '@成小理' in content:
        eventlet.spawn(handle_bot_response, server, content, nickname)
        
    # Check for Movie Bot (@电影)
    if content.startswith('@电影'):
        eventlet.spawn(handle_movie_response, server, content)

    # Check for Music Bot (@音乐一下)
    if content.strip() == '@音乐一下':
        eventlet.spawn(handle_music_response, server)

    # Check for Music Search (点歌)
    if content.startswith('点歌'):
        song_name = content[2:].strip().lstrip('+').strip()
        if song_name:
            eventlet.spawn(handle_music_search, server, song_name)

    # Check for Weather Bot (@天气)
    if content.startswith('@天气'):
        city = content[3:].strip()
        if city:
            eventlet.spawn(handle_weather_response, server, city)
        else:
             socketio.emit('message', {
                'type': 'user',
                'nickname': '天气播报员',
                'content': "请指定查询城市，例如：@天气 长沙",
                'timestamp': get_current_time(),
                'is_me': False
            }, room=server)

    # Check for Login Command (@登录)
    if content.strip() == '@登录':
        eventlet.spawn(handle_qr_login_request, server)

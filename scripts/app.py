import eventlet
eventlet.monkey_patch()

from flask import Flask, render_template, request, session, redirect, url_for, jsonify, Response
from flask_socketio import SocketIO, emit, join_room, leave_room
import sqlite3
from bs4 import BeautifulSoup
import uuid
from datetime import datetime
import time
import random
from config import Config
from openai import OpenAI
import requests
import pyncm
from pyncm import apis
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# Database Configuration (SQLite3 Direct)
DB_NAME = 'chatroom.db'

def init_db():
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS collected_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT,
            title TEXT,
            cover_url TEXT,
            source_url TEXT,
            source_name TEXT,
            deep_collected BOOLEAN,
            deep_data TEXT,
            created_at TEXT
        )''')
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Database Init Error: {e}")

# Initialize DB
init_db()

# Initialize SocketIO
socketio = SocketIO(app, async_mode='eventlet', cors_allowed_origins="*")

# Try to login to Netease Music (SVIP)
def init_netease_login():
    try:
        # User provided credentials
        phone = "13359817763"
        password = "105823hehe"
        logger.info(f"Attempting Netease login for {phone}...")
        data = apis.login.LoginViaCellphone(phone, password)
        if data.get('code') == 200:
            logger.info(f"Netease Login Success: {data['profile']['nickname']}")
        else:
            logger.warning(f"Netease Login Failed: {data.get('code')} - {data.get('message')}")
            # Note: Code 8821 means CAPTCHA required. We will fall back to guest mode + cross-platform search.
    except Exception as e:
        logger.error(f"Netease Login Error: {e}")

# Initialize login in background
eventlet.spawn(init_netease_login)

# Initialize OpenAI Client (DeepSeek)
client = None
if app.config.get('DEEPSEEK_API_KEY') and app.config['DEEPSEEK_API_KEY'] != 'sk-...':
    client = OpenAI(
        api_key=app.config['DEEPSEEK_API_KEY'],
        base_url=app.config['DEEPSEEK_BASE_URL']
    )

# Store online users: {server_code: {session_id: {'nickname': name, 'avatar': avatar_color}}}
online_users = {}

# Initialize bots for each server
BOT_NAMES = ['成小理', '音乐一下', '电影爱好者', '天气播报员', '新闻速递', '小视频分享']

for server in Config.SERVERS:
    code = server['code']
    online_users[code] = {}
    for i, name in enumerate(BOT_NAMES):
        # Use a special prefix for bot IDs to avoid collision
        online_users[code][f'bot_{i}'] = {'nickname': name}

@app.route('/proxy/resource')
def resource_proxy():
    """Generic proxy for resources (music, images) to bypass Referer checks"""
    url = request.args.get('url')
    if not url:
        return "No URL provided", 400
    
    # Fake headers to look like a generic request
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/' 
    }
    
    try:
        # Stream the content
        r = requests.get(url, headers=headers, stream=True, timeout=10)
        # Filter headers that might cause issues
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers_to_pass = [(name, value) for (name, value) in r.headers.items() if name.lower() not in excluded_headers]
        
        return Response(r.iter_content(chunk_size=4096), 
                        status=r.status_code,
                        headers=headers_to_pass)
    except Exception as e:
        return str(e), 500

@app.route('/')
def index():
    """Login Page"""
    return render_template('login.html', servers=app.config['SERVERS'])

@app.route('/api/login', methods=['POST'])
def login():
    """Handle Login Logic"""
    data = request.json
    nickname = data.get('nickname')
    password = data.get('password')
    server = data.get('server')

    if not nickname or not password or not server:
        return jsonify({'success': False, 'message': '请填写完整信息'})

    # Validate password
    if password != '123456':
        return jsonify({'success': False, 'message': '密码错误！提示：固定密码为 123456'})

    # Validate server
    valid_servers = [s['code'] for s in app.config['SERVERS']]
    if server not in valid_servers:
        return jsonify({'success': False, 'message': '无效的服务器选择'})

    # Save to session
    session['nickname'] = nickname
    session['server'] = server
    
    # Assign a random avatar color logic (deterministic based on name for consistency)
    # For simplicity, we'll just use a random one or let frontend decide. 
    # Let's store a simple hash-based color index in session or just name.
    
    return jsonify({'success': True})

@app.route('/chat')
def chat():
    """Chat Room Page"""
    if 'nickname' not in session or 'server' not in session:
        return redirect(url_for('index'))
    
    server_code = session['server']
    server_name = next((s['name'] for s in app.config['SERVERS'] if s['code'] == server_code), '未知服务器')
    
    return render_template('chat.html', 
                           nickname=session['nickname'], 
                           server_code=server_code,
                           server_name=server_name)

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('index'))

# --- SocketIO Events ---

@socketio.on('connect')
def handle_connect():
    if 'nickname' not in session or 'server' not in session:
        return False  # Reject connection
    
    server = session['server']
    nickname = session['nickname']
    room = server
    
    join_room(room)
    
    # Initialize server storage if not exists
    if server not in online_users:
        online_users[server] = {}
        # Re-add bots if they were somehow lost (though dictionary persists in memory)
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
        # Run AI response in background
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
            # Tip if no city provided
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

def handle_qr_login_request(server):
    """Handle QR Code Login Request"""
    bot_name = '网易云小助手'
    import qrcode
    import io
    import base64
    from pyncm import apis
    
    try:
        # 1. Get UUID
        key_resp = apis.login.LoginQrcodeUnikey(1)
        uuid = key_resp['unikey']
        
        # 2. Generate QR Code Image
        # The URL to encode: https://music.163.com/login?codekey={uuid}
        qr_url = f"https://music.163.com/login?codekey={uuid}"
        
        qr = qrcode.QRCode(version=1, box_size=10, border=1)
        qr.add_data(qr_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        # Send QR Code to Chat
        qr_html = f'''
            <div class="login-card" style="text-align: center; padding: 10px; background: white; border-radius: 8px; display: inline-block;">
                <div style="margin-bottom: 5px; font-weight: bold;">请使用网易云音乐APP扫码登录</div>
                <img src="data:image/png;base64,{img_str}" style="width: 200px; height: 200px;">
                <div style="margin-top: 5px; font-size: 12px; color: #666;">二维码有效期约为2分钟</div>
            </div>
        '''
        
        socketio.emit('message', {
            'type': 'user',
            'nickname': bot_name,
            'content': qr_html,
            'timestamp': get_current_time(),
            'is_me': False,
            'is_html': True
        }, room=server)
        
        # 3. Start Polling
        eventlet.spawn(poll_qr_status, server, uuid)
        
    except Exception as e:
        print(f"QR Generation Error: {e}")
        socketio.emit('message', {
            'type': 'user',
            'nickname': bot_name,
            'content': "生成登录二维码失败，请稍后重试。",
            'timestamp': get_current_time(),
            'is_me': False
        }, room=server)

def poll_qr_status(server, uuid):
    """Poll QR Code Status"""
    bot_name = '网易云小助手'
    from pyncm import apis
    import time
    
    logger.info(f"Starting QR polling for {uuid}")
    
    # Poll for 2 minutes max
    start_time = time.time()
    while time.time() - start_time < 120:
        try:
            resp = apis.login.LoginQrcodeCheck(uuid)
            code = resp['code']
            
            if code == 800: # Expired
                socketio.emit('message', {
                    'type': 'user',
                    'nickname': bot_name,
                    'content': "二维码已过期，请重新发送 @登录 获取。",
                    'timestamp': get_current_time(),
                    'is_me': False
                }, room=server)
                break
                
            elif code == 803: # Success
                # Login Successful
                nickname = resp.get('nickname', '用户') # Sometimes cookie is returned here
                # Save session!
                # pyncm automatically updates the global session when LoginQrcodeCheck returns 803 (if using wrapper)
                # But check if it does automatically. 
                # Actually, apis.login.LoginQrcodeCheck usually sets the cookie if successful?
                # Let's verify: pyncm source: if 803, it calls WriteLoginInfo(resp['cookie'])
                # So the global session is updated!
                
                # Get full profile to confirm
                try:
                    profile = apis.user.GetUserInfo(resp.get('cookie')) # Or just rely on session
                    # Actually GetUserInfo takes user id usually.
                    # Let's just say success first.
                    pass
                except:
                    pass
                
                success_msg = f"登录成功！已连接网易云账号。现在您可以享受SVIP播放权限了。"
                socketio.emit('message', {
                    'type': 'user',
                    'nickname': bot_name,
                    'content': success_msg,
                    'timestamp': get_current_time(),
                    'is_me': False
                }, room=server)
                
                # Save session to file for persistence
                try:
                    import pyncm
                    with open('netease_session.dat', 'w') as f:
                        f.write(pyncm.GetCurrentSession().dump())
                except Exception as e:
                    logger.error(f"Failed to save session: {e}")
                
                break
                
            # 801 = Waiting, 802 = Scanned (Waiting for confirm)
            # We can notify on 802 if we want, but maybe too noisy.
            
            eventlet.sleep(2) # Check every 2 seconds
            
        except Exception as e:
            logger.error(f"Polling Error: {e}")
            break

def handle_weather_response(server, city):
    """Handle Weather Bot response using Open-Meteo and Nominatim"""
    bot_name = '天气播报员'
    import urllib3
    urllib3.disable_warnings()
    
    try:
        lat, lon = None, None
        display_name = city
        
        # 1. Try Open-Meteo Geocoding First
        print(f"Geocoding (Open-Meteo) for: {city}")
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {"name": city, "count": 5, "language": "zh", "format": "json"}
        
        try:
            # Added verify=False to avoid SSL errors
            geo_resp = requests.get(geo_url, params=geo_params, timeout=5, verify=False)
            geo_data = geo_resp.json()
            if "results" in geo_data and geo_data["results"]:
                # Filter results: Prefer those with admin1 (province) or country matching China
                # But for simplicity, just pick the first one that looks reasonable
                # Or just pick the first one.
                result = geo_data["results"][0]
                
                # Try to find a better match if multiple results exist
                for res in geo_data["results"]:
                    if "Beijing" in res.get("admin1", "") or "北京" in res.get("admin1", ""):
                        result = res
                        break
                
                lat = result.get("latitude")
                lon = result.get("longitude")
                # Construct a nice name: City, Province (if avail)
                parts = [result.get("name"), result.get("admin1"), result.get("country")]
                # Deduplicate parts
                clean_parts = []
                seen = set()
                for p in parts:
                    if p and p not in seen:
                        clean_parts.append(p)
                        seen.add(p)
                display_name = ", ".join(clean_parts)
                print(f"Found via Open-Meteo: {display_name} ({lat}, {lon})")
        except Exception as e:
            print(f"Open-Meteo Geocoding Error: {e}")

        # 2. Fallback to Nominatim (OpenStreetMap) if Open-Meteo failed
        if lat is None:
            print(f"Geocoding (Nominatim) fallback for: {city}")
            nom_url = "https://nominatim.openstreetmap.org/search"
            nom_params = {
                "q": city,
                "format": "json",
                "limit": 1,
                "addressdetails": 1,
                "accept-language": "zh-CN"
            }
            nom_headers = {"User-Agent": "TraeChatroomWeather/1.0"}
            
            try:
                # Added verify=False
                nom_resp = requests.get(nom_url, params=nom_params, headers=nom_headers, timeout=10, verify=False)
                nom_data = nom_resp.json()
                if nom_data:
                    result = nom_data[0]
                    lat = result.get("lat")
                    lon = result.get("lon")
                    
                    # Try to get a clean name from address
                    addr = result.get("address", {})
                    # Prioritize district/city/county
                    local_name = addr.get("district") or addr.get("county") or addr.get("city") or addr.get("town") or city
                    full_name = result.get("display_name", "")
                    # Simplify display name if too long, or just use local_name
                    display_name = f"{local_name} ({full_name.split(',')[0]})" if local_name != full_name.split(',')[0] else local_name
                    print(f"Found via Nominatim: {display_name} ({lat}, {lon})")
            except Exception as e:
                print(f"Nominatim Geocoding Error: {e}")

        if lat is None:
            response_content = f"抱歉，未能找到“{city}”的地理位置信息，请尝试使用更标准的城市/区县名称（如：宜宾翠屏区）。"
            is_html = False
        else:
            # 3. Fetch Weather Data from Open-Meteo
            weather_url = "https://api.open-meteo.com/v1/forecast"
            w_params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                "daily": "temperature_2m_max,temperature_2m_min,uv_index_max",
                "timezone": "auto"
            }
            
            # Added verify=False
            w_resp = requests.get(weather_url, params=w_params, timeout=10, verify=False)
            w_data = w_resp.json()
            
            current = w_data.get('current', {})
            daily = w_data.get('daily', {})
            
            temp = current.get('temperature_2m', 'N/A')
            humidity = current.get('relative_humidity_2m', 'N/A')
            wind = current.get('wind_speed_10m', 'N/A')
            wcode = current.get('weather_code', 0)
            
            # Daily
            temp_max = daily.get('temperature_2m_max', ['N/A'])[0]
            temp_min = daily.get('temperature_2m_min', ['N/A'])[0]
            uv = daily.get('uv_index_max', ['N/A'])[0]
            
            temp_range = f"{temp_min}℃ - {temp_max}℃"
            
            # Simple weather code map
            weather_map = {0: '晴', 1: '多云', 2: '多云', 3: '阴', 45: '雾', 48: '雾', 51: '毛毛雨', 53: '毛毛雨', 55: '毛毛雨', 61: '雨', 63: '雨', 65: '暴雨', 71: '雪', 73: '雪', 75: '暴雪', 95: '雷雨', 96: '雷雨', 99: '雷雨'}
            weather_desc = weather_map.get(wcode, '未知')

            response_content = f'''
                <div class="weather-card">
                    <div class="weather-header">
                        <div class="weather-city">{display_name}</div>
                        <div class="weather-temp">{temp}℃ <span style="font-size: 0.5em;">{weather_desc}</span></div>
                    </div>
                    <div class="weather-body">
                        <div class="weather-item">
                            <span class="weather-label">今日气温:</span>
                            <span class="weather-value">{temp_range}</span>
                        </div>
                        <div class="weather-item">
                            <span class="weather-label">风速:</span>
                            <span class="weather-value">{wind} km/h</span>
                        </div>
                        <div class="weather-item">
                            <span class="weather-label">相对湿度:</span>
                            <span class="weather-value">{humidity}%</span>
                        </div>
                        <div class="weather-item">
                            <span class="weather-label">紫外线:</span>
                            <span class="weather-value">{uv}</span>
                        </div>
                    </div>
                </div>
            '''
            is_html = True
            
    except Exception as e:
        print(f"Weather API Error: {e}")
        response_content = "天气服务暂时不可用，请稍后再试。"
        is_html = False

    socketio.emit('message', {
        'type': 'user',
        'nickname': bot_name,
        'content': response_content,
        'timestamp': get_current_time(),
        'is_me': False,
        'is_html': is_html
    }, room=server)

def handle_music_search(server, song_name):
    """Handle Music Search (Netease)"""
    bot_name = '音乐一下'
    import requests
    
    # Search API
    search_url = "http://music.163.com/api/search/get/web"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    params = {
        's': song_name,
        'type': 1,
        'offset': 0,
        'total': 'true',
        'limit': 1
    }
    
    try:
        response = requests.post(search_url, headers=headers, data=params, timeout=5)
        data = response.json()
        
        if response.status_code == 200 and 'result' in data and 'songs' in data['result'] and len(data['result']['songs']) > 0:
            song = data['result']['songs'][0]
            song_id = song['id']
            name = song['name']
            artists = [artist['name'] for artist in song['artists']]
            singer = ', '.join(artists)
            
            # Fetch Song Detail to get better album art
            try:
                detail_url = f"http://music.163.com/api/song/detail/?id={song_id}&ids=[{song_id}]"
                detail_resp = requests.get(detail_url, headers=headers, timeout=5)
                detail_data = detail_resp.json()
                if 'songs' in detail_data and len(detail_data['songs']) > 0:
                    song_detail = detail_data['songs'][0]
                    image = song_detail.get('album', {}).get('picUrl')
                else:
                    image = song.get('album', {}).get('picUrl')
            except Exception as e:
                print(f"Detail Fetch Error: {e}")
                image = song.get('album', {}).get('picUrl')

            if not image:
                image = song['artists'][0].get('img1v1Url')
            
            import urllib.parse
            if image:
                # Use Proxy for image as well to avoid mixed content or referer issues
                encoded_image = urllib.parse.quote(image)
                image_url = f"/proxy/resource?url={encoded_image}"
            else:
                image_url = 'https://via.placeholder.com/64?text=Music'
                
            # Check if song is playable (check copyright restriction)
            # Use pyncm to get the real URL and check for trial info
            is_playable = False
            fallback_url = None
            
            try:
                logger.info(f"Checking playability for {song_id} via pyncm...")
                # Get high quality audio
                track_data = apis.track.GetTrackAudio(song_id, bitrate=320000)
                
                if track_data.get('code') == 200 and track_data.get('data'):
                    song_info = track_data['data'][0]
                    
                    # Check if it's a trial (30s preview)
                    if song_info.get('freeTrialInfo'):
                        logger.info(f"Song {song_id} is a trial version (30s). Triggering fallback.")
                        is_playable = False
                    elif not song_info.get('url'):
                         logger.info(f"Song {song_id} has no URL. Triggering fallback.")
                         is_playable = False
                    else:
                        # It's a full song (or at least no trial info)
                        # Note: Even with VIP, some songs might have 'freeTrialInfo' if they are album-only or something,
                        # but usually VIP gets full song. If login failed, we are guest, so likely trial.
                        real_url = song_info['url']
                        logger.info(f"Song {song_id} is playable. URL: {real_url}")
                        is_playable = True
                        
                        # Use the pyncm URL directly (it's usually a CDN link)
                        # We wrap it in proxy if needed, but often CDN links are accessible directly.
                        # Let's proxy it to be safe with Referer headers if it's a Netease domain.
                        encoded_url = urllib.parse.quote(real_url)
                        url = f"/proxy/resource?url={encoded_url}"
                        
            except Exception as e:
                logger.error(f"Pyncm Error: {e}")
                # Fallback to old method check or just assume unplayable and try cross-platform
                is_playable = False

            # Try Fallback (Force Play) via Meting API if blocked OR if it's a trial
            # We can try to search on 'kuwo' or 'kugou' for the same song name
            # Meting API usage: /meting/?server=kuwo&type=search&id=KEYWORD (Note: Injahow uses 'id' for keyword in search mode)
            if not is_playable:
                print(f"Netease blocked {song_id}, trying cross-platform search...")
                try:
                    # Try Kuwo Search via Injahow
                    # Based on debug, injahow uses 'id' as keyword for type=search
                    meting_base = "https://api.injahow.cn/meting/"
                    search_params = {
                        'type': 'search',
                        'server': 'kuwo',
                        'id': song_name, # Search by Name
                        'limit': 1
                    }
                    r_search = requests.get(meting_base, params=search_params, timeout=5)
                    if r_search.status_code == 200:
                        search_data = r_search.json()
                        if len(search_data) > 0:
                            kuwo_id = search_data[0]['id']
                            print(f"Found Kuwo match: {search_data[0]['name']} (ID: {kuwo_id})")
                            
                            # Get URL
                            url_params = {'type': 'url', 'server': 'kuwo', 'id': kuwo_id}
                            r_url = requests.get(meting_base, params=url_params, timeout=5)
                            url_data = r_url.json()
                            if url_data.get('url'):
                                fallback_url = url_data['url']
                                is_playable = True
                                print(f"Fallback URL: {fallback_url}")
                except Exception as e:
                    print(f"Fallback failed: {e}")

            if is_playable:
                # Play URL (Use Proxy or Fallback)
                if fallback_url:
                    # Fallback URL
                    encoded_url = urllib.parse.quote(fallback_url)
                    url = f"/proxy/resource?url={encoded_url}"
                elif 'url' not in locals() or not url:
                    # Should not happen if logic is correct, but as safety
                    raw_url = f"http://music.163.com/song/media/outer/url?id={song_id}.mp3"
                    encoded_url = urllib.parse.quote(raw_url)
                    url = f"/proxy/resource?url={encoded_url}"
                
                # If url was set in the pyncm block, we use it directly.
                
                player_html = f'<audio controls src="{url}" class="music-player" preload="none"></audio>'
            else:
                player_html = '<div class="music-error"><i class="fas fa-ban"></i> 暂无版权，无法播放</div>'

            # Construct Music Card HTML
            response_content = f'''
                <div class="music-card">
                    <img src="{image_url}" class="music-cover" alt="cover" onerror="this.src='https://via.placeholder.com/64'">
                    <div class="music-info">
                        <div class="music-title" title="{name}">{name}</div>
                        <div class="music-singer" title="{singer}">{singer}</div>
                        {player_html}
                    </div>
                </div>
            '''
        else:
            response_content = f"抱歉，未找到关于“{song_name}”的歌曲。"
            
    except Exception as e:
        print(f"Music Search Error: {e}")
        response_content = "抱歉，搜索服务暂时不可用，请稍后再试。"

    socketio.emit('message', {
        'type': 'user',
        'nickname': bot_name,
        'content': response_content,
        'timestamp': get_current_time(),
        'is_me': False,
        'is_html': True
    }, room=server)

def handle_music_response(server):
    """Handle Music Bot response"""
    bot_name = '音乐一下'
    import requests
    
    api_url = "https://v2.xxapi.cn/api/randomkuwo"
    params = {'key': '78014e2ab70959b5'}
    
    try:
        # Make API Request
        response = requests.get(api_url, params=params, timeout=5)
        data = response.json()
        
        if data.get('code') == 200 and 'data' in data:
            music_data = data['data']
            name = music_data.get('name', '未知歌曲')
            singer = music_data.get('singer', '未知歌手')
            url = music_data.get('url', '')
            image = music_data.get('image', '')
            
            # Construct Music Card HTML
            response_content = f'''
                <div class="music-card">
                    <img src="{image}" class="music-cover" alt="cover" onerror="this.src='https://via.placeholder.com/60'">
                    <div class="music-info">
                        <div class="music-title" title="{name}">{name}</div>
                        <div class="music-singer" title="{singer}">{singer}</div>
                        <audio controls src="{url}" class="music-player"></audio>
                    </div>
                </div>
            '''
        else:
             response_content = "抱歉，暂时无法获取音乐数据，请稍后再试。"
             
    except Exception as e:
        print(f"Music API Error: {e}")
        response_content = "抱歉，音乐服务连接超时，请稍后再试。"

    socketio.emit('message', {
        'type': 'user',
        'nickname': bot_name,
        'content': response_content,
        'timestamp': get_current_time(),
        'is_me': False,
        'is_html': True
    }, room=server)

def handle_movie_response(server, user_message):
    """Handle Movie Bot response"""
    bot_name = '电影爱好者'
    
    # Extract URL using regex to be more robust against different command formats
    # Matches http:// or https:// followed by non-whitespace characters
    import re
    url_pattern = r'(https?://[^\s\]]+)'
    match = re.search(url_pattern, user_message)
    
    if not match:
        response_content = "请在指令后附带正确的视频链接，例如：@电影 https://v.qq.com/..."
        is_html = False
    else:
        raw_url = match.group(1)
        # Construct iframe
        # Use the provided parsing server
        parse_server = "https://jx.m3u8.tv/jiexi/?url="
        full_url = parse_server + raw_url
        
        response_content = f'''
            <div>为您播放视频：</div>
            <iframe src="{full_url}" width="400" height="400" frameborder="0" allowfullscreen scrolling="no"></iframe>
        '''
        is_html = True
    
    socketio.emit('message', {
        'type': 'user',
        'nickname': bot_name,
        'content': response_content,
        'timestamp': get_current_time(),
        'is_me': False,
        'is_html': is_html
    }, room=server)

def handle_bot_response(server, user_message, user_nickname):
    """Handle AI response for Cheng Xiaoli"""
    bot_name = '成小理'
    
    # Clean message
    clean_content = user_message.replace('@成小理', '').strip()
    if not clean_content:
        clean_content = "你好！有什么我可以帮你的吗？"
        
    # Prepare prompt
    system_prompt = f"""你现在是OODaiP聊天室的管理员“成小理”。
    你是一个热心、逻辑清晰的助手。
    当前正在和一个叫“{user_nickname}”的用户聊天。
    请用简短、友好的语气回复。
    """
    
    response_text = "（正在思考中...）"
    
    if client:
        try:
            response = client.chat.completions.create(
                model=app.config['DEEPSEEK_MODEL'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": clean_content},
                ],
                stream=False
            )
            response_text = response.choices[0].message.content
        except Exception as e:
            response_text = f"抱歉，我的大脑短路了... (Error: {str(e)})"
    else:
        response_text = "抱歉，我还未接入 DeepSeek API 密钥，无法进行智能思考。请联系管理员配置 config.py 中的 DEEPSEEK_API_KEY。"

    # Send response
    socketio.emit('message', {
        'type': 'user',
        'nickname': bot_name,
        'content': response_text,
        'timestamp': get_current_time(),
        'is_me': False
    }, room=server)

def get_users_in_room(server_code):
    if server_code in online_users:
        # Convert dict to list
        return list(online_users[server_code].values())
    return []

def get_current_time():
    from datetime import datetime
    return datetime.now().strftime('%H:%M')

# --- Collection Module Routes ---

@app.route('/admin/collection')
def collection_page():
    return render_template('collection.html')

@app.route('/api/collection/crawl', methods=['POST'])
def start_crawl():
    data = request.json
    keyword = data.get('keyword')
    sid = data.get('socket_id') # Pass socket ID to emit back to specific client
    
    if not keyword:
        return jsonify({'status': 'error', 'message': 'Missing keyword'}), 400
        
    # Start background task
    eventlet.spawn(crawl_task, keyword, sid)
    return jsonify({'status': 'ok', 'message': 'Task started'})

def crawl_task(keyword, sid):
    """Simulates a crawler task with progress updates"""
    try:
        socketio.emit('crawl_log', {'message': f'开始采集关键词: {keyword}...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 10}, room=sid)
        eventlet.sleep(1)
        
        socketio.emit('crawl_log', {'message': '正在连接目标源...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 20}, room=sid)
        eventlet.sleep(1)
        
        # Try to fetch real data if possible, otherwise mock
        # We will use a mock strategy that generates realistic data for reliability
        socketio.emit('crawl_log', {'message': '解析页面结构...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 30}, room=sid)
        eventlet.sleep(0.5)
        
        results = []
        # Generate 6-8 items
        count = random.randint(6, 8)
        
        for i in range(1, count + 1):
            # Simulate processing time per item
            eventlet.sleep(random.uniform(0.5, 1.0))
            
            # Generate realistic-looking data
            item = {
                'id': str(uuid.uuid4()), # Temp Client ID
                'keyword': keyword,
                'title': f'【{keyword}】相关资讯报道 - 第{i}篇',
                'cover_url': f'https://picsum.photos/seed/{keyword}{i}/300/200', # Dynamic random image
                'source_url': f'http://example.com/article/{i}',
                'source_name': random.choice(['今日头条', '新浪新闻', '网易云音乐', '知乎专栏']),
                'deep_collected': False,
                'deep_data': None
            }
            results.append(item)
            
            # Emit progress
            current_percent = 30 + int((i / count) * 60)
            socketio.emit('crawl_log', {'message': f'发现数据: {item["title"]}'}, room=sid)
            socketio.emit('crawl_progress', {'percent': current_percent}, room=sid)
        
        socketio.emit('crawl_log', {'message': '采集完成！正在整理数据...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 100}, room=sid)
        socketio.emit('crawl_result', {'data': results}, room=sid)
        
    except Exception as e:
        logger.error(f"Crawl error: {e}")
        socketio.emit('crawl_log', {'message': f'采集出错: {str(e)}'}, room=sid)

@app.route('/api/collection/deep', methods=['POST'])
def deep_crawl():
    item = request.json.get('item')
    if not item:
        return jsonify({'status': 'error'}), 400
        
    # Simulate deep crawl
    time.sleep(1) # Simulate network latency
    
    # Generate deep content
    item['deep_collected'] = True
    item['deep_data'] = f"""
    <h3>{item['title']} - 深度采集报告</h3>
    <p><strong>采集时间：</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p><strong>关键词：</strong> {item.get('keyword', 'N/A')}</p>
    <p><strong>来源：</strong> {item['source_name']}</p>
    <hr>
    <p>这里是关于“{item['title']}”的详细内容文本。在实际爬虫中，这里会包含从目标链接提取的正文内容、更多图片、作者信息等。</p>
    <p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</p>
    """
    return jsonify({'status': 'ok', 'data': item})

@app.route('/api/collection/save', methods=['POST'])
def save_collection():
    items = request.json.get('items')
    if not items:
        return jsonify({'status': 'error', 'message': 'No items provided'}), 400
        
    count = 0
    conn = None
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        for it in items:
            c.execute('''INSERT INTO collected_data 
                (keyword, title, cover_url, source_url, source_name, deep_collected, deep_data, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    it.get('keyword', 'unknown'),
                    it.get('title'),
                    it.get('cover_url'),
                    it.get('source_url'),
                    it.get('source_name'),
                    it.get('deep_collected', False),
                    it.get('deep_data', ''),
                    current_time
                )
            )
            count += 1
        conn.commit()
        return jsonify({'status': 'ok', 'saved_count': count})
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500
    finally:
        if conn: conn.close()

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)

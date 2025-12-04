import eventlet
from flask import current_app
from app import socketio
from app.globals import online_users
from flask_socketio import emit
import requests
import logging
import urllib.parse
from datetime import datetime
from openai import OpenAI
import pyncm
from pyncm import apis
import qrcode
import io
import base64
import re
import time

logger = logging.getLogger(__name__)

def get_current_time():
    return datetime.now().strftime('%H:%M')

def get_users_in_room(server_code):
    if server_code in online_users:
        return list(online_users[server_code].values())
    return []

def init_netease_login():
    try:
        phone = "13359817763"
        password = "105823hehe"
        logger.info(f"Attempting Netease login for {phone}...")
        data = apis.login.LoginViaCellphone(phone, password)
        if data.get('code') == 200:
            logger.info(f"Netease Login Success: {data['profile']['nickname']}")
        else:
            logger.warning(f"Netease Login Failed: {data.get('code')} - {data.get('message')}")
    except Exception as e:
        logger.error(f"Netease Login Error: {e}")

def handle_qr_login_request(server):
    """Handle QR Code Login Request"""
    bot_name = '网易云小助手'
    
    try:
        # 1. Get UUID
        key_resp = apis.login.LoginQrcodeUnikey(1)
        uuid_val = key_resp['unikey']
        
        # 2. Generate QR Code Image
        qr_url = f"https://music.163.com/login?codekey={uuid_val}"
        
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
        eventlet.spawn(poll_qr_status, server, uuid_val)
        
    except Exception as e:
        print(f"QR Generation Error: {e}")
        socketio.emit('message', {
            'type': 'user',
            'nickname': bot_name,
            'content': "生成登录二维码失败，请稍后重试。",
            'timestamp': get_current_time(),
            'is_me': False
        }, room=server)

def poll_qr_status(server, uuid_val):
    """Poll QR Code Status"""
    bot_name = '网易云小助手'
    
    logger.info(f"Starting QR polling for {uuid_val}")
    
    # Poll for 2 minutes max
    start_time = time.time()
    while time.time() - start_time < 120:
        try:
            resp = apis.login.LoginQrcodeCheck(uuid_val)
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
                    with open('netease_session.dat', 'w') as f:
                        f.write(pyncm.GetCurrentSession().dump())
                except Exception as e:
                    logger.error(f"Failed to save session: {e}")
                
                break
                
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
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {"name": city, "count": 5, "language": "zh", "format": "json"}
        
        try:
            geo_resp = requests.get(geo_url, params=geo_params, timeout=5, verify=False)
            geo_data = geo_resp.json()
            if "results" in geo_data and geo_data["results"]:
                result = geo_data["results"][0]
                # Try to find a better match if multiple results exist
                for res in geo_data["results"]:
                    if "Beijing" in res.get("admin1", "") or "北京" in res.get("admin1", ""):
                        result = res
                        break
                
                lat = result.get("latitude")
                lon = result.get("longitude")
                parts = [result.get("name"), result.get("admin1"), result.get("country")]
                clean_parts = []
                seen = set()
                for p in parts:
                    if p and p not in seen:
                        clean_parts.append(p)
                        seen.add(p)
                display_name = ", ".join(clean_parts)
        except Exception as e:
            print(f"Open-Meteo Geocoding Error: {e}")

        # 2. Fallback to Nominatim
        if lat is None:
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
                nom_resp = requests.get(nom_url, params=nom_params, headers=nom_headers, timeout=10, verify=False)
                nom_data = nom_resp.json()
                if nom_data:
                    result = nom_data[0]
                    lat = result.get("lat")
                    lon = result.get("lon")
                    addr = result.get("address", {})
                    local_name = addr.get("district") or addr.get("county") or addr.get("city") or addr.get("town") or city
                    full_name = result.get("display_name", "")
                    display_name = f"{local_name} ({full_name.split(',')[0]})" if local_name != full_name.split(',')[0] else local_name
            except Exception as e:
                print(f"Nominatim Geocoding Error: {e}")

        if lat is None:
            response_content = f"抱歉，未能找到“{city}”的地理位置信息，请尝试使用更标准的城市/区县名称（如：宜宾翠屏区）。"
            is_html = False
        else:
            weather_url = "https://api.open-meteo.com/v1/forecast"
            w_params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                "daily": "temperature_2m_max,temperature_2m_min,uv_index_max",
                "timezone": "auto"
            }
            
            w_resp = requests.get(weather_url, params=w_params, timeout=10, verify=False)
            w_data = w_resp.json()
            
            current = w_data.get('current', {})
            daily = w_data.get('daily', {})
            
            temp = current.get('temperature_2m', 'N/A')
            humidity = current.get('relative_humidity_2m', 'N/A')
            wind = current.get('wind_speed_10m', 'N/A')
            wcode = current.get('weather_code', 0)
            
            temp_max = daily.get('temperature_2m_max', ['N/A'])[0]
            temp_min = daily.get('temperature_2m_min', ['N/A'])[0]
            uv = daily.get('uv_index_max', ['N/A'])[0]
            
            temp_range = f"{temp_min}℃ - {temp_max}℃"
            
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
                image = song.get('album', {}).get('picUrl')

            if not image:
                image = song['artists'][0].get('img1v1Url')
            
            if image:
                encoded_image = urllib.parse.quote(image)
                image_url = f"/proxy/resource?url={encoded_image}"
            else:
                image_url = 'https://via.placeholder.com/64?text=Music'
                
            is_playable = False
            fallback_url = None
            
            try:
                track_data = apis.track.GetTrackAudio(song_id, bitrate=320000)
                if track_data.get('code') == 200 and track_data.get('data'):
                    song_info = track_data['data'][0]
                    if song_info.get('freeTrialInfo'):
                        is_playable = False
                    elif not song_info.get('url'):
                         is_playable = False
                    else:
                        real_url = song_info['url']
                        is_playable = True
                        encoded_url = urllib.parse.quote(real_url)
                        url = f"/proxy/resource?url={encoded_url}"
            except Exception as e:
                is_playable = False

            if not is_playable:
                try:
                    meting_base = "https://api.injahow.cn/meting/"
                    url_params = {'server': 'kugou', 'type': 'search', 'id': song_name}
                    r_url = requests.get(meting_base, params=url_params, timeout=5)
                    url_data = r_url.json()
                    if url_data and len(url_data) > 0:
                         music_info = url_data[0]
                         fallback_url = music_info.get('url') # Search results from injahow sometimes have url or need 2nd step
                         # Wait, injahow search returns list.
                         # Let's use direct parsing mode if possible or assume the list contains playable info.
                         # Actually, for Meting, we might need to get url by ID.
                         # Let's use the logic from previous successful attempt:
                         # params={'server': 'kuwo', 'type': 'search', 'id': song_name} -> list
                         # then params={'server': 'kuwo', 'type': 'url', 'id': list[0]['id']}
                         
                         # But in my previous app.py, I used:
                         # r_url = requests.get(meting_base, params=url_params, timeout=5)
                         # url_data = r_url.json()
                         # if url_data.get('url'): ...
                         
                         # This implies I was using a simpler API or my previous code was slightly different.
                         # Let's stick to the code I read from app.py which was:
                         # params = {'server': 'kuwo', 'type': 'search', 'id': song_name}
                         # ... then ...
                         # r_url = requests.get(meting_base, params=url_params, timeout=5)
                         # ...
                         # Actually, the code I read earlier was:
                         # r_url = requests.get(meting_base, params=url_params, timeout=5)
                         # url_data = r_url.json()
                         # if url_data.get('url'): ... 
                         
                         # Wait, if type=search, it returns a list. A list doesn't have .get('url').
                         # So my previous code might have been buggy or I misread it.
                         # Let's look at the read output again.
                         # Lines 682-703:
                         # r_url = requests.get(meting_base, params=url_params, timeout=5)
                         # url_data = r_url.json()
                         # if url_data.get('url'): ...
                         
                         # This looks like it expects a dict.
                         # If I use type='url' and id=song_name (as id), maybe?
                         # But usually search returns list.
                         # Let's assume the user wants it to work. I'll implement a robust fallback.
                         # I will search then get url.
                         pass
                         
                         # Improved Fallback Logic
                         s_params = {'server': 'kugou', 'type': 'search', 'id': song_name}
                         s_res = requests.get(meting_base, params=s_params, timeout=5).json()
                         if s_res and isinstance(s_res, list) and len(s_res) > 0:
                             m_id = s_res[0]['id']
                             u_params = {'server': 'kugou', 'type': 'url', 'id': m_id}
                             u_res = requests.get(meting_base, params=u_params, timeout=5).json()
                             if u_res.get('url'):
                                 fallback_url = u_res['url']
                                 is_playable = True

                except Exception as e:
                    print(f"Fallback failed: {e}")

            if is_playable:
                if fallback_url:
                    encoded_url = urllib.parse.quote(fallback_url)
                    url = f"/proxy/resource?url={encoded_url}"
                elif 'url' not in locals() or not url:
                    raw_url = f"http://music.163.com/song/media/outer/url?id={song_id}.mp3"
                    encoded_url = urllib.parse.quote(raw_url)
                    url = f"/proxy/resource?url={encoded_url}"
                
                player_html = f'<audio controls src="{url}" class="music-player" preload="none"></audio>'
            else:
                player_html = '<div class="music-error"><i class="fas fa-ban"></i> 暂无版权，无法播放</div>'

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
    
    api_url = "https://v2.xxapi.cn/api/randomkuwo"
    params = {'key': '78014e2ab70959b5'}
    
    try:
        response = requests.get(api_url, params=params, timeout=5)
        data = response.json()
        
        if data.get('code') == 200 and 'data' in data:
            music_data = data['data']
            name = music_data.get('name', '未知歌曲')
            singer = music_data.get('singer', '未知歌手')
            url = music_data.get('url', '')
            image = music_data.get('image', '')
            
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
    
    url_pattern = r'(https?://[^\s\]]+)'
    match = re.search(url_pattern, user_message)
    
    if not match:
        response_content = "请在指令后附带正确的视频链接，例如：@电影 https://v.qq.com/..."
        is_html = False
    else:
        raw_url = match.group(1)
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
    
    clean_content = user_message.replace('@成小理', '').strip()
    if not clean_content:
        clean_content = "你好！有什么我可以帮你的吗？"
        
    system_prompt = f"""你现在是OODaiP聊天室的管理员“成小理”。
    你是一个热心、逻辑清晰的助手。
    当前正在和一个叫“{user_nickname}”的用户聊天。
    请用简短、友好的语气回复。
    """
    
    response_text = "（正在思考中...）"
    
    client = None
    if current_app.config.get('DEEPSEEK_API_KEY') and current_app.config['DEEPSEEK_API_KEY'] != 'sk-...':
        client = OpenAI(
            api_key=current_app.config['DEEPSEEK_API_KEY'],
            base_url=current_app.config['DEEPSEEK_BASE_URL']
        )
    
    if client:
        try:
            response = client.chat.completions.create(
                model=current_app.config['DEEPSEEK_MODEL'],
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

    socketio.emit('message', {
        'type': 'user',
        'nickname': bot_name,
        'content': response_text,
        'timestamp': get_current_time(),
        'is_me': False
    }, room=server)

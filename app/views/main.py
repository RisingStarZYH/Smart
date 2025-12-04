from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify, Response, current_app
import requests
import urllib.parse

main_bp = Blueprint('main', __name__)

@main_bp.route('/proxy/resource')
def resource_proxy():
    """Generic proxy for resources (music, images) to bypass Referer checks"""
    url = request.args.get('url')
    if not url:
        return "No URL provided", 400
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'http://music.163.com/' 
    }
    
    try:
        r = requests.get(url, headers=headers, stream=True, timeout=10)
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers_to_pass = [(name, value) for (name, value) in r.headers.items() if name.lower() not in excluded_headers]
        
        return Response(r.iter_content(chunk_size=4096), 
                        status=r.status_code,
                        headers=headers_to_pass)
    except Exception as e:
        return str(e), 500

@main_bp.route('/chat/login')
def chat_login():
    """Chat Login Page"""
    return render_template('chat/login.html', servers=current_app.config['SERVERS'])

@main_bp.route('/api/login', methods=['POST'])
def login():
    """Handle Chat Login Logic"""
    data = request.json
    nickname = data.get('nickname')
    password = data.get('password')
    server = data.get('server')

    if not nickname or not password or not server:
        return jsonify({'success': False, 'message': '请填写完整信息'})

    if password != '123456':
        return jsonify({'success': False, 'message': '密码错误！提示：固定密码为 123456'})

    valid_servers = [s['code'] for s in current_app.config['SERVERS']]
    if server not in valid_servers:
        return jsonify({'success': False, 'message': '无效的服务器选择'})

    session['nickname'] = nickname
    session['server'] = server
    
    return jsonify({'success': True})

@main_bp.route('/chat')
def chat():
    """Chat Room Page"""
    if 'nickname' not in session or 'server' not in session:
        return redirect(url_for('main.chat_login'))
    
    server_code = session['server']
    server_name = next((s['name'] for s in current_app.config['SERVERS'] if s['code'] == server_code), '未知服务器')
    
    return render_template('chat/chat.html', 
                           nickname=session['nickname'], 
                           server_code=server_code,
                           server_name=server_name)

@main_bp.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('auth.login'))

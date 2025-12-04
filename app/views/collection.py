from flask import Blueprint, render_template, request, jsonify
import eventlet
from app import socketio
import random
import uuid
from datetime import datetime
import sqlite3
import logging
from app.utils.crawler import crawl_baidu_news

logger = logging.getLogger(__name__)
collection_bp = Blueprint('collection', __name__)
DB_NAME = 'chatroom.db'

@collection_bp.route('/admin/collection')
def collection_page():
    return render_template('collection.html')

@collection_bp.route('/api/collection/crawl', methods=['POST'])
def start_crawl():
    data = request.json
    keyword = data.get('keyword')
    sid = data.get('socket_id')
    
    logger.info(f"Received crawl request: keyword={keyword}, sid={sid}")
    print(f"DEBUG: Received crawl request: keyword={keyword}, sid={sid}")
    
    if not keyword:
        return jsonify({'status': 'error', 'message': 'Missing keyword'}), 400
        
    eventlet.spawn(crawl_task, keyword, sid)
    return jsonify({'status': 'ok', 'message': 'Task started'})

def crawl_task(keyword, sid):
    """Real crawler task using Baidu News"""
    try:
        print(f"DEBUG: Starting crawl task for {keyword} with sid {sid}")
        socketio.emit('crawl_log', {'message': f'开始采集关键词: {keyword}...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 10}, room=sid)
        eventlet.sleep(0.5)
        
        socketio.emit('crawl_log', {'message': '正在连接百度新闻接口...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 20}, room=sid)
        eventlet.sleep(0.5)
        
        # Call the actual crawler
        raw_results = crawl_baidu_news(keyword)
        
        socketio.emit('crawl_log', {'message': f'页面解析完成，发现 {len(raw_results)} 条数据'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 50}, room=sid)
        
        results = []
        total = len(raw_results)
        
        for i, raw in enumerate(raw_results):
            eventlet.sleep(0.1) # Small delay for visual effect
            
            item = {
                'id': str(uuid.uuid4()),
                'keyword': keyword,
                'title': raw.get('title'),
                'cover_url': raw.get('cover'),
                'source_url': raw.get('url'),
                'source_name': raw.get('source'),
                'summary': raw.get('summary'),
                'publish_time': raw.get('time'),
                'deep_collected': False,
                'deep_data': None
            }
            results.append(item)
            
            current_percent = 50 + int(((i + 1) / total) * 40) if total > 0 else 90
            socketio.emit('crawl_log', {'message': f'提取数据: {item["title"]}'}, room=sid)
            socketio.emit('crawl_progress', {'percent': current_percent}, room=sid)
        
        if not results:
             socketio.emit('crawl_log', {'message': '未找到相关数据'}, room=sid)

        socketio.emit('crawl_log', {'message': '采集完成！正在整理数据...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 100}, room=sid)
        socketio.emit('crawl_result', {'data': results}, room=sid)
        
    except Exception as e:
        logger.error(f"Crawl error: {e}")
        socketio.emit('crawl_log', {'message': f'采集出错: {str(e)}'}, room=sid)

@collection_bp.route('/api/collection/deep', methods=['POST'])
def deep_crawl():
    item = request.json.get('item')
    if not item:
        return jsonify({'status': 'error'}), 400
        
    time_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    # Simulate deep crawl
    eventlet.sleep(1)
    
    item['deep_collected'] = True
    item['deep_data'] = f"""
    <h3>{item['title']} - 深度采集报告</h3>
    <p><strong>采集时间：</strong> {time_str}</p>
    <p><strong>关键词：</strong> {item.get('keyword', 'N/A')}</p>
    <p><strong>来源：</strong> {item['source_name']}</p>
    <hr>
    <p>这里是关于“{item['title']}”的详细内容文本。在实际爬虫中，这里会包含从目标链接提取的正文内容、更多图片、作者信息等。</p>
    <p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.</p>
    """
    return jsonify({'status': 'ok', 'data': item})

@collection_bp.route('/api/collection/save', methods=['POST'])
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

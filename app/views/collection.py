from flask import Blueprint, render_template, request, jsonify
import eventlet
from app import socketio
import random
import uuid
from datetime import datetime
import sqlite3
import logging
from app.utils.crawler import crawl_baidu_news, crawl_xinhua_news, deep_crawl_article
import json

logger = logging.getLogger(__name__)
collection_bp = Blueprint('collection', __name__)
DB_NAME = 'chatroom.db'

@collection_bp.route('/admin/collection')
def collection_page():
    return render_template('collection.html')

# --- Rule Management APIs ---
@collection_bp.route('/api/rules', methods=['GET'])
def get_rules():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM collection_rules ORDER BY id DESC")
        rules = [dict(row) for row in c.fetchall()]
        conn.close()
        return jsonify({'status': 'ok', 'data': rules})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@collection_bp.route('/api/rules', methods=['POST'])
def add_rule():
    data = request.json
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("""INSERT INTO collection_rules 
            (site_name, domain, title_xpath, content_xpath, headers) 
            VALUES (?, ?, ?, ?, ?)""",
            (data['site_name'], data['domain'], data.get('title_xpath'), data.get('content_xpath'), data.get('headers')))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@collection_bp.route('/api/rules/<int:rule_id>', methods=['PUT'])
def update_rule(rule_id):
    data = request.json
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("""UPDATE collection_rules 
            SET site_name=?, domain=?, title_xpath=?, content_xpath=?, headers=?
            WHERE id=?""",
            (data['site_name'], data['domain'], data.get('title_xpath'), data.get('content_xpath'), data.get('headers'), rule_id))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@collection_bp.route('/api/rules/<int:rule_id>', methods=['DELETE'])
def delete_rule(rule_id):
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM collection_rules WHERE id=?", (rule_id,))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@collection_bp.route('/api/collection/crawl', methods=['POST'])
def start_crawl():
    data = request.json
    keyword = data.get('keyword')
    sid = data.get('socket_id')
    source = data.get('source', 'baidu')
    
    logger.info(f"Received crawl request: keyword={keyword}, sid={sid}, source={source}")
    print(f"DEBUG: Received crawl request: keyword={keyword}, sid={sid}, source={source}")
    
    if not keyword:
        return jsonify({'status': 'error', 'message': 'Missing keyword'}), 400
        
    eventlet.spawn(crawl_task, keyword, sid, source)
    return jsonify({'status': 'ok', 'message': 'Task started'})

def crawl_task(keyword, sid, source='baidu'):
    """Real crawler task"""
    try:
        print(f"DEBUG: Starting crawl task for {keyword} with sid {sid} source {source}")
        socketio.emit('crawl_log', {'message': f'开始采集关键词: {keyword} (源: {source})...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 10}, room=sid)
        eventlet.sleep(0.5)
        
        socketio.emit('crawl_log', {'message': f'正在连接{source}接口...'}, room=sid)
        socketio.emit('crawl_progress', {'percent': 20}, room=sid)
        eventlet.sleep(0.5)
        
        # Call the actual crawler
        raw_results = []
        if source == 'xinhua':
            raw_results = crawl_xinhua_news(keyword)
        elif source == 'baidu':
            raw_results = crawl_baidu_news(keyword)
        else:
            socketio.emit('crawl_log', {'message': f'警告: 未知的采集源 "{source}"，默认使用百度新闻...'}, room=sid)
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
    
    # 1. Find Rule
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM collection_rules WHERE site_name = ?", (item['source_name'],))
    rule = c.fetchone()
    conn.close()
    
    deep_result = None
    if rule:
        # Use Rule
        rule_dict = dict(rule)
        deep_result = deep_crawl_article(item['source_url'], rule_dict)
    else:
        # Try default or minimal deep crawl
        # For now, if no rule, we might just fail or use default
        print(f"No rule found for {item['source_name']}, trying default...")
        deep_result = deep_crawl_article(item['source_url'], {})

    if deep_result and deep_result.get('content'):
        item['deep_collected'] = True
        # Format as HTML for display
        item['deep_data'] = f"""
        <h3>{deep_result.get('title', item['title'])}</h3>
        <p><small>采集时间：{time_str}</small></p>
        <hr>
        <div class="article-content" style="white-space: pre-wrap;">{deep_result['content']}</div>
        """
    elif item.get('summary'):
        # Fallback: Use summary if deep crawl failed but summary exists
        logger.warning(f"Deep crawl failed for {item['source_name']}, using summary fallback.")
        item['deep_collected'] = True
        item['deep_data'] = f"""
        <h3>{item['title']}</h3>
        <p><small>采集时间：{time_str}</small></p>
        <div class="alert alert-warning" style="background-color: #fff3cd; color: #856404; padding: 10px; border-radius: 4px; margin-bottom: 15px;">
            <i class="layui-icon layui-icon-tips"></i> 注：该文章为动态页面或需要权限，已自动为您展示摘要内容。
        </div>
        <hr>
        <div class="article-content" style="white-space: pre-wrap;">{item['summary']}</div>
        """
    else:
         return jsonify({'status': 'error', 'message': 'Deep crawl failed or no content found'}), 500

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

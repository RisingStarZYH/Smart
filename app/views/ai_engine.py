from flask import Blueprint, render_template, request, jsonify
import sqlite3
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)
ai_engine_bp = Blueprint('ai_engine', __name__)
DB_NAME = 'chatroom.db'

@ai_engine_bp.route('/admin/ai-engine')
def index():
    return render_template('admin/ai_engine.html')

@ai_engine_bp.route('/api/ai/engines', methods=['GET'])
def get_engines():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM ai_engines ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()
        return jsonify({'status': 'ok', 'data': [dict(r) for r in rows]})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@ai_engine_bp.route('/api/ai/engines', methods=['POST'])
def add_engine():
    data = request.json
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO ai_engines (provider, api_base, api_key, model_name, is_active) VALUES (?, ?, ?, ?, ?)",
                  (data['provider'], data['api_base'], data['api_key'], data['model_name'], data.get('is_active', 1)))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@ai_engine_bp.route('/api/ai/engines/<int:id>', methods=['PUT'])
def update_engine(id):
    data = request.json
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("UPDATE ai_engines SET provider=?, api_base=?, api_key=?, model_name=?, is_active=? WHERE id=?",
                  (data['provider'], data['api_base'], data['api_key'], data['model_name'], data.get('is_active', 1), id))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@ai_engine_bp.route('/api/ai/engines/<int:id>', methods=['DELETE'])
def delete_engine(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM ai_engines WHERE id=?", (id,))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@ai_engine_bp.route('/api/ai/chat/test', methods=['POST'])
def chat_test():
    data = request.json
    engine_id = data.get('engine_id')
    message = data.get('message')
    
    if not engine_id or not message:
        return jsonify({'status': 'error', 'message': 'Missing parameters'}), 400
        
    try:
        # Fetch Engine Config
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM ai_engines WHERE id=?", (engine_id,))
        engine = c.fetchone()
        conn.close()
        
        if not engine:
            return jsonify({'status': 'error', 'message': 'Engine not found'}), 404
            
        client = OpenAI(
            api_key=engine['api_key'],
            base_url=engine['api_base']
        )
        
        response = client.chat.completions.create(
            model=engine['model_name'],
            messages=[
                {"role": "user", "content": message}
            ]
        )
        
        reply = response.choices[0].message.content
        return jsonify({'status': 'ok', 'reply': reply})
        
    except Exception as e:
        logger.error(f"AI Chat Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

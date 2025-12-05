from flask import Blueprint, render_template, request, jsonify
import sqlite3
import logging

logger = logging.getLogger(__name__)
monitoring_bp = Blueprint('monitoring', __name__)
DB_NAME = 'chatroom.db'

@monitoring_bp.route('/admin/monitoring')
def monitoring_page():
    return render_template('admin/monitoring.html')

@monitoring_bp.route('/api/monitoring/sources', methods=['GET'])
def get_sources():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM data_sources ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()
        return jsonify({'status': 'ok', 'data': [dict(r) for r in rows]})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@monitoring_bp.route('/api/monitoring/sources', methods=['POST'])
def add_source():
    data = request.json
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO data_sources (name, code, type, config, status) VALUES (?, ?, ?, ?, ?)",
                  (data['name'], data['code'], data.get('type'), data.get('config'), data.get('status', 1)))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@monitoring_bp.route('/api/monitoring/sources/<int:id>', methods=['PUT'])
def update_source(id):
    data = request.json
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("UPDATE data_sources SET name=?, code=?, type=?, config=?, status=? WHERE id=?",
                  (data['name'], data['code'], data.get('type'), data.get('config'), data.get('status', 1), id))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@monitoring_bp.route('/api/monitoring/sources/<int:id>', methods=['DELETE'])
def delete_source(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM data_sources WHERE id=?", (id,))
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

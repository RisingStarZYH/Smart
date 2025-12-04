from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from app.models.database import get_db_connection
import functools

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view

@admin_bp.route('/')
@admin_required
def dashboard():
    return render_template('admin/index.html')

@admin_bp.route('/users')
@admin_required
def user_list():
    conn = get_db_connection()
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return render_template('admin/user_list.html', users=users)

@admin_bp.route('/users/add', methods=['GET', 'POST'])
@admin_required
def user_add():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        conn = get_db_connection()
        try:
            p_hash = generate_password_hash(password)
            conn.execute('INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, datetime("now"))',
                         (username, p_hash, role))
            conn.commit()
            flash('用户添加成功', 'success')
            return redirect(url_for('admin.user_list'))
        except Exception as e:
            flash(f'添加失败: {e}', 'error')
        finally:
            conn.close()
            
    return render_template('admin/user_form.html', action='add')

@admin_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def user_edit(user_id):
    conn = get_db_connection()
    if request.method == 'POST':
        role = request.form['role']
        password = request.form.get('password')
        
        if password:
            p_hash = generate_password_hash(password)
            conn.execute('UPDATE users SET role = ?, password_hash = ? WHERE id = ?', (role, p_hash, user_id))
        else:
            conn.execute('UPDATE users SET role = ? WHERE id = ?', (role, user_id))
        conn.commit()
        conn.close()
        flash('用户更新成功', 'success')
        return redirect(url_for('admin.user_list'))
        
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return render_template('admin/user_form.html', user=user, action='edit')

@admin_bp.route('/users/delete/<int:user_id>')
@admin_required
def user_delete(user_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()
    flash('用户删除成功', 'success')
    return redirect(url_for('admin.user_list'))

@admin_bp.route('/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    conn = get_db_connection()
    if request.method == 'POST':
        app_name = request.form['app_name']
        # Handle Logo Upload later if needed, for now just text or path
        # app_logo = request.form['app_logo'] 
        
        conn.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', ('app_name', app_name))
        conn.commit()
        flash('设置已保存', 'success')
    
    settings_rows = conn.execute('SELECT * FROM settings').fetchall()
    settings_dict = {row['key']: row['value'] for row in settings_rows}
    conn.close()
    
    return render_template('admin/settings.html', settings=settings_dict)

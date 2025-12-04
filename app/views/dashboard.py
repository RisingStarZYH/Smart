from flask import Blueprint, render_template, session, redirect, url_for
import functools

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view

@dashboard_bp.route('/')
@login_required
def index():
    return render_template('dashboard/index.html')

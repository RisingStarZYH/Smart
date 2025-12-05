import eventlet
eventlet.monkey_patch()

from app import create_app, socketio
from app.views.bot_helpers import init_netease_login

app = create_app()

# Initialize Netease Login
# eventlet.spawn(init_netease_login)

if __name__ == '__main__':
    # Disable reloader and debugger for stability in this environment
    # Use port 5001 to avoid conflicts
    socketio.run(app, debug=False, use_reloader=False, port=5001, host='0.0.0.0')

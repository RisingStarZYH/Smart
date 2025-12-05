import sqlite3
import logging
from werkzeug.security import generate_password_hash

logger = logging.getLogger(__name__)
DB_NAME = 'chatroom.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Collected Data Table (Existing)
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
        
        # Users Table
        # role: 'admin' or 'user'
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TEXT
        )''')
        
        # System Settings Table
        c.execute('''CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )''')
        
        # Collection Rules Table
        c.execute('''CREATE TABLE IF NOT EXISTS collection_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_name TEXT NOT NULL,
            domain TEXT NOT NULL,
            title_xpath TEXT,
            content_xpath TEXT,
            headers TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )''')
        
        # Task Monitoring (Data Sources) Table
        c.execute('''CREATE TABLE IF NOT EXISTS data_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            type TEXT,
            config TEXT,
            status INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )''')
        
        # AI Engines Table
        c.execute('''CREATE TABLE IF NOT EXISTS ai_engines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            provider TEXT NOT NULL,
            api_base TEXT NOT NULL,
            api_key TEXT NOT NULL,
            model_name TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )''')
        
        conn.commit()
        
        # Seed Default Data Sources if empty
        c.execute("SELECT count(*) FROM data_sources")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO data_sources (name, code, type, status) VALUES (?, ?, ?, ?)", ('百度新闻', 'baidu', 'search', 1))
            c.execute("INSERT INTO data_sources (name, code, type, status) VALUES (?, ?, ?, ?)", ('新华网', 'xinhua', 'search', 1))
            conn.commit()
        
        # Seed Default Admin if not exists
        c.execute("SELECT * FROM users WHERE username = ?", ('admin',))
        if not c.fetchone():
            # Default password: admin123
            p_hash = generate_password_hash('admin123')
            c.execute("INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, datetime('now'))", 
                      ('admin', p_hash, 'admin'))
            logger.info("Seeded default admin user.")
            
        # Seed Default Settings if not exists
        defaults = {
            'app_name': '政企智能舆情分析报告生成智能体应用系统',
            'app_logo': '/static/layui/images/logo.png' # Placeholder
        }
        for k, v in defaults.items():
            c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
            
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Database Init Error: {e}")

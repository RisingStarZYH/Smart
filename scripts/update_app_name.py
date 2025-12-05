import sqlite3
conn = sqlite3.connect('chatroom.db')
c = conn.cursor()
c.execute("UPDATE settings SET value = '政企智能舆情分析系统' WHERE key = 'app_name'")
conn.commit()
conn.close()
print("Updated app_name successfully.")
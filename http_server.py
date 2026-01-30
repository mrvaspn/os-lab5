from http.server import HTTPServer, BaseHTTPRequestHandler
import sqlite3
import json
from datetime import datetime, timedelta
import os

# Ищем базу данных в текущей папке или в build/
DB_PATH = "temperature.db"
if not os.path.exists(DB_PATH):
    DB_PATH = "build/temperature.db"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            # Ищем index.html в текущей папке или выше
            if os.path.exists("index.html"):
                self.send_file("index.html", "text/html")
            elif os.path.exists("../index.html"):
                self.send_file("../index.html", "text/html")
            else:
                self.send_error(404, "Файл index.html не найден")
        elif self.path == "/api/current":
            self.send_json(self.get_current_temp())
        elif self.path.startswith("/api/hourly"):
            try:
                hours = int(self.path.split("/")[-1]) if "/hourly/" in self.path else 1
            except:
                hours = 1
            self.send_json(self.get_hourly_avg(hours))
        elif self.path.startswith("/api/daily"):
            try:
                days = int(self.path.split("/")[-1]) if "/daily/" in self.path else 7
            except:
                days = 7
            self.send_json(self.get_daily_avg(days))
        else:
            self.send_error(404)

    def send_file(self, filename, content_type):
        try:
            with open(filename, "rb") as f:
                self.send_response(200)
                self.send_header("Content-type", content_type)
                self.end_headers()
                self.wfile.write(f.read())
        except FileNotFoundError:
            self.send_error(404, f"Файл {filename} не найден")

    def send_json(self, data):
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode())

    def get_current_temp(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT temperature, timestamp FROM readings ORDER BY id DESC LIMIT 1")
            row = cur.fetchone()
            conn.close()
            if row:
                return {"temperature": row[0], "timestamp": row[1]}
            return {"error": "Нет данных"}
        except Exception as e:
            return {"error": str(e)}

    def get_hourly_avg(self, hours):
        try:
            since = datetime.now() - timedelta(hours=hours)
            since_str = since.strftime("%Y-%m-%d %H:%M:%S")
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("""
                SELECT strftime('%Y-%m-%d %H:00', timestamp) as hour, AVG(temperature)
                FROM readings
                WHERE timestamp >= ?
                GROUP BY hour
                ORDER BY hour
            """, (since_str,))
            rows = cur.fetchall()
            conn.close()
            return [{"hour": r[0], "avg": round(r[1], 2)} for r in rows]
        except Exception as e:
            return {"error": str(e)}

    def get_daily_avg(self, days):
        try:
            since = datetime.now() - timedelta(days=days)
            since_str = since.strftime("%Y-%m-%d %H:%M:%S")
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("""
                SELECT strftime('%Y-%m-%d', timestamp) as day, AVG(temperature)
                FROM readings
                WHERE timestamp >= ?
                GROUP BY day
                ORDER BY day
            """, (since_str,))
            rows = cur.fetchall()
            conn.close()
            return [{"day": r[0], "avg": round(r[1], 2)} for r in rows]
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    print(f" Ищу базу данных: {os.path.abspath(DB_PATH)}")
    if not os.path.exists(DB_PATH):
        print(" База данных НЕ НАЙДЕНА! Убедитесь, что logger_db.exe запущен и записал данные.")
    else:
        print(" База данных найдена.")
    
    print(" Запуск веб-сервера на http://localhost:8080")
    server = HTTPServer(("localhost", 8080), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n Сервер остановлен.")
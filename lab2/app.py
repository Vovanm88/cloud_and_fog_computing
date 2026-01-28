from flask import Flask
import redis
import os

app = Flask(__name__)

redis_host = os.environ.get('REDIS_HOST', 'redis')
redis_port = int(os.environ.get('REDIS_PORT', 6379))
cache = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

@app.route('/')
def hello():
    count = cache.incr('hits')
    hostname = os.environ.get('HOSTNAME', 'unknown')
    version = os.environ.get('APP_VERSION', 'v1')
    bg_color = os.environ.get('BG_COLOR', '#ffffff')
    return f'''
<!DOCTYPE html>
<html>
<head>
<title>Интернет-магазин - Счетчик посещений</title>
<style>
body {{
    background-color: {bg_color};
    font-family: Arial, sans-serif;
    padding: 20px;
}}
</style>
</head>
<body>
<h1>Интернет-магазин (Kubernetes)</h1>
<p>Добро пожаловать! Черная пятница!</p>
<p>Количество посещений: {count}</p>
<p>Обработано подом: {hostname}</p>
<p>Версия приложения: {version}</p>
</body>
</html>
'''

@app.route('/health')
def health():
    try:
        cache.ping()
        return 'OK', 200
    except redis.ConnectionError:
        return 'Redis connection failed', 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)

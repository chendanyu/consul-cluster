from flask import Flask, jsonify
import time
import socket
import os

app = Flask(__name__)

# 服务启动时间
start_time = time.time()

# 获取主机信息
def get_host_info():
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return hostname, local_ip
    except:
        return 'unknown', 'unknown'

# 首页
@app.route('/')
def home():
    hostname, ip = get_host_info()
    return jsonify({
        'message': 'Hello from Simple Flask Service!',
        'service': 'simple-flask-service',
        'hostname': hostname,
        'ip': ip,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    })

# 健康检查接口 - Consul会使用这个
@app.route('/health')
def health():
    hostname, ip = get_host_info()
    return jsonify({
        'status': 'healthy',
        'service': 'simple-flask-service',
        'hostname': hostname,
        'ip': ip,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'uptime': round(time.time() - start_time, 2)
    }), 200

# 就绪检查
@app.route('/ready')
def ready():
    return jsonify({
        'status': 'ready',
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }), 200

# 存活检查
@app.route('/live')
def live():
    return jsonify({
        'status': 'alive',
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }), 200

# 服务信息
@app.route('/info')
def info():
    hostname, ip = get_host_info()
    return jsonify({
        'service': 'simple-flask-service',
        'version': '1.0.0',
        'hostname': hostname,
        'ip': ip,
        'python_version': os.environ.get('PYTHON_VERSION', 'unknown'),
        'environment': os.environ.get('ENVIRONMENT', 'development')
    })

if __name__ == '__main__':
    # 获取端口，默认5000
    port = int(os.environ.get('PORT', 5000))
    
    print(f"Starting Simple Flask Service on port {port}...")
    print(f"Health check available at: http://0.0.0.0:{port}/health")
    
    app.run(host='0.0.0.0', port=port, debug=False)
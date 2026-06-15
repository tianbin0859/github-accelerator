"""Web管理界面 - Flask蓝图"""
from flask import Blueprint, render_template_string, jsonify, request
from .speed_tester import SpeedTester
from .cache import FileCache
from .config import MIRRORS
import time

web_ui = Blueprint('web_ui', __name__)
cache = FileCache()


# HTML模板
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>GitHub Accelerator - 管理面板</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0a0a0a;
            color: #e0e0e0;
            line-height: 1.6;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header {
            text-align: center;
            padding: 40px 0;
            border-bottom: 1px solid #333;
        }
        .header h1 { color: #00ff88; font-size: 2.5em; margin-bottom: 10px; }
        .header p { color: #888; }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }
        .stat-card {
            background: #1a1a1a;
            border: 1px solid #333;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
        }
        .stat-card h3 { color: #888; font-size: 0.9em; margin-bottom: 10px; }
        .stat-card .value { color: #00ff88; font-size: 2em; font-weight: bold; }
        .mirror-list {
            background: #1a1a1a;
            border: 1px solid #333;
            border-radius: 12px;
            padding: 20px;
            margin: 20px 0;
        }
        .mirror-list h2 { color: #00ff88; margin-bottom: 20px; }
        .mirror-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px;
            border-bottom: 1px solid #333;
        }
        .mirror-item:last-child { border-bottom: none; }
        .mirror-status {
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
        }
        .status-online { background: #00ff8833; color: #00ff88; }
        .status-offline { background: #ff444433; color: #ff4444; }
        .btn {
            background: #00ff88;
            color: #0a0a0a;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1em;
            font-weight: bold;
            margin: 10px 5px;
        }
        .btn:hover { background: #00cc6a; }
        .log-console {
            background: #0a0a0a;
            border: 1px solid #333;
            border-radius: 12px;
            padding: 20px;
            margin: 20px 0;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            max-height: 300px;
            overflow-y: auto;
        }
        .log-line { margin: 4px 0; }
        .log-info { color: #00ff88; }
        .log-error { color: #ff4444; }
        .log-warn { color: #ffaa00; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 GitHub Accelerator</h1>
            <p>多镜像源自动切换 | 管理面板</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>可用镜像源</h3>
                <div class="value" id="available-mirrors">-</div>
            </div>
            <div class="stat-card">
                <h3>缓存文件</h3>
                <div class="value" id="cache-files">-</div>
            </div>
            <div class="stat-card">
                <h3>缓存大小</h3>
                <div class="value" id="cache-size">-</div>
            </div>
            <div class="stat-card">
                <h3>总请求数</h3>
                <div class="value" id="total-requests">-</div>
            </div>
        </div>
        
        <div style="text-align: center;">
            <button class="btn" onclick="runSpeedTest()">⚡ 速度测试</button>
            <button class="btn" onclick="clearCache()">🗑️ 清理缓存</button>
            <button class="btn" onclick="updateMirrors()">🔄 更新镜像源</button>
        </div>
        
        <div class="log-console" id="console">
            <div class="log-line log-info">[系统] 管理面板已启动</div>
        </div>
        
        <div class="mirror-list">
            <h2>📡 镜像源状态</h2>
            <div id="mirror-list"></div>
        </div>
    </div>
    
    <script>
        function log(msg, type='info') {
            const console = document.getElementById('console');
            const line = document.createElement('div');
            line.className = `log-line log-${type}`;
            line.textContent = `[${new Date().toLocaleTimeString()}] ${msg}`;
            console.appendChild(line);
            console.scrollTop = console.scrollHeight;
        }
        
        async function loadStats() {
            try {
                const resp = await fetch('/api/stats');
                const data = await resp.json();
                document.getElementById('available-mirrors').textContent = data.available_mirrors;
                document.getElementById('cache-files').textContent = data.cache_files;
                document.getElementById('cache-size').textContent = data.cache_size + ' MB';
                document.getElementById('total-requests').textContent = data.total_requests;
            } catch (e) {
                log('加载统计失败: ' + e, 'error');
            }
        }
        
        async function loadMirrors() {
            try {
                const resp = await fetch('/api/mirrors');
                const data = await resp.json();
                const container = document.getElementById('mirror-list');
                container.innerHTML = data.mirrors.map(m => `
                    <div class="mirror-item">
                        <span>${m.url}</span>
                        <span class="mirror-status ${m.available ? 'status-online' : 'status-offline'}">
                            ${m.available ? '✅ 在线' : '❌ 离线'}
                        </span>
                    </div>
                `).join('');
            } catch (e) {
                log('加载镜像源失败: ' + e, 'error');
            }
        }
        
        async function runSpeedTest() {
            log('开始速度测试...', 'warn');
            try {
                const resp = await fetch('/api/speedtest', {method: 'POST'});
                const data = await resp.json();
                log(`速度测试完成! 最快: ${data.fastest || '无可用源'}`, 'info');
                loadMirrors();
                loadStats();
            } catch (e) {
                log('速度测试失败: ' + e, 'error');
            }
        }
        
        async function clearCache() {
            log('清理缓存中...', 'warn');
            try {
                const resp = await fetch('/api/cache/clear', {method: 'POST'});
                const data = await resp.json();
                log('缓存已清理!', 'info');
                loadStats();
            } catch (e) {
                log('清理失败: ' + e, 'error');
            }
        }
        
        async function updateMirrors() {
            log('更新镜像源中...', 'warn');
            try {
                const resp = await fetch('/api/mirrors/update', {method: 'POST'});
                const data = await resp.json();
                log(`更新完成! 新增 ${data.added} 个镜像源`, 'info');
                loadMirrors();
            } catch (e) {
                log('更新失败: ' + e, 'error');
            }
        }
        
        // 初始加载
        loadStats();
        loadMirrors();
        
        // 定时刷新
        setInterval(loadStats, 5000);
        setInterval(loadMirrors, 10000);
    </script>
</body>
</html>
"""


@web_ui.route('/')
def dashboard():
    """管理面板首页"""
    return render_template_string(DASHBOARD_TEMPLATE)


@web_ui.route('/api/stats')
def api_stats():
    """获取统计数据"""
    cache_stats = cache.stats()
    return jsonify({
        'available_mirrors': len(MIRRORS),
        'cache_files': cache_stats['files'],
        'cache_size': cache_stats['total_size_mb'],
        'total_requests': 0,  # TODO: 添加请求计数
    })


@web_ui.route('/api/mirrors')
def api_mirrors():
    """获取镜像源列表"""
    tester = SpeedTester()
    results = tester.test_all()
    
    mirrors = []
    for r in results:
        mirrors.append({
            'url': r['mirror'],
            'available': r['available'],
            'response_time': r['response_time'],
            'status': r['status']
        })
    
    return jsonify({'mirrors': mirrors})


@web_ui.route('/api/speedtest', methods=['POST'])
def api_speedtest():
    """执行速度测试"""
    tester = SpeedTester()
    results = tester.test_all()
    
    fastest = tester.get_fastest()
    
    return jsonify({
        'fastest': fastest,
        'results': results,
        'tested_at': time.time()
    })


@web_ui.route('/api/cache/clear', methods=['POST'])
def api_clear_cache():
    """清理缓存"""
    cache.clear()
    return jsonify({'success': True, 'message': '缓存已清理'})


@web_ui.route('/api/mirrors/update', methods=['POST'])
def api_update_mirrors():
    """更新镜像源列表"""
    # TODO: 从远程获取最新镜像源
    return jsonify({'success': True, 'added': 0, 'message': '镜像源已更新'})

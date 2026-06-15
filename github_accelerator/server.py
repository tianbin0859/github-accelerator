"""本地代理服务器 - Flask实现"""
from flask import Flask, request, Response, redirect
import requests
from .proxy import ProxyDownloader, URLConverter
from .config import TIMEOUT
from .web_ui import web_ui

app = Flask(__name__)
app.register_blueprint(web_ui, url_prefix='/admin')

downloader = ProxyDownloader()
converter = URLConverter()


@app.route('/')
def index():
    """首页 - 使用说明"""
    return """
    <h1>GitHub Accelerator Proxy</h1>
    <p>本地代理服务器运行中</p>
    <h2>使用方法:</h2>
    <ul>
        <li>直接访问 GitHub URL，自动加速</li>
        <li>在 git clone 前添加 http://127.0.0.1:8080/ 前缀</li>
    </ul>
    <p>示例: http://127.0.0.1:8080/https://github.com/user/repo.git</p>
    <p><a href="/admin">管理面板</a></p>
    """


@app.route('/<path:url>')
def proxy(url):
    """代理所有请求"""
    # 重建完整URL
    full_url = request.url.replace(request.host_url, '', 1)
    
    # 如果URL以https://开头，说明是代理请求
    if full_url.startswith('https://') or full_url.startswith('http://'):
        target_url = full_url
    else:
        # 尝试添加https://
        target_url = f"https://{full_url}"
    
    # 检查是否为GitHub URL
    if not converter.is_github_url(target_url):
        return f"非GitHub URL: {target_url}", 400
    
    try:
        # 使用代理下载
        resp = downloader.download(target_url, stream=True, headers=dict(request.headers))
        
        # 构建响应
        def generate():
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    yield chunk
        
        return Response(
            generate(),
            status=resp.status_code,
            headers=dict(resp.headers)
        )
    
    except Exception as e:
        return f"代理错误: {str(e)}", 500


def start_proxy_server(host='127.0.0.1', port=8080):
    """启动代理服务器"""
    app.run(host=host, port=port, threaded=True)

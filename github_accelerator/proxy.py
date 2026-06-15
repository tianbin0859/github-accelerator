"""核心代理模块 - URL转换与镜像源管理"""
import requests
import re
from urllib.parse import urlparse, urljoin
from .config import MIRRORS, GITHUB_DOMAINS, MAX_FILE_SIZE, TIMEOUT, MAX_RETRIES


class URLConverter:
    """GitHub URL 转换器"""
    
    @staticmethod
    def is_github_url(url: str) -> bool:
        """判断是否为 GitHub URL"""
        if not url:
            return False
        parsed = urlparse(url)
        return parsed.netloc in GITHUB_DOMAINS
    
    @staticmethod
    def convert_to_mirror(url: str, mirror: str) -> str:
        """将 GitHub URL 转换为镜像源 URL"""
        if not URLConverter.is_github_url(url):
            return url
        
        # 处理 git clone URL (git@github.com:user/repo.git)
        if url.startswith("git@github.com:"):
            path = url.replace("git@github.com:", "")
            return f"{mirror}/https://github.com/{path}"
        
        # 处理 https URL
        if url.startswith("https://"):
            return f"{mirror}/{url}"
        
        return url
    
    @staticmethod
    def get_raw_url(url: str) -> str:
        """获取原始 GitHub URL（去除镜像前缀）"""
        for mirror in MIRRORS:
            prefix = f"{mirror}/"
            if url.startswith(prefix):
                return url[len(prefix):]
        return url


class MirrorManager:
    """镜像源管理器 - 多源轮询 + 健康检查"""
    
    def __init__(self):
        self.mirrors = MIRRORS.copy()
        self.failed_mirrors = set()
        self.current_index = 0
    
    def get_next_mirror(self) -> str:
        """获取下一个可用镜像源"""
        available = [m for m in self.mirrors if m not in self.failed_mirrors]
        if not available:
            # 所有源都失败，重置
            self.failed_mirrors.clear()
            available = self.mirrors.copy()
        
        mirror = available[self.current_index % len(available)]
        self.current_index += 1
        return mirror
    
    def mark_failed(self, mirror: str):
        """标记镜像源为失败"""
        self.failed_mirrors.add(mirror)
    
    def health_check(self, mirror: str) -> bool:
        """检查镜像源健康状态"""
        try:
            test_url = f"{mirror}/https://github.com"
            resp = requests.head(test_url, timeout=5, allow_redirects=True)
            return resp.status_code < 500
        except Exception:
            return False


class ProxyDownloader:
    """代理下载器 - 流式传输 + 自动重试"""
    
    def __init__(self):
        self.mirror_manager = MirrorManager()
        self.converter = URLConverter()
    
    def download(self, url: str, stream: bool = True, headers: dict = None) -> requests.Response:
        """下载资源，自动切换镜像源"""
        if not self.converter.is_github_url(url):
            # 非GitHub URL，直接请求
            return requests.get(url, stream=stream, timeout=TIMEOUT, headers=headers)
        
        last_error = None
        
        for attempt in range(MAX_RETRIES):
            mirror = self.mirror_manager.get_next_mirror()
            mirror_url = self.converter.convert_to_mirror(url, mirror)
            
            try:
                resp = requests.get(
                    mirror_url, 
                    stream=stream, 
                    timeout=TIMEOUT,
                    headers=headers or {},
                    allow_redirects=True
                )
                
                if resp.status_code == 200:
                    return resp
                elif resp.status_code >= 500:
                    # 服务器错误，标记失败并重试
                    self.mirror_manager.mark_failed(mirror)
                    last_error = f"Mirror {mirror} returned {resp.status_code}"
                else:
                    # 客户端错误，不重试
                    return resp
                    
            except requests.exceptions.Timeout:
                self.mirror_manager.mark_failed(mirror)
                last_error = f"Mirror {mirror} timeout"
            except requests.exceptions.RequestException as e:
                self.mirror_manager.mark_failed(mirror)
                last_error = f"Mirror {mirror} error: {str(e)}"
        
        # 所有镜像源都失败，返回原始URL
        return requests.get(url, stream=stream, timeout=TIMEOUT, headers=headers)
    
    def get_accelerated_url(self, url: str) -> str:
        """获取加速后的URL（不下载）"""
        if not self.converter.is_github_url(url):
            return url
        mirror = self.mirror_manager.get_next_mirror()
        return self.converter.convert_to_mirror(url, mirror)

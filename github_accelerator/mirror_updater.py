"""镜像源自动更新模块"""
import requests
import json
import time
from pathlib import Path


class MirrorUpdater:
    """从远程获取最新镜像源列表"""
    
    # 镜像源列表API
    SOURCES = [
        "https://raw.githubusercontent.com/tianbin0859/github-accelerator/main/mirrors.json",
        "https://gh.api.99988866.xyz/https://raw.githubusercontent.com/tianbin0859/github-accelerator/main/mirrors.json",
    ]
    
    def __init__(self, cache_dir: str = None):
        self.cache_dir = Path(cache_dir or Path.home() / ".ghacc")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.mirrors_file = self.cache_dir / "mirrors.json"
        self.last_update_file = self.cache_dir / ".last_update"
    
    def fetch_remote_mirrors(self) -> list:
        """从远程获取镜像源列表"""
        for source in self.SOURCES:
            try:
                resp = requests.get(source, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    if isinstance(data, list) and len(data) > 0:
                        return data
            except Exception:
                continue
        
        return []
    
    def load_local_mirrors(self) -> list:
        """加载本地缓存的镜像源"""
        if self.mirrors_file.exists():
            try:
                with open(self.mirrors_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_mirrors(self, mirrors: list):
        """保存镜像源列表"""
        with open(self.mirrors_file, 'w') as f:
            json.dump(mirrors, f, indent=2)
        
        # 记录更新时间
        with open(self.last_update_file, 'w') as f:
            f.write(str(time.time()))
    
    def update(self, force: bool = False) -> dict:
        """更新镜像源列表"""
        # 检查是否需要更新（默认24小时）
        if not force and self.last_update_file.exists():
            try:
                last_update = float(self.last_update_file.read_text())
                if time.time() - last_update < 24 * 3600:
                    return {
                        'success': True,
                        'updated': False,
                        'message': '24小时内已更新，跳过',
                        'mirrors': self.load_local_mirrors()
                    }
            except:
                pass
        
        # 获取远程镜像源
        remote_mirrors = self.fetch_remote_mirrors()
        
        if remote_mirrors:
            self.save_mirrors(remote_mirrors)
            return {
                'success': True,
                'updated': True,
                'message': f'已更新 {len(remote_mirrors)} 个镜像源',
                'mirrors': remote_mirrors,
                'count': len(remote_mirrors)
            }
        else:
            # 使用默认镜像源
            from .config import MIRRORS
            return {
                'success': True,
                'updated': False,
                'message': '远程获取失败，使用默认镜像源',
                'mirrors': MIRRORS,
                'count': len(MIRRORS)
            }
    
    def get_mirrors(self) -> list:
        """获取当前镜像源列表（优先本地缓存）"""
        local = self.load_local_mirrors()
        if local:
            return local
        
        from .config import MIRRORS
        return MIRRORS

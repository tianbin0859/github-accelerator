"""缓存模块 - 本地文件缓存"""
import os
import hashlib
import json
import time
from pathlib import Path


class FileCache:
    """文件缓存管理器"""
    
    def __init__(self, cache_dir: str = None, max_size_mb: int = 500):
        self.cache_dir = Path(cache_dir or os.path.expanduser("~/.ghacc/cache"))
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_size = max_size_mb * 1024 * 1024
        self.index_file = self.cache_dir / "index.json"
        self.index = self._load_index()
    
    def _load_index(self) -> dict:
        """加载缓存索引"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_index(self):
        """保存缓存索引"""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def _get_cache_key(self, url: str) -> str:
        """生成缓存键"""
        return hashlib.md5(url.encode()).hexdigest()
    
    def _get_cache_path(self, key: str) -> Path:
        """获取缓存文件路径"""
        return self.cache_dir / f"{key}.cache"
    
    def _cleanup(self):
        """清理过期缓存"""
        current_size = sum(
            f.stat().st_size for f in self.cache_dir.glob("*.cache")
        )
        
        if current_size < self.max_size:
            return
        
        # 按时间排序删除最旧的
        files = sorted(
            self.cache_dir.glob("*.cache"),
            key=lambda f: f.stat().st_mtime
        )
        
        for f in files:
            if current_size <= self.max_size * 0.8:
                break
            size = f.stat().st_size
            f.unlink()
            current_size -= size
            
            # 从索引中移除
            for key, info in list(self.index.items()):
                if info.get('file') == f.name:
                    del self.index[key]
    
    def get(self, url: str) -> bytes:
        """获取缓存内容"""
        key = self._get_cache_key(url)
        
        if key not in self.index:
            return None
        
        info = self.index[key]
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            del self.index[key]
            self._save_index()
            return None
        
        # 检查是否过期（默认7天）
        if time.time() - info.get('time', 0) > 7 * 24 * 3600:
            cache_path.unlink()
            del self.index[key]
            self._save_index()
            return None
        
        with open(cache_path, 'rb') as f:
            return f.read()
    
    def set(self, url: str, content: bytes, metadata: dict = None):
        """设置缓存内容"""
        key = self._get_cache_key(url)
        cache_path = self._get_cache_path(key)
        
        # 清理空间
        self._cleanup()
        
        # 写入文件
        with open(cache_path, 'wb') as f:
            f.write(content)
        
        # 更新索引
        self.index[key] = {
            'url': url,
            'time': time.time(),
            'size': len(content),
            'file': cache_path.name,
            'metadata': metadata or {}
        }
        self._save_index()
    
    def clear(self):
        """清空缓存"""
        for f in self.cache_dir.glob("*.cache"):
            f.unlink()
        self.index.clear()
        self._save_index()
    
    def stats(self) -> dict:
        """获取缓存统计"""
        total_size = sum(
            f.stat().st_size for f in self.cache_dir.glob("*.cache")
        )
        return {
            'files': len(self.index),
            'total_size_mb': round(total_size / 1024 / 1024, 2),
            'max_size_mb': self.max_size / 1024 / 1024,
        }

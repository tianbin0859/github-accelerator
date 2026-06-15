"""速度测试模块 - 镜像源测速"""
import time
import requests
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from .config import MIRRORS, TIMEOUT


class SpeedTester:
    """镜像源速度测试器"""
    
    TEST_URL = "https://github.com/github/hello-world/archive/refs/heads/master.zip"
    
    def __init__(self):
        self.results = []
    
    def test_single(self, mirror: str) -> dict:
        """测试单个镜像源"""
        test_url = f"{mirror}/{self.TEST_URL}"
        
        start_time = time.time()
        try:
            resp = requests.head(
                test_url, 
                timeout=TIMEOUT,
                allow_redirects=True
            )
            elapsed = time.time() - start_time
            
            return {
                'mirror': mirror,
                'status': resp.status_code,
                'response_time': round(elapsed, 3),
                'available': resp.status_code < 500,
                'error': None
            }
        except requests.exceptions.Timeout:
            return {
                'mirror': mirror,
                'status': 0,
                'response_time': TIMEOUT,
                'available': False,
                'error': 'timeout'
            }
        except Exception as e:
            return {
                'mirror': mirror,
                'status': 0,
                'response_time': 0,
                'available': False,
                'error': str(e)
            }
    
    def test_all(self, max_workers: int = 5) -> list:
        """测试所有镜像源"""
        self.results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.test_single, mirror): mirror 
                for mirror in MIRRORS
            }
            
            for future in as_completed(futures):
                result = future.result()
                self.results.append(result)
        
        # 按响应时间排序
        self.results.sort(key=lambda x: (
            not x['available'],  # 可用的排在前面
            x['response_time']   # 响应时间短的排在前面
        ))
        
        return self.results
    
    def get_fastest(self) -> str:
        """获取最快的可用镜像源"""
        if not self.results:
            self.test_all()
        
        available = [r for r in self.results if r['available']]
        if available:
            return available[0]['mirror']
        
        return MIRRORS[0]  # 默认返回第一个
    
    def print_report(self):
        """打印测速报告"""
        from colorama import Fore, Style
        
        print(f"\n{Fore.CYAN}╔══════════════════════════════════════════╗")
        print(f"║         镜像源速度测试报告               ║")
        print(f"╚══════════════════════════════════════════╝{Style.RESET_ALL}\n")
        
        for i, result in enumerate(self.results, 1):
            status = f"{Fore.GREEN}✅" if result['available'] else f"{Fore.RED}❌"
            time_str = f"{result['response_time']:.3f}s" if result['available'] else "N/A"
            error = f" ({result['error']})" if result['error'] else ""
            
            print(f"{i:2d}. {status} {result['mirror']:40s} {time_str:10s}{error}{Style.RESET_ALL}")
        
        available_count = len([r for r in self.results if r['available']])
        print(f"\n{Fore.CYAN}总计: {len(self.results)} 个镜像源 | {Fore.GREEN}{available_count} 个可用{Style.RESET_ALL}")

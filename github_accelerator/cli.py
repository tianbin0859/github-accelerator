"""CLI 命令行接口"""
import click
import sys
import os
import subprocess
from colorama import init, Fore, Style

from .config import DEFAULT_PORT, HOSTS_PATH, GITHUB_IPS
from .proxy import ProxyDownloader, URLConverter
from .server import start_proxy_server
from .hosts_manager import HostsManager
from .cache import FileCache
from .speed_tester import SpeedTester
from .mirror_updater import MirrorUpdater

init(autoreset=True)


def print_banner():
    """打印启动横幅"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════╗
║     GitHub Accelerator v1.0.0            ║
║     多镜像源自动切换 | 极速下载          ║
╚══════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


@click.group()
@click.version_option(version="1.0.0", prog_name="ghacc")
def main():
    """GitHub 加速器 - 让 GitHub 访问飞起来"""
    pass


@main.command()
@click.argument('url')
@click.option('-o', '--output', help='输出文件名')
@click.option('-q', '--quiet', is_flag=True, help='静默模式')
def download(url, output, quiet):
    """加速下载 GitHub 文件"""
    if not quiet:
        print_banner()
        print(f"{Fore.YELLOW}📥 正在加速下载...{Style.RESET_ALL}")
        print(f"{Fore.WHITE}URL: {url}{Style.RESET_ALL}")
    
    downloader = ProxyDownloader()
    
    try:
        resp = downloader.download(url, stream=True)
        
        if resp.status_code != 200:
            print(f"{Fore.RED}❌ 下载失败: HTTP {resp.status_code}{Style.RESET_ALL}")
            sys.exit(1)
        
        # 确定输出文件名
        if not output:
            output = url.split('/')[-1] or 'download'
        
        # 获取文件大小
        total_size = int(resp.headers.get('content-length', 0))
        
        if not quiet:
            size_str = f"{total_size / 1024 / 1024:.1f} MB" if total_size else "未知"
            print(f"{Fore.GREEN}✅ 连接成功 | 大小: {size_str}{Style.RESET_ALL}")
        
        # 流式写入文件
        downloaded = 0
        with open(output, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if not quiet and total_size:
                        percent = (downloaded / total_size) * 100
                        print(f"\r{Fore.CYAN}⏳ 下载进度: {percent:.1f}%{Style.RESET_ALL}", end='')
        
        if not quiet:
            print(f"\n{Fore.GREEN}✅ 下载完成: {output}{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"{Fore.RED}❌ 错误: {e}{Style.RESET_ALL}")
        sys.exit(1)


@main.command()
@click.argument('url')
@click.option('-d', '--depth', default=1, help='克隆深度')
@click.option('-b', '--branch', help='指定分支')
def clone(url, depth, branch):
    """加速 git clone"""
    print_banner()
    
    converter = URLConverter()
    downloader = ProxyDownloader()
    
    # 转换 URL
    if converter.is_github_url(url):
        accel_url = downloader.get_accelerated_url(url)
        print(f"{Fore.YELLOW}🚀 使用加速源...{Style.RESET_ALL}")
        print(f"{Fore.WHITE}原始: {url}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}加速: {accel_url}{Style.RESET_ALL}")
    else:
        accel_url = url
        print(f"{Fore.YELLOW}⚠️ 非 GitHub URL，直接克隆{Style.RESET_ALL}")
    
    # 构建 git clone 命令
    cmd = ['git', 'clone']
    if depth > 0:
        cmd.extend(['--depth', str(depth)])
    if branch:
        cmd.extend(['--branch', branch])
    cmd.append(accel_url)
    
    print(f"{Fore.CYAN}⏳ 开始克隆...{Style.RESET_ALL}")
    
    try:
        result = subprocess.run(cmd, check=True)
        print(f"{Fore.GREEN}✅ 克隆完成!{Style.RESET_ALL}")
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}❌ 克隆失败: {e}{Style.RESET_ALL}")
        sys.exit(1)


@main.command()
@click.option('-p', '--port', default=DEFAULT_PORT, help='监听端口')
@click.option('-h', '--host', default='127.0.0.1', help='监听地址')
def proxy(port, host):
    """启动本地代理服务器"""
    print_banner()
    print(f"{Fore.YELLOW}🌐 启动本地代理服务器...{Style.RESET_ALL}")
    print(f"{Fore.WHITE}地址: http://{host}:{port}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}按 Ctrl+C 停止{Style.RESET_ALL}\n")
    
    try:
        start_proxy_server(host, port)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}👋 服务器已停止{Style.RESET_ALL}")


@main.command()
@click.option('--check', is_flag=True, help='检查当前 hosts 状态')
@click.option('--apply', is_flag=True, help='应用 GitHub 加速 hosts')
@click.option('--remove', is_flag=True, help='移除 GitHub 加速 hosts')
def hosts(check, apply, remove):
    """管理 hosts 文件加速"""
    print_banner()
    
    manager = HostsManager(HOSTS_PATH)
    
    if check:
        print(f"{Fore.YELLOW}🔍 检查 hosts 状态...{Style.RESET_ALL}")
        status = manager.check_status()
        for domain, ip in status.items():
            if ip:
                print(f"{Fore.GREEN}✅ {domain} -> {ip}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}❌ {domain} -> 未配置{Style.RESET_ALL}")
    
    elif apply:
        print(f"{Fore.YELLOW}📝 应用 GitHub 加速 hosts...{Style.RESET_ALL}")
        try:
            manager.apply(GITHUB_IPS)
            print(f"{Fore.GREEN}✅ hosts 已更新!{Style.RESET_ALL}")
            print(f"{Fore.CYAN}💡 提示: 可能需要刷新 DNS 缓存{Style.RESET_ALL}")
            if os.name == 'nt':
                print(f"{Fore.WHITE}   ipconfig /flushdns{Style.RESET_ALL}")
            else:
                print(f"{Fore.WHITE}   sudo killall -HUP mDNSResponder{Style.RESET_ALL}")
        except PermissionError:
            print(f"{Fore.RED}❌ 权限不足，请使用 sudo 运行{Style.RESET_ALL}")
            sys.exit(1)
    
    elif remove:
        print(f"{Fore.YELLOW}🗑️ 移除 GitHub 加速 hosts...{Style.RESET_ALL}")
        try:
            manager.remove(GITHUB_IPS)
            print(f"{Fore.GREEN}✅ hosts 已清理!{Style.RESET_ALL}")
        except PermissionError:
            print(f"{Fore.RED}❌ 权限不足，请使用 sudo 运行{Style.RESET_ALL}")
            sys.exit(1)
    
    else:
        print(f"{Fore.CYAN}ℹ️ 用法:{Style.RESET_ALL}")
        print(f"  ghacc hosts --check    检查状态")
        print(f"  ghacc hosts --apply    应用加速")
        print(f"  ghacc hosts --remove   移除加速")


@main.command()
def status():
    """检查镜像源状态"""
    print_banner()
    print(f"{Fore.YELLOW}🔍 检查镜像源健康状态...{Style.RESET_ALL}\n")
    
    from .proxy import MirrorManager
    
    manager = MirrorManager()
    
    for mirror in manager.mirrors:
        healthy = manager.health_check(mirror)
        status_icon = f"{Fore.GREEN}✅" if healthy else f"{Fore.RED}❌"
        print(f"{status_icon} {mirror}{Style.RESET_ALL}")


@main.command()
@click.option('-f', '--full', is_flag=True, help='完整测试所有镜像源')
def speedtest(full):
    """测试镜像源速度"""
    print_banner()
    
    tester = SpeedTester()
    
    if full:
        results = tester.test_all()
        tester.print_report()
    else:
        # 快速测试：只测试最快的3个
        print(f"{Fore.YELLOW}⚡ 快速测速中...{Style.RESET_ALL}\n")
        results = tester.test_all(max_workers=3)
        fastest = tester.get_fastest()
        
        if fastest:
            print(f"{Fore.GREEN}✅ 最快镜像源: {fastest}{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}❌ 无可用镜像源{Style.RESET_ALL}")


@main.command()
@click.option('-c', '--clear', is_flag=True, help='清理缓存')
@click.option('-s', '--stats', is_flag=True, help='查看缓存统计')
def cache(clear, stats):
    """管理本地缓存"""
    print_banner()
    
    file_cache = FileCache()
    
    if clear:
        print(f"{Fore.YELLOW}🗑️ 清理缓存中...{Style.RESET_ALL}")
        file_cache.clear()
        print(f"{Fore.GREEN}✅ 缓存已清理{Style.RESET_ALL}")
    
    elif stats:
        print(f"{Fore.YELLOW}📊 缓存统计:{Style.RESET_ALL}")
        s = file_cache.stats()
        print(f"  文件数: {s['files']}")
        print(f"  总大小: {s['total_size_mb']} MB / {s['max_size_mb']} MB")
    
    else:
        print(f"{Fore.CYAN}ℹ️ 用法:{Style.RESET_ALL}")
        print(f"  ghacc cache --clear   清理缓存")
        print(f"  ghacc cache --stats   查看统计")


@main.command()
@click.option('-f', '--force', is_flag=True, help='强制更新')
def update(force):
    """更新镜像源列表"""
    print_banner()
    
    updater = MirrorUpdater()
    
    print(f"{Fore.YELLOW}🔄 更新镜像源...{Style.RESET_ALL}")
    result = updater.update(force=force)
    
    if result['success']:
        if result['updated']:
            print(f"{Fore.GREEN}✅ {result['message']}{Style.RESET_ALL}")
        else:
            print(f"{Fore.CYAN}ℹ️ {result['message']}{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}❌ 更新失败{Style.RESET_ALL}")


if __name__ == '__main__':
    main()

"""配置模块"""
import os

# 加速镜像源列表（按优先级排序）
MIRRORS = [
    "https://gh.hcs.icu",              # 香港CDN
    "https://gh.api.99988866.xyz",     # 国内节点
    "https://ghproxy.com",             # 公共代理
    "https://mirror.ghproxy.com",      # 备用节点
    "https://ghps.cc",                 # 加速节点
    "https://gh.idayer.com",           # 国内节点
    "https://gitclone.com",            # 国内节点
    "https://gh.api.99988866.xyz",     # 备用
    "https://gh.flyinbug.top",         # 国内节点
    "https://gh.atgw.io",              # 国际节点
    "https://gh.api.99988866.xyz",     # 备用
    "https://ghproxy.net",             # 公共代理
    "https://ghps.cc",                 # 备用
    "https://gh.api.99988866.xyz",     # 备用
    "https://gh.api.99988866.xyz",     # 备用
]

# GitHub 域名
GITHUB_DOMAINS = [
    "github.com",
    "raw.githubusercontent.com",
    "gist.github.com",
    "api.github.com",
]

# 文件大小限制（超过则直接返回原地址，单位：字节）
MAX_FILE_SIZE = int(os.environ.get("GHACC_MAX_SIZE", 100 * 1024 * 1024))  # 100MB

# 超时设置
TIMEOUT = int(os.environ.get("GHACC_TIMEOUT", 30))

# 重试次数
MAX_RETRIES = int(os.environ.get("GHACC_RETRIES", 3))

# 本地代理服务器默认端口
DEFAULT_PORT = int(os.environ.get("GHACC_PORT", 8080))

# Hosts 文件路径
HOSTS_PATH = os.environ.get("GHACC_HOSTS_PATH", 
    "/etc/hosts" if os.name != "nt" else r"C:\Windows\System32\drivers\etc\hosts")

# GitHub IP 加速节点（用于 hosts 模式）
GITHUB_IPS = {
    "github.com": "140.82.114.4",
    "api.github.com": "140.82.114.5",
    "raw.githubusercontent.com": "185.199.108.133",
    "gist.github.com": "140.82.114.4",
}

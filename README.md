# GitHub 加速器 v1.0.0

> 多镜像源自动切换，让 GitHub 访问飞起来

## 功能特性

- 🚀 **多镜像源自动切换** - 8个加速节点，失败自动切换
- 📥 **加速下载** - 支持 release、raw、archive 文件下载
- 🔄 **加速 git clone** - 自动转换 clone URL
- 🌐 **本地代理服务器** - 启动后浏览器直接访问加速
- 📝 **hosts 管理** - 系统级 hosts 加速（可选）
- 🐳 **Docker 支持** - 一键容器化部署

## 安装

```bash
# 本地安装
pip install -e .

# 或 Docker 运行
docker build -t github-accelerator .
docker run -p 8080:8080 github-accelerator
```

## 使用方法

### 1. 加速下载

```bash
ghacc download https://github.com/user/repo/releases/download/v1.0/app.zip
```

### 2. 加速 git clone

```bash
ghacc clone https://github.com/user/repo.git
```

### 3. 启动本地代理服务器

```bash
ghacc proxy -p 8080
```

然后浏览器访问：`http://127.0.0.1:8080/https://github.com/...`

### 4. hosts 加速（系统级）

```bash
# 检查状态
ghacc hosts --check

# 应用加速（需要 sudo）
sudo ghacc hosts --apply

# 移除加速
sudo ghacc hosts --remove
```

### 5. 检查镜像源状态

```bash
ghacc status
```

## 加速源列表

| 镜像源 | 地区 |
|--------|------|
| gh.hcs.icu | 香港 CDN |
| gh.api.99988866.xyz | 国内节点 |
| ghproxy.com | 公共代理 |
| mirror.ghproxy.com | 备用节点 |
| ghps.cc | 加速节点 |
| gh.idayer.com | 国内节点 |
| gitclone.com | 国内节点 |

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| GHACC_MAX_SIZE | 100MB | 文件大小限制 |
| GHACC_TIMEOUT | 30 | 请求超时（秒） |
| GHACC_RETRIES | 3 | 失败重试次数 |
| GHACC_PORT | 8080 | 代理服务器端口 |

## 技术架构

```
┌─────────────────────────────────────────┐
│           GitHub Accelerator            │
├─────────────────────────────────────────┤
│  CLI Layer  │  ghacc command handler    │
├─────────────────────────────────────────┤
│  Core Layer │  URL转换 + 镜像源管理      │
├─────────────────────────────────────────┤
│  Proxy Layer│  requests流式代理          │
├─────────────────────────────────────────┤
│  Mirror Pool│  多源轮询 + 健康检查        │
└─────────────────────────────────────────┘
```

## 参考项目

- [hunshcn/gh-proxy](https://github.com/hunshcn/gh-proxy) - 8820⭐ Python反向代理
- [feng2208/github-hosts](https://github.com/feng2208/github-hosts) - 362⭐ hosts文件管理

## License

MIT

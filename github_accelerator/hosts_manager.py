"""Hosts 文件管理器"""
import os
import re
from datetime import datetime


class HostsManager:
    """管理系统的 hosts 文件"""
    
    MARKER_START = "# === GitHub Accelerator START ==="
    MARKER_END = "# === GitHub Accelerator END ==="
    
    def __init__(self, hosts_path: str):
        self.hosts_path = hosts_path
    
    def read_hosts(self) -> str:
        """读取 hosts 文件内容"""
        try:
            with open(self.hosts_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return ""
    
    def write_hosts(self, content: str):
        """写入 hosts 文件"""
        with open(self.hosts_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def check_status(self) -> dict:
        """检查当前 GitHub 加速状态"""
        content = self.read_hosts()
        status = {}
        
        # 检查是否已配置
        has_marker = self.MARKER_START in content
        
        # 提取配置的IP
        for line in content.split('\n'):
            line = line.strip()
            if line.startswith('#') or not line:
                continue
            
            parts = line.split()
            if len(parts) >= 2:
                ip, domain = parts[0], parts[1]
                if 'github' in domain:
                    status[domain] = ip
        
        return status
    
    def apply(self, github_ips: dict):
        """应用 GitHub 加速 hosts"""
        content = self.read_hosts()
        
        # 如果已存在标记，先移除
        if self.MARKER_START in content:
            content = self._remove_section(content)
        
        # 构建新的 hosts 条目
        hosts_entries = []
        hosts_entries.append(f"\n{self.MARKER_START}")
        hosts_entries.append(f"# 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        hosts_entries.append("# GitHub 加速器自动配置")
        
        for domain, ip in github_ips.items():
            hosts_entries.append(f"{ip}\t{domain}")
        
        hosts_entries.append(self.MARKER_END)
        
        # 追加到文件末尾
        new_content = content.rstrip() + '\n' + '\n'.join(hosts_entries) + '\n'
        self.write_hosts(new_content)
    
    def remove(self, github_ips: dict):
        """移除 GitHub 加速 hosts"""
        content = self.read_hosts()
        
        if self.MARKER_START in content:
            content = self._remove_section(content)
            self.write_hosts(content)
    
    def _remove_section(self, content: str) -> str:
        """移除 GitHub Accelerator 配置段"""
        lines = content.split('\n')
        new_lines = []
        in_section = False
        
        for line in lines:
            if line.strip() == self.MARKER_START:
                in_section = True
                continue
            if line.strip() == self.MARKER_END:
                in_section = False
                continue
            if not in_section:
                new_lines.append(line)
        
        return '\n'.join(new_lines)

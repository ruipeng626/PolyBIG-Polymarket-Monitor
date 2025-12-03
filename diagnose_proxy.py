"""
代理诊断脚本
"""

import socket
import sys

PROXY_HOST = "113.154.66.154"
PROXY_PORT = 1080

print("=" * 60)
print("【SOCKS5 代理诊断】")
print("=" * 60)
print(f"代理地址: {PROXY_HOST}")
print(f"代理端口: {PROXY_PORT}")
print()

# 测试网络连接
print("1️⃣  测试网络连接...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    result = sock.connect_ex((PROXY_HOST, PROXY_PORT))
    
    if result == 0:
        print(f"✅ 可以连接到 {PROXY_HOST}:{PROXY_PORT}")
    else:
        print(f"❌ 无法连接到 {PROXY_HOST}:{PROXY_PORT}")
        print(f"   错误代码: {result}")
        if result == 111:
            print("   原因: 连接被拒绝")
        elif result == 113:
            print("   原因: 没有路由到主机")
        elif result == 101:
            print("   原因: 网络不可达")
    sock.close()
except Exception as e:
    print(f"❌ 错误: {e}")

print()
print("2️⃣  测试 DNS 解析...")
try:
    ip = socket.gethostbyname(PROXY_HOST)
    print(f"✅ 解析成功: {PROXY_HOST} -> {ip}")
except socket.gaierror as e:
    print(f"❌ DNS 解析失败: {e}")

print()
print("=" * 60)
print("诊断完成")
print("=" * 60)

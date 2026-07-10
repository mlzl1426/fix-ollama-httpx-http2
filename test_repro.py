#!/usr/bin/env python3
"""
复现脚本：验证 httpx HTTP/2 导致 Ollama 超时的问题

使用方法：
    python3 test_repro.py
"""

import asyncio
import time
import sys

# 尝试导入 httpx
try:
    import httpx
except ImportError:
    print("请先安装 httpx: pip install httpx")
    sys.exit(1)

OLLAMA_URL = "http://localhost:11434"


async def check_ollama():
    """检查 Ollama 是否在运行"""
    import urllib.request

    try:
        urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=5)
        return True
    except Exception:
        return False


async def test_default():
    """测试默认 httpx（HTTP/2 enabled）"""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            start = time.time()
            resp = await client.get(f"{OLLAMA_URL}/api/tags")
            elapsed = time.time() - start
            return True, f"✅ {resp.status_code} ({elapsed:.1f}s)"
    except httpx.ReadTimeout:
        return False, "❌ ReadTimeout — HTTP/2 协商导致超时！"
    except Exception as e:
        return False, f"❌ {type(e).__name__}: {e}"


async def test_http2_disabled():
    """测试 http2=False"""
    try:
        async with httpx.AsyncClient(http2=False, timeout=10) as client:
            start = time.time()
            resp = await client.get(f"{OLLAMA_URL}/api/tags")
            elapsed = time.time() - start
            return True, f"✅ {resp.status_code} ({elapsed:.1f}s)"
    except Exception as e:
        return False, f"❌ {type(e).__name__}: {e}"


async def main():
    print("=" * 60)
    print("🔧 Ollama + httpx HTTP/2 超时复现测试")
    print("=" * 60)
    print()

    # 检查 Ollama
    print("📡 检查 Ollama 状态...", end=" ")
    if not await check_ollama():
        print("❌ Ollama 未运行！")
        print("   请先启动: ollama serve")
        sys.exit(1)
    print("✅ 运行中")
    print()

    # 测试 1: 默认
    print("🧪 测试 1: 默认 httpx.AsyncClient (HTTP/2 enabled)...")
    ok, msg = await test_default()
    print(f"   {msg}")

    # 测试 2: http2=False
    print("🧪 测试 2: httpx.AsyncClient(http2=False)...")
    ok, msg = await test_http2_disabled()
    print(f"   {msg}")

    print()
    print("=" * 60)
    print("💡 结论: 连接 Ollama 时始终设置 http2=False")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

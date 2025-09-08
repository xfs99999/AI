#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键安装脚本
自动安装所需依赖包
"""

import subprocess
import sys
import platform

def install_dependencies():
    """安装项目依赖"""
    print("🔧 课表管理工具 - 一键安装")
    print("=" * 40)
    
    # 检查Python版本
    python_version = sys.version_info
    print(f"🐍 Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    
    # 需要安装的包
    packages = [
        "pandas>=1.3.0",
        "openpyxl>=3.0.0"
    ]
    
    # Windows系统额外安装通知库
    if platform.system() == "Windows":
        packages.append("win10toast>=0.9")
    
    print("📦 开始安装依赖包...")
    
    for package in packages:
        try:
            print(f"  正在安装: {package}")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  ✅ {package.split('>=')[0]} 安装成功")
        except subprocess.CalledProcessError:
            print(f"  ❌ {package} 安装失败")
            return False
    
    print("\n🎉 所有依赖安装完成!")
    print("💡 现在可以运行: python course_schedule_manager.py")
    return True

def check_installation():
    """检查安装状态"""
    print("\n🔍 检查安装状态...")
    
    try:
        import pandas
        print(f"✅ pandas {pandas.__version__}")
    except ImportError:
        print("❌ pandas 未安装")
        return False
    
    try:
        import openpyxl
        print(f"✅ openpyxl {openpyxl.__version__}")
    except ImportError:
        print("❌ openpyxl 未安装")
        return False
    
    if platform.system() == "Windows":
        try:
            import win10toast
            print("✅ win10toast (Windows通知支持)")
        except ImportError:
            print("⚠️ win10toast 未安装 (Windows通知功能不可用)")
    
    return True

if __name__ == "__main__":
    if install_dependencies():
        check_installation()
        print("\n🚀 安装完成! 可以开始使用课表管理工具了!")
    else:
        print("\n❌ 安装过程中出现错误，请检查网络连接或手动安装依赖")
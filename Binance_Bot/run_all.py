# run_all.py - SIMPLE VERSION (like old code)
import os
import subprocess
import time
import sys

def check_dependencies():
    """Kiểm tra file cần thiết"""
    print("🔍 Checking files...")
    
    required_files = [
        "server.py",
        "config.py",
        os.path.join("bybit", "bybit_utils.py")
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - NOT FOUND")
            return False
    
    return True

def start_ngrok_in_cmd():
    """Mở CMD riêng cho ngrok (giống code cũ)"""
    print("\n🚀 Starting ngrok in separate CMD window...")
    
    if not os.path.exists("ngrok.exe"):
        print("❌ ngrok.exe not found!")
        print("   Download from: https://ngrok.com/download")
        return False
    
    try:
        # Mở CMD mới với ngrok - GIỐNG CODE CŨ
        subprocess.Popen(
            "start cmd /k ngrok.exe http 9000",
            shell=True
        )
        print("✅ ngrok CMD window opened")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def start_server_in_cmd():
    """Mở CMD riêng cho server"""
    print("\n🚀 Starting server in separate CMD window...")
    
    try:
        # Mở CMD mới với server
        subprocess.Popen(
            "start cmd /k python server.py",
            shell=True
        )
        print("✅ Server CMD window opened")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Hàm chính"""
    print("=" * 60)
    print("🤖 BINANCE BOT - SIMPLE LAUNCHER")
    print("=" * 60)
    
    # Kiểm tra dependencies
    if not check_dependencies():
        print("\n❌ Missing required files!")
        input("Press Enter to exit...")
        return
    
    # Mở CMD cho server
    start_server_in_cmd()
    
    # Chờ server khởi động
    print("\n⏳ Waiting for server to start (5 seconds)...")
    time.sleep(5)
    
    # Mở CMD cho ngrok
    start_ngrok_in_cmd()
    
    print("\n" + "=" * 60)
    print("🎯 LAUNCH COMPLETE")
    print("=" * 60)
    print("\n📋 Two CMD windows opened:")
    print("   1. Webhook Server (Flask)")
    print("   2. Ngrok Tunnel")
    
    print("\n🌐 Get ngrok URL from ngrok CMD window")
    print("📋 Copy to TradingView Alert")
    
    print("\n💡 Press Enter to exit this launcher...")
    print("   (Server and ngrok will keep running)")
    input()

if __name__ == "__main__":
    main()
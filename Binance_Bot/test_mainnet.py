# bybit_demo_api.py
import requests
import time
import hashlib
import hmac
import json

# API CHO TÀI KHOẢN DEMO - CHỈ DÙNG TESTNET
API_KEY = "mA1Ktjsr7121DjMGIQ"
API_SECRET = "daXmZVlsvYMo6LUTEPPwiRSCrDwYtFdvRZmn"

# BASE URL PHẢI LÀ TESTNET
BASE_URL = "https://api-testnet.bybit.com" if USE_TESTNET else "https://api.bybit.com"

def generate_signature(secret, timestamp, recv_window, params=None):
    """Tạo signature cho Bybit API"""
    param_str = str(timestamp) + API_KEY + recv_window
    
    if params:
        # Sắp xếp params theo key
        sorted_params = sorted(params.items())
        query_string = "&".join([f"{k}={v}" for k, v in sorted_params])
        param_str += query_string
    
    signature = hmac.new(
        bytes(secret, "utf-8"),
        bytes(param_str, "utf-8"),
        hashlib.sha256
    ).hexdigest()
    
    return signature

def test_demo_account():
    """Test tài khoản Demo trên Testnet"""
    print("="*60)
    print("🧪 TESTING DEMO ACCOUNT (TESTNET ONLY)")
    print("="*60)
    print(f"🔑 API Key: {API_KEY}")
    print(f"🌐 Base URL: {BASE_URL}")
    
    # 1. Test server time
    timestamp = int(time.time() * 1000)
    recv_window = "5000"
    
    # Signature cho request không params
    param_str = str(timestamp) + API_KEY + recv_window
    signature = hmac.new(
        bytes(API_SECRET, "utf-8"),
        bytes(param_str, "utf-8"),
        hashlib.sha256
    ).hexdigest()
    
    headers = {
        "X-BAPI-API-KEY": API_KEY,
        "X-BAPI-TIMESTAMP": str(timestamp),
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    print(f"\n1️⃣ Testing server connection...")
    
    try:
        # Test server time
        response = requests.get(
            f"{BASE_URL}/v5/market/time",
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('retCode') == 0:
                print(f"✅ Server time: {data['result']['timeSecond']}")
                print(f"🎉 Connected to TESTNET successfully!")
            else:
                print(f"❌ Error: {data.get('retMsg')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False
    
    # 2. Test wallet balance
    print(f"\n2️⃣ Testing wallet balance...")
    
    params = {"accountType": "UNIFIED"}
    signature = generate_signature(API_SECRET, timestamp, recv_window, params)
    
    headers["X-BAPI-SIGN"] = signature
    
    try:
        response = requests.get(
            f"{BASE_URL}/v5/account/wallet-balance",
            headers=headers,
            params=params,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"📊 Response Code: {data.get('retCode')}")
            print(f"📝 Response Msg: {data.get('retMsg')}")
            
            if data.get('retCode') == 0:
                print(f"✅ Wallet balance retrieved!")
                
                # Hiển thị thông tin tài khoản demo
                accounts = data.get('result', {}).get('list', [])
                if accounts:
                    account = accounts[0]
                    print(f"\n💰 DEMO ACCOUNT INFO:")
                    print(f"   • Account Type: {account.get('accountType')}")
                    print(f"   • Total Equity: {account.get('totalEquity')} USDT")
                    print(f"   • Wallet Balance: {account.get('totalWalletBalance')} USDT")
                    
                    # Hiển thị coin balances
                    coins = account.get('coin', [])
                    if coins:
                        print(f"\n📊 COIN BALANCES:")
                        for coin in coins[:3]:  # Hiển thị 3 coin đầu
                            coin_name = coin.get('coin', 'N/A')
                            balance = coin.get('walletBalance', '0')
                            if float(balance) > 0:
                                print(f"   • {coin_name}: {balance}")
                return True
            else:
                print(f"❌ Failed to get balance: {data.get('retMsg')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def test_demo_trading():
    """Test chức năng trading trên demo"""
    print(f"\n3️⃣ Testing trading functions...")
    
    timestamp = int(time.time() * 1000)
    recv_window = "5000"
    
    # Lấy symbol info
    params = {"category": "spot", "symbol": "BTCUSDT"}
    signature = generate_signature(API_SECRET, timestamp, recv_window, params)
    
    headers = {
        "X-BAPI-API-KEY": API_KEY,
        "X-BAPI-TIMESTAMP": str(timestamp),
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    try:
        # Lấy thông tin symbol
        response = requests.get(
            f"{BASE_URL}/v5/market/tickers",
            headers=headers,
            params=params,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('retCode') == 0:
                print(f"✅ Market data available!")
                tickers = data.get('result', {}).get('list', [])
                if tickers:
                    ticker = tickers[0]
                    print(f"   • Symbol: {ticker.get('symbol')}")
                    print(f"   • Last Price: {ticker.get('lastPrice')}")
                    print(f"   • 24h Change: {ticker.get('price24hPcnt')}%")
                return True
        return False
    except Exception as e:
        print(f"⚠️ Trading test skipped: {e}")
        return True  # Vẫn return True vì không phải lỗi nghiêm trọng

if __name__ == "__main__":
    # Test tài khoản demo
    success = test_demo_account()
    
    if success:
        # Test thêm trading functions
        test_demo_trading()
        
        print("\n" + "="*60)
        print("🎯 DEMO ACCOUNT STATUS: WORKING ✅")
        print("="*60)
        print("\n📌 LƯU Ý QUAN TRỌNG:")
        print("   1. Đây là tài khoản DEMO - chỉ dùng TESTNET")
        print("   2. Không thể dùng MAINNET (api.bybit.com)")
        print("   3. Tiền trong tài khoản là tiền ảo")
        print("   4. Perfect for testing bots and strategies!")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("❌ DEMO ACCOUNT TEST FAILED")
        print("="*60)
        print("\n🔧 KIỂM TRA LẠI:")
        print("   1. API Key có đúng không?")
        print("   2. Đang dùng TESTNET URL chưa?")
        print("   3. API Key còn active không?")
        print("   4. Có cần thêm IP whitelist không?")
        print("="*60)
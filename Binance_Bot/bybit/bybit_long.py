import requests
import time
import hashlib
import hmac
import json

API_KEY = "dJP4hh7PaeUsIifMkt"
API_SECRET = "c4efOfJOEa2CpOJUoms6KcWzZFX9G12jnIKJ"
BASE_URL = "https://api-demo.bybit.com"

def tao_chu_ky(secret, timestamp, recv_window, payload_string=""):
    """Tạo chữ ký HMAC SHA256"""
    param_str = f"{timestamp}{API_KEY}{recv_window}{payload_string}"
    return hmac.new(
        bytes(secret, "utf-8"),
        bytes(param_str, "utf-8"),
        hashlib.sha256
    ).hexdigest()

def dat_lenh_limit_long():
    """Đặt lệnh LIMIT LONG (mua) BTCUSDT ở giá 80,000 USDT"""
    
    symbol = "BTCUSDT"
    side = "Buy"           # Long = Mua
    order_type = "Limit"   # Lệnh giới hạn
    qty = "0.001"          # Khối lượng: 0.001 BTC
    price = "80000"        # Giá mục tiêu: 80,000 USDT
    
    # 1. Kiểm tra giá hiện tại
    print("📊 Đang kiểm tra giá BTCUSDT...")
    
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    param_str = f"category=linear&symbol={symbol}"
    signature = tao_chu_ky(API_SECRET, timestamp, recv_window, param_str)
    
    headers = {
        "X-BAPI-API-KEY": API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    ticker_response = requests.get(
        f"{BASE_URL}/v5/market/tickers",
        headers=headers,
        params={"category": "linear", "symbol": symbol}
    )
    ticker_data = ticker_response.json()
    
    if ticker_data.get('retCode') == 0:
        current_price = ticker_data['result']['list'][0]['lastPrice']
        print(f"💰 Giá BTCUSDT hiện tại: {current_price} USDT")
        print(f"🎯 Giá đặt lệnh Long: {price} USDT")
        
        if float(current_price) > float(price):
            print(f"⚠️  Cảnh báo: Giá hiện tại ({current_price}) CAO HƠN giá đặt ({price})")
            print("   Lệnh Limit Long sẽ ở trạng thái CHỜ cho đến khi giá GIẢM xuống 80K")
        else:
            print(f"✅ Giá hiện tại ({current_price}) THẤP HƠN hoặc BẰNG giá đặt ({price})")
            print("   Lệnh có thể được khớp ngay nếu có người bán ở giá này")
    else:
        print(f"❌ Lỗi khi lấy giá: {ticker_data.get('retMsg')}")
    
    # 2. Đặt lệnh Limit Long
    print(f"\n🔄 Đang đặt lệnh LIMIT LONG {qty} BTC ở giá {price}...")
    
    # ⚠️ QUAN TRỌNG: Dùng positionIdx giống với lệnh Short đã thành công
    # Nếu lệnh Short dùng positionIdx=0 thành công -> dùng 0
    # Nếu lệnh Short dùng positionIdx=2 thành công -> dùng 1 (vì Buy trong Hedge Mode)
    
    position_idx = 0  # Mặc định cho One-Way Mode
    
    # Nếu lệnh Short trước đó bạn dùng positionIdx=2 (Hedge Mode - Short)
    # thì đổi dòng trên thành: position_idx = 1  # Hedge Mode - Long
    
    order_data = {
        "category": "linear",
        "symbol": symbol,
        "side": side,
        "orderType": order_type,
        "qty": qty,
        "price": price,
        "timeInForce": "GTC",      # Good Till Cancel
        "positionIdx": position_idx  # Sửa theo chế độ của bạn
    }
    
    endpoint = "/v5/order/create"
    timestamp = str(int(time.time() * 1000))
    payload_string = json.dumps(order_data)
    signature = tao_chu_ky(API_SECRET, timestamp, recv_window, payload_string)
    
    headers = {
        "X-BAPI-API-KEY": API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    response = requests.post(f"{BASE_URL}{endpoint}", headers=headers, data=payload_string)
    result = response.json()
    
    # 3. Hiển thị kết quả
    print("\n" + "="*60)
    print("📋 KẾT QUẢ ĐẶT LỆNH LONG")
    print("="*60)
    
    if result.get('retCode') == 0:
        order_info = result['result']
        print(f"✅ ĐẶT LỆNH THÀNH CÔNG!")
        print(f"   • Order ID: {order_info.get('orderId')}")
        print(f"   • Symbol: {order_info.get('symbol')}")
        print(f"   • Loại: {order_info.get('orderType')} {order_info.get('side')}")
        print(f"   • Khối lượng: {order_info.get('qty')} BTC")
        print(f"   • Giá đặt: {order_info.get('price')} USDT")
        print(f"   • Trạng thái: {order_info.get('orderStatus')}")
        
        if order_info.get('orderStatus') == "New":
            print(f"\n   📌 Lệnh đang CHỜ KHỚP tại giá {price}")
            print(f"   ⏳ Sẽ khớp khi giá BTC ≤ {price} USDT")
            
    else:
        print(f"❌ ĐẶT LỆNH THẤT BẠI!")
        print(f"   • Mã lỗi: {result.get('retCode')}")
        print(f"   • Thông báo: {result.get('retMsg')}")
        
        if result.get('retCode') == 10001:
            print("\n   🔧 Lỗi 'position idx not match position mode'")
            print("   Hãy kiểm tra lại positionIdx:")
            print("   • Nếu lệnh Short trước dùng positionIdx=0 -> giữ nguyên")
            print("   • Nếu lệnh Short trước dùng positionIdx=2 -> đổi thành positionIdx=1")
    
    print("="*60)
    return result

def kiem_tra_lenh_dang_cho():
    """Kiểm tra các lệnh đang chờ khớp"""
    print("\n🔍 Đang kiểm tra lệnh đang chờ...")
    
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    param_str = "category=linear&symbol=BTCUSDT&openOnly=1"
    signature = tao_chu_ky(API_SECRET, timestamp, recv_window, param_str)
    
    headers = {
        "X-BAPI-API-KEY": API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    response = requests.get(
        f"{BASE_URL}/v5/order/realtime",
        headers=headers,
        params={"category": "linear", "symbol": "BTCUSDT", "openOnly": 1}
    )
    result = response.json()
    
    if result.get('retCode') == 0:
        orders = result['result']['list']
        if orders:
            print(f"📋 Tìm thấy {len(orders)} lệnh đang chờ:")
            for order in orders:
                print(f"   • ID: {order['orderId']} | {order['side']} {order['qty']} BTC "
                      f"@ {order['price']} | Trạng thái: {order['orderStatus']}")
        else:
            print("📭 Không có lệnh nào đang chờ")
    else:
        print(f"❌ Lỗi: {result.get('retMsg')}")

# CHẠY CHƯƠNG TRÌNH
if __name__ == "__main__":
    print("🎯 BOT ĐẶT LỆNH LONG BTC FUTURES @ 80K")
    print("⚠️  Đây là tài khoản DEMO - Không dùng tiền thật")
    print("="*60)
    
    # 1. Đặt lệnh Limit Long
    order_result = dat_lenh_limit_long()
    
    # 2. Kiểm tra lệnh đang chờ
    time.sleep(2)
    kiem_tra_lenh_dang_cho()
    
    print("\n✨ Hoàn thành! Kiểm tra tài khoản Demo của bạn để xem lệnh.")
import requests
import time
import hashlib
import hmac
import json

API_KEY = "dJP4hh7PaeUsIifMkt"
API_SECRET = "c4efOfJOEa2CpOJUoms6KcWzZFX9G12jnIKJ"
BASE_URL = "https://api-demo.bybit.com"

def tao_chu_ky(secret, timestamp, recv_window, payload_string=""):
    param_str = f"{timestamp}{API_KEY}{recv_window}{payload_string}"
    return hmac.new(
        bytes(secret, "utf-8"),
        bytes(param_str, "utf-8"),
        hashlib.sha256
    ).hexdigest()

def dat_lenh_limit_short():
    symbol = "BTCUSDT"
    side = "Sell"
    order_type = "Limit"
    qty = "0.001"
    price = "90000"
    
    # 1. Kiểm tra giá trước khi đặt lệnh
    print("📊 Đang kiểm tra giá BTCUSDT...")
    
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    param_str = "category=linear&symbol=BTCUSDT"
    signature = tao_chu_ky(API_SECRET, timestamp, recv_window, param_str)
    
    headers = {
        "X-BAPI-API-KEY": API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    ticker_response = requests.get(f"{BASE_URL}/v5/market/tickers", 
                                  headers=headers, 
                                  params={"category": "linear", "symbol": "BTCUSDT"})
    ticker_data = ticker_response.json()
    
    if ticker_data.get('retCode') == 0:
        current_price = ticker_data['result']['list'][0]['lastPrice']
        print(f"💰 Giá BTCUSDT hiện tại: {current_price} USDT")
        print(f"🎯 Giá đặt lệnh Short: {price} USDT")
        
        if float(current_price) < float(price):
            print(f"⚠️  Lưu ý: Giá hiện tại THẤP HƠN giá đặt.")
            print("   Lệnh sẽ ở trạng thái CHỜ cho đến khi giá tăng lên 90K.")
        else:
            print(f"✅ Giá hiện tại CAO HƠN hoặc BẰNG giá đặt.")
            print("   Lệnh có thể khớp ngay nếu có người mua ở giá này.")
    else:
        print(f"⚠️  Không thể lấy giá: {ticker_data.get('retMsg')}")
    
    # 2. Đặt lệnh Limit Short với positionIdx = 0 (One-Way Mode)
    print(f"\n🔄 Đang đặt lệnh LIMIT SHORT {qty} BTC @ {price} (One-Way Mode)...")
    
    order_data = {
        "category": "linear",
        "symbol": symbol,
        "side": side,
        "orderType": order_type,
        "qty": qty,
        "price": price,
        "timeInForce": "GTC",
        "positionIdx": 0  # ⬅️ CỐ ĐỊNH CHO ONE-WAY MODE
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
    print("📋 KẾT QUẢ ĐẶT LỆNH")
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
        print(f"   • PositionIdx: {order_info.get('positionIdx', '0')}")
        
        if order_info.get('orderStatus') == "New":
            print(f"\n   📌 Lệnh đang CHỜ KHỚP.")
            print(f"   ⏳ Sẽ khớp khi giá BTC ≥ {price} USDT")
            
    else:
        print(f"❌ ĐẶT LỆNH THẤT BẠI!")
        print(f"   • Mã lỗi: {result.get('retCode')}")
        print(f"   • Thông báo: {result.get('retMsg')}")
        
        # Xử lý lỗi phổ biến
        error_code = result.get('retCode')
        if error_code == 10001:
            print("\n   🔧 Sửa lỗi 'position idx not match position mode':")
            print("       Tài khoản của bạn có thể đang ở HEDGE MODE.")
            print("       Hãy thử đổi 'positionIdx': 0 → 2")
        elif error_code == 110001:
            print("\n   💡 Lỗi giá: Giá đặt quá xa giá thị trường.")
        elif error_code == 110004:
            print("\n   💡 Lỗi số dư: Không đủ USDT để đặt lệnh.")
    
    print("="*60)
    return result

# CHẠY CHƯƠNG TRÌNH
if __name__ == "__main__":
    print("🎯 BOT ĐẶT LỆNH SHORT BTC FUTURES")
    print("⚠️  Chế độ: ONE-WAY (positionIdx = 0)")
    print("="*60)
    
    dat_lenh_limit_short()
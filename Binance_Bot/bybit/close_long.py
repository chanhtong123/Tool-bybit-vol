# bybit/close_long.py
import sys
import os

# Fix import path
current_file = os.path.abspath(__file__)
bybit_dir = os.path.dirname(current_file)
root_dir = os.path.dirname(bybit_dir)
sys.path.insert(0, root_dir)
sys.path.insert(0, bybit_dir)

import bybit_utils
import config

def close_long_position(symbol):
    """Đóng toàn bộ vị thế LONG (bán để đóng)"""
    
    # Convert symbol
    bybit_symbol = bybit_utils.convert_symbol(symbol)
    print(f"🎯 ĐÓNG VỊ THẾ LONG")
    print(f"   • Symbol: {symbol} -> {bybit_symbol}")
    
    # 1. Kiểm tra vị thế hiện tại
    print(f"   • Đang kiểm tra vị thế...")
    
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    param_str = f"category=linear&symbol={bybit_symbol}"
    signature = bybit_utils.tao_chu_ky(config.BYBIT_API_SECRET, timestamp, recv_window, param_str)
    
    headers = {
        "X-BAPI-API-KEY": config.BYBIT_API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    response = requests.get(
        f"{config.BASE_URL}/v5/position/list",
        headers=headers,
        params={"category": "linear", "symbol": bybit_symbol}
    )
    position_data = response.json()
    
    if position_data.get('retCode') != 0:
        print(f"❌ Lỗi kiểm tra vị thế: {position_data.get('retMsg')}")
        return False, position_data
    
    positions = position_data['result']['list']
    long_position = None
    
    for pos in positions:
        if pos['side'] == 'Buy' and float(pos['size']) > 0:
            long_position = pos
            break
    
    if not long_position:
        print(f"📭 Không có vị thế LONG nào để đóng")
        return False, {"message": "No long position found"}
    
    # 2. Lấy số lượng cần đóng
    position_size = float(long_position['size'])
    avg_price = float(long_position['avgPrice'])
    
    print(f"   • Vị thế hiện tại:")
    print(f"     - Số lượng: {position_size}")
    print(f"     - Giá vào: {avg_price}")
    print(f"     - PnL: {long_position.get('unrealisedPnl', 'N/A')}")
    
    # 3. Đặt lệnh Market SELL để đóng LONG
    print(f"   • Đang đặt lệnh Market Sell để đóng vị thế...")
    
    result = bybit_utils.place_market_order(
        bybit_symbol, 
        "Sell", 
        position_size
    )
    
    # Log kết quả
    if result.get('retCode') == 0:
        order_info = result['result']
        print(f"✅ ĐÓNG VỊ THẾ THÀNH CÔNG!")
        print(f"   • Order ID: {order_info.get('orderId')}")
        print(f"   • Số lượng: {order_info.get('qty')}")
        print(f"   • Trạng thái: {order_info.get('orderStatus')}")
        
        if 'avgPrice' in order_info and order_info['avgPrice']:
            close_price = float(order_info['avgPrice'])
            print(f"   • Giá đóng: {close_price}")
            
            # Tính lãi/lỗ
            if avg_price > 0:
                pnl_percent = ((close_price - avg_price) / avg_price) * 100
                print(f"   • PnL %: {pnl_percent:.2f}%")
        
        return True, result
    else:
        print(f"❌ ĐÓNG VỊ THẾ THẤT BẠI!")
        print(f"   • Error: {result.get('retMsg')}")
        return False, result

# Thêm requests import
import requests
import time

if __name__ == "__main__":
    if len(sys.argv) >= 2:
        symbol_arg = sys.argv[1]
        close_long_position(symbol_arg)
    else:
        print("🔧 Close LONG Position")
        print("Usage: python close_long.py <symbol>")
        print("Example: python close_long.py LINKUSD")
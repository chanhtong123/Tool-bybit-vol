# bybit/bybit_utils.py
import sys
import os
import requests
import time
import hashlib
import hmac
import json

# ====== FIX IMPORT ======
current_file = os.path.abspath(__file__)
bybit_dir = os.path.dirname(current_file)
root_dir = os.path.dirname(bybit_dir)
sys.path.insert(0, root_dir)

try:
    import config
except ImportError as e:
    print(f"❌ Cannot import config: {e}")
    raise

# ====== CORE FUNCTIONS ======

def convert_symbol(tv_symbol):
    """Convert TradingView symbol to Bybit symbol"""
    if "USDT" in tv_symbol:
        return tv_symbol
    if "USD" in tv_symbol:
        return tv_symbol.replace("USD", "USDT")
    return f"{tv_symbol}USDT"

def tao_chu_ky(secret, timestamp, recv_window, payload_string=""):
    """Tạo chữ ký HMAC SHA256"""
    param_str = str(timestamp) + config.BYBIT_API_KEY + str(recv_window) + payload_string
    return hmac.new(
        bytes(secret, "utf-8"),
        bytes(param_str, "utf-8"),
        hashlib.sha256
    ).hexdigest()

def get_current_price(symbol):
    """Lấy giá hiện tại"""
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    param_str = f"category=linear&symbol={symbol}"
    signature = tao_chu_ky(config.BYBIT_API_SECRET, timestamp, recv_window, param_str)
    
    headers = {
        "X-BAPI-API-KEY": config.BYBIT_API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{config.BASE_URL}/v5/market/tickers",
            headers=headers,
            params={"category": "linear", "symbol": symbol},
            timeout=5
        )
        data = response.json()
        if data.get('retCode') == 0:
            return float(data['result']['list'][0]['lastPrice'])
        else:
            print(f"❌ Lỗi lấy giá: {data.get('retMsg')}")
            return None
    except Exception as e:
        print(f"❌ Request error: {e}")
        return None

def send_signed_request(method, endpoint, params=None):
    """Gửi request có ký tên"""
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    
    if params is None:
        params = {}
    
    # Chuẩn bị payload string
    if method.upper() == "GET":
        param_str = "&".join([f"{k}={v}" for k, v in params.items()])
        payload_string = param_str
    else:
        payload_string = json.dumps(params) if params else ""
        param_str = payload_string
    
    signature = tao_chu_ky(config.BYBIT_API_SECRET, timestamp, recv_window, param_str)
    
    headers = {
        "X-BAPI-API-KEY": config.BYBIT_API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    url = f"{config.BASE_URL}{endpoint}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, params=params, timeout=10)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, json=params, timeout=10)
        else:
            print(f"❌ Method không hỗ trợ: {method}")
            return {"retCode": -1, "retMsg": f"Unsupported method: {method}"}
        
        return response.json()
    except Exception as e:
        print(f"❌ Request error: {e}")
        return {"retCode": -1, "retMsg": str(e)}

def place_market_order(symbol, side, qty, stop_loss_price=None, take_profit_price=None):
    """Đặt lệnh market với stop loss/take profit"""
    timestamp = str(int(time.time() * 1000))
    recv_window = "5000"
    
    # Tạo order data cơ bản
    order_data = {
        "category": "linear",
        "symbol": symbol,
        "side": side,
        "orderType": "Market",
        "qty": str(qty),
        "timeInForce": "IOC",
        "positionIdx": 0,  # One-way mode
    }
    
    # Thêm stop loss nếu có
    if stop_loss_price:
        order_data["stopLoss"] = str(stop_loss_price)
        order_data["slTriggerBy"] = "MarkPrice"
    
    # Thêm take profit nếu có
    if take_profit_price:
        order_data["takeProfit"] = str(take_profit_price)
        order_data["tpTriggerBy"] = "MarkPrice"
    
    payload_string = json.dumps(order_data)
    signature = tao_chu_ky(config.BYBIT_API_SECRET, timestamp, recv_window, payload_string)
    
    headers = {
        "X-BAPI-API-KEY": config.BYBIT_API_KEY,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-RECV-WINDOW": recv_window,
        "X-BAPI-SIGN": signature,
        "Content-Type": "application/json"
    }
    
    print(f"🔐 Market Order:")
    print(f"   Symbol: {symbol}")
    print(f"   Side: {side}")
    print(f"   Qty: {qty}")
    if stop_loss_price:
        print(f"   Stop Loss: {stop_loss_price}")
    
    try:
        response = requests.post(
            f"{config.BASE_URL}/v5/order/create",
            headers=headers,
            data=payload_string,
            timeout=10
        )
        return response.json()
    except Exception as e:
        print(f"❌ Order error: {e}")
        return {"retCode": -1, "retMsg": str(e)}

def set_position_stop_loss(symbol, stop_loss_price, position_idx=0):
    """Đặt/update stop loss cho position đang mở"""
    params = {
        "category": "linear",
        "symbol": symbol,
        "stopLoss": str(stop_loss_price),
        "positionIdx": position_idx,
        "slTriggerBy": "MarkPrice"
    }
    
    result = send_signed_request("POST", "/v5/position/trading-stop", params)
    
    print(f"🔐 Setting Stop Loss:")
    print(f"   Symbol: {symbol}")
    print(f"   Stop Loss: {stop_loss_price}")
    
    return result


def get_position_info(symbol):
    """Lấy thông tin position hiện tại"""
    try:
        # Đảm bảo có cả category và settleCoin
        params = {
            "category": "linear",
            "symbol": symbol,
            "settleCoin": "USDT"  # Thêm settleCoin
        }
        
        result = send_signed_request("GET", "/v5/position/list", params)
        
        if result.get('retCode') != 0:
            print(f"❌ Lỗi lấy position info: {result.get('retMsg')}")
            print(f"   • Symbol: {symbol}")
            print(f"   • Code: {result.get('retCode')}")
        
        return result
        
    except Exception as e:
        print(f"❌ Exception khi lấy position info: {e}")
        return {"retCode": -1, "retMsg": str(e)}



def close_position_on_bybit(symbol, side, qty):
    """Đóng position trên Bybit (cũ - có thể mở mới)"""
    try:
        # Xác định side đóng (ngược với side position)
        if side.upper() in ["BUY", "LONG"]:
            close_side = "Sell"
        elif side.upper() in ["SELL", "SHORT"]:
            close_side = "Buy"
        else:
            print(f"❌ Side không hợp lệ: {side}")
            return False
        
        # THÊM reduceOnly để tránh mở position mới
        params = {
            "category": "linear",
            "symbol": symbol,
            "side": close_side,
            "orderType": "Market",
            "qty": str(qty),
            "timeInForce": "ImmediateOrCancel",
            "positionIdx": 0,
            "reduceOnly": True  # THÊM DÒNG NÀY
        }
        
        print(f"🔐 Lệnh đóng position (ReduceOnly=True):")
        print(f"   • Symbol: {symbol}")
        print(f"   • Position Side: {side}")
        print(f"   • Close Side: {close_side}")
        print(f"   • Qty: {qty}")
        print(f"   • ReduceOnly: True")
        
        result = send_signed_request("POST", "/v5/order/create", params)
        
        if result.get('retCode') == 0:
            order_info = result.get('result', {})
            print(f"✅ Lệnh đóng đã gửi thành công!")
            print(f"   • Order ID: {order_info.get('orderId')}")
            print(f"   • ReduceOnly: True - Chỉ đóng, không mở mới")
            return True
        else:
            print(f"❌ Lỗi đóng position: {result.get('retMsg')}")
            print(f"   • Code: {result.get('retCode')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception khi đóng position: {e}")
        return False


def get_all_open_positions():
    """Lấy tất cả position đang mở"""
    try:
        # API Bybit yêu cầu category và settleCoin hoặc symbol
        # Sử dụng "USDT" làm settleCoin
        params = {
            "category": "linear",
            "settleCoin": "USDT"  # Thêm settleCoin
        }
        
        result = send_signed_request("GET", "/v5/position/list", params)
        
        if result.get('retCode') != 0:
            print(f"❌ Lỗi lấy position list: {result.get('retMsg')}")
            print(f"   • Params: {params}")
            return []
        
        positions = result.get('result', {}).get('list', [])
        
        open_positions = []
        for pos in positions:
            size = float(pos.get('size', 0))
            if size > 0:
                open_positions.append({
                    'symbol': pos.get('symbol', ''),
                    'side': pos.get('side', ''),
                    'size': size,
                    'entry_price': pos.get('avgPrice', ''),
                    'stop_loss': pos.get('stopLoss', ''),
                    'take_profit': pos.get('takeProfit', '')
                })
        
        print(f"📊 Tìm thấy {len(open_positions)} position đang mở")
        return open_positions
        
    except Exception as e:
        print(f"❌ Lỗi lấy all positions: {e}")
        import traceback
        traceback.print_exc()
        return []


def place_stop_loss_order(symbol, side, qty, stop_loss_price, take_profit_price=None, position_idx=0):
    """Đặt stop loss và take profit cho position"""
    try:
        params = {
            "category": "linear",
            "symbol": symbol,
            "stopLoss": str(stop_loss_price),
            "slTriggerBy": "MarkPrice",
            "positionIdx": position_idx
        }
        
        # Thêm take profit nếu có
        if take_profit_price:
            params["takeProfit"] = str(take_profit_price)
            params["tpTriggerBy"] = "MarkPrice"
        
        result = send_signed_request("POST", "/v5/position/trading-stop", params)
        
        print(f"🔐 Setting Stop Loss/Take Profit:")
        print(f"   • Symbol: {symbol}")
        print(f"   • Side: {side}")
        print(f"   • Stop Loss: {stop_loss_price}")
        if take_profit_price:
            print(f"   • Take Profit: {take_profit_price}")
        
        if result.get('retCode') == 0:
            print(f"✅ Đã đặt Stop Loss/Take Profit thành công")
            return True
        else:
            print(f"❌ Lỗi đặt Stop Loss/Take Profit: {result.get('retMsg')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception khi đặt SL/TP: {e}")
        return False


def close_position_reduce_only(symbol, side, qty):
    """Đóng position với reduce-only (chỉ đóng, không mở mới)"""
    try:
        # Xác định side đóng (ngược với side position)
        if side.upper() in ["BUY", "LONG"]:
            close_side = "Sell"
        elif side.upper() in ["SELL", "SHORT"]:
            close_side = "Buy"
        else:
            print(f"❌ Side không hợp lệ: {side}")
            return False
        
        # QUAN TRỌNG: Thêm reduceOnly và positionIdx
        params = {
            "category": "linear",
            "symbol": symbol,
            "side": close_side,
            "orderType": "Market",
            "qty": str(qty),
            "timeInForce": "ImmediateOrCancel",
            "positionIdx": 0,  # One-way mode
            "reduceOnly": True  # QUAN TRỌNG: Chỉ đóng, không mở mới
        }
        
        print(f"🔐 Lệnh đóng Reduce-Only:")
        print(f"   • Symbol: {symbol}")
        print(f"   • Position Side: {side}")
        print(f"   • Close Side: {close_side}")
        print(f"   • Qty: {qty}")
        print(f"   • ReduceOnly: True (chỉ đóng)")
        
        result = send_signed_request("POST", "/v5/order/create", params)
        
        if result.get('retCode') == 0:
            order_info = result.get('result', {})
            print(f"✅ Lệnh ĐÓNG Reduce-Only đã gửi thành công!")
            print(f"   • Order ID: {order_info.get('orderId')}")
            print(f"   • ReduceOnly: True - Chỉ đóng position")
            return True
        else:
            print(f"❌ Lỗi đóng position: {result.get('retMsg')}")
            print(f"   • Code: {result.get('retCode')}")
            return False
            
    except Exception as e:
        print(f"❌ Exception khi đóng position: {e}")
        return False
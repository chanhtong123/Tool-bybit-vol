# server.py - FIXED FOR TRADINGVIEW FORMAT
from flask import Flask, request
from datetime import datetime
import threading
import os
import sys
import json
import time

app = Flask(__name__)

# ====== SETUP PATHS ======
current_dir = os.path.dirname(os.path.abspath(__file__))
bybit_dir = os.path.join(current_dir, "bybit")
sys.path.insert(0, bybit_dir)
sys.path.insert(0, current_dir)

print(f"🔧 Path setup completed")

# ====== CCI DECODER - FIXED FOR TRADINGVIEW ======

# ====== CCI DECODER - FIXED FOR ACTUAL TRADINGVIEW FORMAT ======
class SimpleCCIDecoder:
    """Decoder cho format TradingView thực tế"""
    
    @staticmethod
    def decode_message(raw_message):
        """
        Format TradingView thực tế từ script của bạn:
        SYMBOL | PRICE | CCITYPE | CCI_VALUE | STATUS | TIMEFRAME | TIMESTAMP
        
        Example: ETHUSD | 3224.66 | CC114 | 100.35220675707255 | SHORT | 5 | 2026-01-06T09:28:34Z
        
        Cấu trúc Pine Script:
        {{ticker}}|{{close}}|CCI7|{{plot_0}}|SHORT|{{timeframe.period}}|{{timenow}}
        """
        try:
            print(f"🔍 Decoding raw: {raw_message}")
            
            # Xử lý dấu ngoặc nhọn trong timeframe
            raw_message = raw_message.replace("{[timeframe_period]}", "5")  # Hoặc timeframe mặc định
            
            # Kiểm tra có dấu | không
            if "|" not in raw_message:
                print(f"❌ No | separator found")
                return None
            
            # Tách các phần
            parts = [p.strip() for p in raw_message.split("|")]
            
            print(f"📦 Parts: {parts}")
            print(f"📦 Number of parts: {len(parts)}")
            
            # Pine Script đang gửi 7 phần
            # SYMBOL|PRICE|CCI_TYPE|CCI_VALUE|STATUS|TIMEFRAME|TIMESTAMP
            if len(parts) >= 7:
                symbol = parts[0]          # ETHUSD
                price_str = parts[1]       # 3224.66
                cci_type_raw = parts[2]    # CC114 hoặc CC17
                cci_value_str = parts[3]   # 100.35220675707255
                status = parts[4]          # SHORT, LONG, EXIT_SHORT, EXIT_LONG
                timeframe = parts[5]       # 5
                timestamp = parts[6]       # 2026-01-06T09:28:34Z
            else:
                print(f"❌ Not enough parts (need 7, got {len(parts)})")
                return None
            
            # Fix CCI type
            if cci_type_raw == "CC17":
                cci_type = "CCI7"
            elif cci_type_raw == "CC114":
                cci_type = "CCI14"
            else:
                cci_type = cci_type_raw
            
            # Convert numbers
            try:
                price = float(price_str)
                cci_value = float(cci_value_str)
            except ValueError as e:
                print(f"❌ Number conversion error: {e}")
                return None
            
            # Determine action
            if status == "SHORT":
                action = "ENTRY_SHORT"
            elif status == "LONG":
                action = "ENTRY_LONG"
            elif status == "EXIT_SHORT":
                action = "EXIT_SHORT"
            elif status == "EXIT_LONG":
                action = "EXIT_LONG"
            else:
                action = status  # Giữ nguyên nếu không khớp
            
            result = {
                "symbol": symbol,
                "price": price,
                "cci_type": cci_type,
                "cci_value": cci_value,
                "status": status,
                "action": action,
                "timeframe": timeframe,
                "timestamp": timestamp,
                "received_time": datetime.now().isoformat(),
                "raw_message": raw_message
            }
            
            print(f"✅ Decoded: {action} - {symbol} @ ${price}, {cci_type}={cci_value}")
            return result
            
        except Exception as e:
            print(f"❌ Decode error: {e}")
            import traceback
            traceback.print_exc()
            return None

# ====== SIMPLE TRACKER ======
class SimpleTracker:
    def __init__(self):
        self.start_time = datetime.now()
        self.session_stats = {
            "start_time": self.start_time.isoformat(),
            "total_trades": 0,
            "total_pnl": 0.0,
            "positions": {}
        }
        print(f"📊 Tracker created at {self.start_time}")
    
    def track_new_position(self, symbol, side, qty, entry_price, cci_type):
        position_id = f"{symbol}_{side}_{int(time.time())}"
        position = {
            "id": position_id,
            "symbol": symbol,
            "side": side,
            "cci_type": cci_type,
            "qty": qty,
            "entry_price": entry_price,
            "entry_time": datetime.now().isoformat()
        }
        
        if symbol not in self.session_stats["positions"]:
            self.session_stats["positions"][symbol] = []
        self.session_stats["positions"][symbol].append(position)
        
        print(f"📊 Tracked new position: {position_id}")
        return position_id
    
    def track_close_position(self, position_id, exit_price):
        print(f"📊 Closed position: {position_id} @ ${exit_price}")
        return True

tracker = SimpleTracker()

# ====== GLOBAL STATE ======
STATE_FILE = "trading_state.json"
current_position = None

def load_state():
    global current_position
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, 'r') as f:
                current_position = json.load(f)
            print(f"📂 Loaded state: {current_position}")
    except Exception as e:
        print(f"❌ Load state error: {e}")
        current_position = None

def save_state():
    global current_position
    if current_position:
        with open(STATE_FILE, 'w') as f:
            json.dump(current_position, f, indent=2)

def convert_symbol(tv_symbol):
    tv_symbol_upper = tv_symbol.upper()
    if "USDT" in tv_symbol_upper:
        return tv_symbol_upper
    if "USD" in tv_symbol_upper:
        return tv_symbol_upper.replace("USD", "USDT")
    return f"{tv_symbol_upper}USDT"

# ====== BYBIT FUNCTIONS - SIMPLIFIED ======
def get_actual_position(symbol=None):
    try:
        from bybit_utils import get_all_open_positions
        positions = get_all_open_positions()
        
        if not positions:
            return None
        
        if symbol:
            bybit_symbol = convert_symbol(symbol)
            for pos in positions:
                if pos['symbol'] == bybit_symbol:
                    return {
                        'symbol': pos['symbol'],
                        'side': 'LONG' if pos['side'] == 'Buy' else 'SHORT',
                        'size': float(pos['size']),
                        'entry_price': float(pos['entry_price'])
                    }
            return None
        
        # Return first position
        first_pos = positions[0]
        return {
            'symbol': first_pos['symbol'],
            'side': 'LONG' if first_pos['side'] == 'Buy' else 'SHORT',
            'size': float(first_pos['size']),
            'entry_price': float(first_pos['entry_price'])
        }
        
    except ImportError as e:
        print(f"⚠️ Cannot import bybit_utils: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def get_all_open_positions():
    try:
        from bybit_utils import get_all_open_positions as get_bybit_positions
        return get_bybit_positions() or []
    except:
        return []

def close_position_for_symbol(symbol, side):
    try:
        bybit_symbol = convert_symbol(symbol)
        print(f"🔧 Closing {side} position for {bybit_symbol}")
        
        actual_position = get_actual_position(symbol)
        if not actual_position:
            print(f"ℹ️ No position found for {bybit_symbol}")
            return True
            
        actual_side = actual_position['side']
        actual_size = actual_position['size']
        
        side_to_use = actual_side if actual_side != side else side
        
        from bybit_utils import get_current_price, close_position_on_bybit
        current_price = get_current_price(bybit_symbol)
        
        # Close position
        success = close_position_on_bybit(bybit_symbol, side_to_use, actual_size)
        
        if success:
            print(f"✅ Close order sent for {side_to_use} {actual_size} {bybit_symbol}")
            time.sleep(3)
            
            # Verify
            new_actual = get_actual_position(symbol)
            if not new_actual:
                print(f"✅ Confirmed: {bybit_symbol} closed")
                return True
            else:
                print(f"⚠️ Still has position")
                return False
        else:
            print(f"❌ Failed to close")
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def execute_new_trade(side, cci_type, symbol, price, bybit_symbol):
    global current_position
    
    try:
        print(f"\n   • Executing {side} {cci_type} trade...")
        
        order_result = None
        
        if side == "LONG":
            from bybit_market_long import execute_long
            success, result = execute_long(symbol, price)
            if success:
                order_result = result
                
        elif side == "SHORT":
            from bybit_market_short import execute_short
            success, result = execute_short(symbol, price)
            if success:
                order_result = result
        
        if order_result and isinstance(order_result, dict):
            order_qty = float(order_result.get('qty', 0))
            order_price = float(order_result.get('avg_price', price))
            
            print(f"📊 Order: Qty={order_qty}, Price=${order_price}")
            
            if order_qty > 0:
                tracker.track_new_position(
                    symbol=bybit_symbol,
                    side="Buy" if side == "LONG" else "Sell",
                    qty=order_qty,
                    entry_price=order_price,
                    cci_type=cci_type
                )
            
            time.sleep(3)
            
            actual_position = get_actual_position(symbol)
            if actual_position:
                current_position = {
                    "symbol": bybit_symbol,
                    "side": side,
                    "cci_type": cci_type,
                    "size": actual_position['size'],
                    "entry_price": actual_position['entry_price'],
                    "entry_time": datetime.now().isoformat()
                }
                save_state()
                print(f"✅ {side} TRADE SUCCESSFUL")
            else:
                print(f"⚠️ Order not showing yet")
        else:
            print(f"❌ Order failed")
                    
    except ImportError as e:
        print(f"❌ Import error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def handle_trading_signal(decoded_info):
    global current_position  # <-- ĐƯA LÊN ĐẦU HÀM!
    
    try:
        action = decoded_info["action"]
        cci_type = decoded_info["cci_type"]
        symbol = decoded_info["symbol"]
        price = decoded_info["price"]
        
        bybit_symbol = convert_symbol(symbol)
        
        print(f"\n{'='*60}")
        print(f"📡 PROCESSING: {action} - {cci_type}")
        print(f"{'='*60}")
        print(f"   • Symbol: {symbol} -> {bybit_symbol}")
        print(f"   • Price: ${price:.2f}")
        print(f"   • Action: {action}")
        print(f"   • CCI Type: {cci_type}")
        
        # ====== EXIT SIGNALS ======
        if action in ["EXIT_LONG", "EXIT_SHORT"]:
            print(f"🎯 EXIT SIGNAL: {action}")
            target_side = "LONG" if action == "EXIT_LONG" else "SHORT"
            
            # CHỈ đóng position nếu đang có position cùng side
            actual_position = get_actual_position(symbol)
            
            if actual_position:
                if actual_position['side'] == target_side:
                    close_success = close_position_for_symbol(symbol, target_side)
                    if close_success:
                        current_position = None
                        if os.path.exists(STATE_FILE):
                            os.remove(STATE_FILE)
                        print(f"✅ {target_side} position closed")
                else:
                    print(f"⚠️ Current position is {actual_position['side']}, but signal is EXIT_{target_side}")
                    print(f"   • No action taken")
            else:
                print(f"ℹ️ No {target_side} position to close")
            
            return
        
        # ====== ENTRY SIGNALS ======
        if action in ["ENTRY_SHORT", "ENTRY_LONG"]:
            side = "SHORT" if action == "ENTRY_SHORT" else "LONG"
            print(f"🎯 ENTRY SIGNAL: {action}")
            
            # CHỈ vào lệnh mới nếu chưa có position
            # KHÔNG tự động reverse!
            actual_position = get_actual_position(symbol)
            
            if actual_position:
                print(f"📌 Already have {actual_position['side']} position")
                print(f"   • Wait for EXIT signal before entering new trade")
                return
            
            # Nếu không có position, vào lệnh mới
            execute_new_trade(side, cci_type, symbol, price, bybit_symbol)
        
        print(f"\n🎯 PROCESSING COMPLETE")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


# ====== FLASK ROUTES ======
@app.route("/webhook", methods=["POST"])
def webhook():
    raw = request.data.decode("utf-8").strip()

    print("\n" + "=" * 60)
    print("📩 WEBHOOK RECEIVED")
    print("⏰ Time:", datetime.now().strftime("%H:%M:%S"))
    print("📦 Raw:", raw[:100] + "..." if len(raw) > 100 else raw)

    try:
        decoder = SimpleCCIDecoder()
        processed = decoder.decode_message(raw)
        
        if processed:
            print("✅ Decoded successfully")
            print(f"   • Symbol: {processed['symbol']}")
            print(f"   • Price: ${processed['price']:.2f}")
            print(f"   • CCI Type: {processed['cci_type']}")
            print(f"   • Action: {processed['action']}")
            
            thread = threading.Thread(
                target=handle_trading_signal,
                args=(processed,)
            )
            thread.daemon = True
            thread.start()
            print("⏳ Processing in background...")
            return "OK", 200
        else:
            print(f"❌ Cannot parse message")
            return "BAD FORMAT", 400
                
    except Exception as e:
        print("❌ ERROR:", e)
        return "ERROR", 400

@app.route("/status", methods=["GET"])
def get_status():
    global current_position
    actual_positions = get_all_open_positions()
    
    response = {
        "status": "running",
        "server_time": datetime.now().isoformat(),
        "stored_position": current_position,
        "actual_positions": actual_positions,
        "tracker_stats": tracker.session_stats
    }
    
    return json.dumps(response, indent=2)

@app.route("/ping", methods=["GET"])
def ping():
    return json.dumps({"status": "alive", "time": datetime.now().isoformat()})

@app.route("/close", methods=["POST"])
def manual_close():
    try:
        all_positions = get_all_open_positions()
        if not all_positions:
            return json.dumps({"status": "no_positions"})
        
        for pos in all_positions:
            symbol = pos['symbol']
            side = 'LONG' if pos['side'] == 'Buy' else 'SHORT'
            close_position_for_symbol(symbol, side)
        
        global current_position
        current_position = None
        if os.path.exists(STATE_FILE):
            os.remove(STATE_FILE)
        
        return json.dumps({"status": "closed"})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})

# ====== MAIN ======
if __name__ == "__main__":
    print("🎯 WOODIES CCI TRADING SYSTEM")
    print("=" * 60)
    
    load_state()
    
    print(f"\n📊 Current state: {current_position}")
    print(f"🔍 Checking positions...")
    actual_positions = get_all_open_positions()
    if actual_positions:
        print(f"📊 Found {len(actual_positions)} open positions")
    else:
        print(f"📊 No open positions")
    
    print(f"\n🎯 Ready for TradingView alerts")
    print("📡 Webhook: POST http://localhost:9000/webhook")
    print("📊 Status: GET http://localhost:9000/status")
    
    try:
        app.run(host="0.0.0.0", port=9000, debug=False, threaded=True)
    except Exception as e:
        print(f"❌ Server failed: {e}")
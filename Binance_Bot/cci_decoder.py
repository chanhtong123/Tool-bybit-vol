# cci_decoder.py - FIXED VERSION
import re

def decode_cci_alert_message(raw_message):
    """
    Giải mã alert message từ Pine Script (Fix cho 500 error)
    """
    try:
        print(f"🔧 Decoding message: {raw_message[:100]}...")
        
        # Kiểm tra format cơ bản
        if "|" not in raw_message:
            print("❌ Invalid format: No | separator")
            return None
            
        parts = raw_message.split("|")
        
        # Cần ít nhất 5 phần
        if len(parts) < 5:
            print(f"❌ Not enough parts: {len(parts)}")
            return None
        
        # Parse từng phần
        ticker = parts[0].strip()
        
        # Parse close price
        close_part = parts[1].strip()
        close_price = 0.0
        if "Close:" in close_part:
            close_str = close_part.replace("Close:", "").strip()
            try:
                close_price = float(close_str)
            except:
                close_price = 0.0
                print(f"⚠️ Cannot parse close: {close_str}")
        
        # Parse ENC_CCI7
        cci7_part = parts[2].strip()
        enc_cci7 = 0.0
        if "ENC_CCI7:" in cci7_part:
            cci7_str = cci7_part.replace("ENC_CCI7:", "").strip()
            try:
                enc_cci7 = float(cci7_str)
            except:
                enc_cci7 = 0.0
                print(f"⚠️ Cannot parse CCI7: {cci7_str}")
        
        # Parse ENC_CCI14
        cci14_part = parts[3].strip()
        enc_cci14 = 0.0
        if "ENC_CCI14:" in cci14_part:
            cci14_str = cci14_part.replace("ENC_CCI14:", "").strip()
            try:
                enc_cci14 = float(cci14_str)
            except:
                enc_cci14 = 0.0
                print(f"⚠️ Cannot parse CCI14: {cci14_str}")
        
        # Parse timestamp
        timestamp = parts[4].strip()
        if "Time:" in timestamp:
            timestamp = timestamp.replace("Time:", "").strip()
        
        # ====== GIẢI MÃ ĐƠN GIẢN ======
        # Xác định action dựa trên giá trị encoded
        action = "NO_SIGNAL"
        cci_type = "NONE"
        
        # Phân tích CCI7
        cci7_actual = enc_cci7
        
        # Kiểm tra các mã hóa (trừ 90000, 10000, 20000, 30000, 40000)
        if enc_cci7 >= 90000:
            cci7_actual = enc_cci7 - 90000
            # EXIT signal
            if cci7_actual > 0:
                action = "EXIT_LONG"
            else:
                action = "EXIT_SHORT"
            cci_type = "CCI7"
            
        elif enc_cci7 >= 40000:
            # CCI14 LONG ENTRY (-200 → =-100)
            cci7_actual = enc_cci7 - 40000
            if -101 <= cci7_actual <= -99:  # Gần -100
                action = "ENTRY_LONG"
                cci_type = "CCI14"
                
        elif enc_cci7 >= 30000:
            # CCI14 SHORT ENTRY (+200 → =+100)
            cci7_actual = enc_cci7 - 30000
            if 99 <= cci7_actual <= 101:  # Gần +100
                action = "ENTRY_SHORT"
                cci_type = "CCI14"
                
        elif enc_cci7 >= 20000:
            # CCI7 LONG ENTRY (-200 → =-100)
            cci7_actual = enc_cci7 - 20000
            if -101 <= cci7_actual <= -99:  # Gần -100
                action = "ENTRY_LONG"
                cci_type = "CCI7"
                
        elif enc_cci7 >= 10000:
            # CCI7 SHORT ENTRY (+200 → =+100)
            cci7_actual = enc_cci7 - 10000
            if 99 <= cci7_actual <= 101:  # Gần +100
                action = "ENTRY_SHORT"
                cci_type = "CCI7"
        
        # Nếu CCI7 không có signal, kiểm tra CCI14
        if action == "NO_SIGNAL" and enc_cci14 >= 90000:
            cci14_actual = enc_cci14 - 90000
            if cci14_actual > 0:
                action = "EXIT_LONG"
            else:
                action = "EXIT_SHORT"
            cci_type = "CCI14"
        
        # Debug info
        print(f"   • Ticker: {ticker}")
        print(f"   • Price: {close_price}")
        print(f"   • CCI7: {enc_cci7:.2f} -> {cci7_actual:.2f}")
        print(f"   • CCI14: {enc_cci14:.2f}")
        print(f"   • Action: {action}")
        print(f"   • Type: {cci_type}")
        
        result = {
            "ticker": ticker,
            "close_price": close_price,
            "timestamp": timestamp,
            "action": action,
            "cci_type": cci_type,
            "cci7_encoded": enc_cci7,
            "cci7_actual": cci7_actual,
            "cci14_encoded": enc_cci14,
            "raw_message": raw_message
        }
        
        return result
        
    except Exception as e:
        print(f"❌ Decode error: {e}")
        import traceback
        traceback.print_exc()
        return None

def process_webhook_message(raw_message):
    """
    Xử lý raw webhook message - FIXED
    """
    try:
        decoded = decode_cci_alert_message(raw_message)
        
        if not decoded:
            return None
        
        action = decoded["action"]
        cci_type = decoded["cci_type"]
        symbol = decoded["ticker"]
        price = decoded["close_price"]
        
        # Chuyển đổi symbol
        if "USDT" in symbol:
            bybit_symbol = symbol
        elif "USD" in symbol:
            bybit_symbol = symbol.replace("USD", "USDT")
        else:
            bybit_symbol = f"{symbol}USDT"
        
        return {
            "action": action,
            "trade_type": action.replace("ENTRY_", "").replace("EXIT_", ""),
            "cci_type": cci_type,
            "symbol": symbol,
            "bybit_symbol": bybit_symbol,
            "price": price,
            "timestamp": decoded["timestamp"]
        }
        
    except Exception as e:
        print(f"❌ Process error: {e}")
        return None


# Sửa lại Flask server trong run_all.py:
def run_flask_server(tracker):
    """Chạy Flask server với xử lý lỗi tốt hơn"""
    try:
        from flask import Flask, request, jsonify
        from datetime import datetime
        import threading
        import time
        
        app = Flask(__name__)
        
        # ====== SIMPLE TRADING FUNCTIONS ======
        def convert_symbol(tv_symbol):
            if "USDT" in tv_symbol:
                return tv_symbol
            if "USD" in tv_symbol:
                return tv_symbol.replace("USD", "USDT")
            return f"{tv_symbol}USDT"
        
        def get_actual_position(symbol):
            try:
                from bybit_utils import get_all_open_positions
                all_positions = get_all_open_positions() or []
                
                bybit_symbol = convert_symbol(symbol)
                for pos in all_positions:
                    if pos.get('symbol') == bybit_symbol:
                        return pos
                return None
            except:
                return None
        
        def execute_trade(action, symbol, price):
            """Thực thi trade đơn giản"""
            try:
                bybit_symbol = convert_symbol(symbol)
                
                if "LONG" in action.upper():
                    from bybit_market_long import execute_long
                    success, result = execute_long(symbol, price)
                elif "SHORT" in action.upper():
                    from bybit_market_short import execute_short
                    success, result = execute_short(symbol, price)
                else:
                    return False
                
                return success
            except Exception as e:
                print(f"❌ Trade error: {e}")
                return False
        
        def close_position(symbol, side):
            """Đóng position đơn giản"""
            try:
                bybit_symbol = convert_symbol(symbol)
                
                from bybit_utils import close_position_on_bybit, get_all_open_positions
                
                all_positions = get_all_open_positions() or []
                for pos in all_positions:
                    if pos.get('symbol') == bybit_symbol:
                        actual_side = 'LONG' if pos.get('side') == 'Buy' else 'SHORT'
                        actual_size = float(pos.get('size', 0))
                        
                        if actual_size > 0:
                            success = close_position_on_bybit(bybit_symbol, actual_side, actual_size)
                            return success
                return True  # Không có position để đóng
            except Exception as e:
                print(f"❌ Close error: {e}")
                return False
        
        def handle_signal(action, symbol, price):
            """Xử lý signal cực đơn giản"""
            try:
                print(f"\n📡 Processing: {action} {symbol} ${price}")
                
                if action == "NO_SIGNAL":
                    print("⏭️ No signal, skipping")
                    return
                
                # EXIT signals
                if "EXIT" in action:
                    side = "LONG" if "LONG" in action else "SHORT"
                    success = close_position(symbol, side)
                    if success:
                        print(f"✅ Exit {side}")
                    else:
                        print(f"❌ Exit failed")
                    return
                
                # ENTRY signals
                if "ENTRY" in action:
                    side = "LONG" if "LONG" in action else "SHORT"
                    
                    # Kiểm tra position hiện tại
                    current_pos = get_actual_position(symbol)
                    if current_pos:
                        current_side = 'LONG' if current_pos.get('side') == 'Buy' else 'SHORT'
                        if current_side == side:
                            print(f"📌 Already in {side}")
                            return
                    
                    # Vào lệnh
                    success = execute_trade(action, symbol, price)
                    if success:
                        print(f"✅ {side} entry successful")
                    else:
                        print(f"❌ {side} entry failed")
                
            except Exception as e:
                print(f"❌ Signal error: {e}")
                import traceback
                traceback.print_exc()
        
        # ====== API ROUTES ======
        @app.route("/ping", methods=["GET"])
        def ping():
            return jsonify({"status": "alive", "time": datetime.now().isoformat()})
        
        @app.route("/webhook", methods=["POST"])
        def webhook():
            """Webhook endpoint với xử lý lỗi kỹ"""
            try:
                # Log request
                print(f"\n{'='*50}")
                print(f"📩 WEBHOOK RECEIVED at {datetime.now().strftime('%H:%M:%S')}")
                
                # Get raw data
                raw_data = request.data
                if not raw_data:
                    print("❌ No data received")
                    return jsonify({"error": "No data"}), 400
                
                # Decode data
                raw_message = raw_data.decode('utf-8').strip()
                print(f"📦 Raw: {raw_message}")
                
                # Process message
                processed = process_webhook_message(raw_message)
                
                if not processed:
                    print("❌ Cannot process message")
                    return jsonify({"error": "Cannot process"}), 400
                
                # Log processed info
                print(f"✅ Decoded: {processed['action']} {processed['symbol']}")
                
                # Process in background thread
                thread = threading.Thread(
                    target=handle_signal,
                    args=(processed['action'], processed['symbol'], processed['price'])
                )
                thread.daemon = True
                thread.start()
                
                print(f"⏳ Processing in background...")
                print(f"{'='*50}")
                
                return jsonify({"status": "received", "action": processed['action']}), 200
                
            except Exception as e:
                print(f"❌ Webhook error: {e}")
                import traceback
                traceback.print_exc()
                return jsonify({"error": str(e)}), 500
        
        @app.route("/status", methods=["GET"])
        def status():
            return jsonify({
                "status": "running",
                "server_time": datetime.now().isoformat(),
                "trades": tracker.session_stats.get("total_trades", 0)
            })
        
        # ====== RUN SERVER ======
        print("\n" + "="*50)
        print("🚀 FLASK SERVER STARTING")
        print("="*50)
        
        app.run(
            host="0.0.0.0", 
            port=9000, 
            debug=False, 
            threaded=True,
            use_reloader=False
        )
        
    except Exception as e:
        print(f"❌ Flask error: {e}")
        import traceback
        traceback.print_exc()

# ====== MAIN EXECUTION ======
def run_system():
    """Chạy hệ thống chính"""
    print("🚀 WOODIES CCI TRADING SYSTEM")
    print("=" * 50)
    
    # Tạo tracker
    tracker = BybitTracker()
    
    # Chạy Flask
    print("\n⏳ Starting server...")
    try:
        flask_thread = threading.Thread(target=lambda: run_flask_server(tracker), daemon=True)
        flask_thread.start()
        
        # Chờ server khởi động
        time.sleep(5)
        
        # Test server
        import requests
        try:
            response = requests.get("http://localhost:9000/ping", timeout=3)
            if response.status_code == 200:
                print("✅ Server running")
            else:
                print(f"⚠️ Server error: {response.status_code}")
        except:
            print("⚠️ Cannot connect to server")
        
        # Ngrok
        import os
        if os.path.exists(NGROK_PATH):
            import subprocess
            subprocess.Popen(
                f'start cmd /k "{NGROK_PATH} http 9000"',
                shell=True
            )
            print("🌐 Ngrok started")
        
        print("\n✅ SYSTEM READY")
        print("📡 Waiting for alerts...")
        print("=" * 50)
        
        # Main loop đơn giản
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Stopping...")
            
    except Exception as e:
        print(f"❌ System error: {e}")

if __name__ == "__main__":
    run_system()
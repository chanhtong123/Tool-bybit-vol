# import sys
# import os
# import time

# # Fix import path
# current_file = os.path.abspath(__file__)
# bybit_dir = os.path.dirname(current_file)
# root_dir = os.path.dirname(bybit_dir)
# sys.path.insert(0, root_dir)
# sys.path.insert(0, bybit_dir)

# try:
#     import bybit_utils
#     import config
# except ImportError as e:
#     print(f"❌ Import error: {e}")
#     raise




# def execute_long(symbol, entry_price):
#     """Thực thi lệnh LONG tự động với Stop Loss và Take Profit"""
    
#     print(f"🎯 NHẬN LỆNH LONG từ webhook")
#     print(f"   • Symbol từ webhook: {symbol}")
#     print(f"   • Entry price từ webhook: {entry_price}")
    
#     # 1. CONVERT SYMBOL (từ TradingView format sang Bybit format)
#     bybit_symbol = bybit_utils.convert_symbol(symbol)
#     print(f"   • Bybit Symbol: {bybit_symbol}")
    
#     # 2. LẤY GIÁ HIỆN TẠI TỪ BYBIT (KHÔNG dùng entry_price từ webhook)
#     current_price = bybit_utils.get_current_price(bybit_symbol)
#     if not current_price:
#         print("❌ Không lấy được giá từ Bybit")
#         return False, None
    
#     print(f"   • Giá hiện tại từ Bybit: ${current_price}")
#     print(f"   • Giá từ webhook (chỉ tham khảo): ${entry_price}")
    
#     # 3. TÍNH QUANTITY TỰ ĐỘNG DỰA TRÊN CẶP TIỀN
#     quantity = config.get_quantity_for_symbol(symbol, current_price)
    
#     # 4. LẤY CÁC CONFIG KHÁC
#     leverage = getattr(config, 'LEVERAGE', 10)
#     stop_loss_pct = getattr(config, 'STOP_LOSS_PERCENT_LONG', 2.5)
#     take_profit_pct = getattr(config, 'TAKE_PROFIT_PERCENT_LONG', 2.5)
    
#     print(f"📊 THÔNG TIN LỆNH:")
#     print(f"   • Quantity: {quantity}")
#     print(f"   • Leverage: {leverage}x")
#     print(f"   • Stop Loss: {stop_loss_pct}% giá")
#     print(f"   • Take Profit: {take_profit_pct}% giá")
#     print(f"   • Risk/Reward: 1:1")
    
#     # 5. TÍNH STOP LOSS và TAKE PROFIT DỰA TRÊN GIÁ HIỆN TẠI
#     stop_loss_price = round(current_price * (1 - stop_loss_pct/100), 4)
#     take_profit_price = round(current_price * (1 + take_profit_pct/100), 4)
    
#     print(f"💰 MỨC GIÁ:")
#     print(f"   • Stop Loss: ${stop_loss_price}")
#     print(f"   • Take Profit: ${take_profit_price}")
#     print(f"   • Price Range: {stop_loss_price} ← {current_price} → {take_profit_price}")
    
#     # 6. ĐẶT LỆNH MARKET BUY VỚI SL/TP
#     print(f"🚀 Đang đặt lệnh Market Buy...")
    
#     result = bybit_utils.place_market_order(
#         symbol=bybit_symbol,
#         side="Buy",
#         qty=quantity,
#         stop_loss_price=stop_loss_price,
#         take_profit_price=take_profit_price
#     )
    
#     # 7. XỬ LÝ KẾT QUẢ
#     if result.get('retCode') == 0:
#         order_info = result['result']
#         print(f"✅ ĐÃ ĐẶT LỆNH THÀNH CÔNG")
#         print(f"   • Order ID: {order_info.get('orderId')}")
        
#         if 'avgPrice' in order_info and order_info['avgPrice']:
#             executed_price = float(order_info['avgPrice'])
#             print(f"   • Giá khớp: ${executed_price}")
        
#         # 8. KIỂM TRA STOP LOSS/TAKE PROFIT
#         time.sleep(2)
#         print(f"🔍 Kiểm tra Stop Loss/Take Profit...")
        
#         try:
#             position_info = bybit_utils.get_position_info(bybit_symbol)
#             if position_info.get('retCode') == 0:
#                 positions = position_info['result']['list']
#                 for pos in positions:
#                     if pos['symbol'] == bybit_symbol:
#                         if pos.get('stopLoss'):
#                             print(f"✅ STOP LOSS: ${pos['stopLoss']}")
#                         else:
#                             print(f"⚠️ Chưa thấy Stop Loss")
                        
#                         if pos.get('takeProfit'):
#                             print(f"✅ TAKE PROFIT: ${pos['takeProfit']}")
#                         else:
#                             print(f"⚠️ Chưa thấy Take Profit")
#                         break
#         except Exception as e:
#             print(f"ℹ️ Không kiểm tra được SL/TP: {e}")
        
#         return True, result
    
#     else:
#         print(f"❌ LỆNH LONG THẤT BẠI!")
#         print(f"   • Lỗi: {result.get('retMsg')}")
#         print(f"   • Chi tiết: {result}")
#         return False, result




# # ====== MAIN ======
# if __name__ == "__main__":
#     if len(sys.argv) >= 3:
#         symbol_arg = sys.argv[1]
#         price_arg = float(sys.argv[2])
#         execute_long(symbol_arg, price_arg)
#     else:
#         print("🔧 Test Mode: LONG with Stop Loss & Take Profit")
#         # Test với các cặp tiền khác nhau
#         test_pairs = ["LINKUSD", "BTCUSD", "ETHUSD", "SOLUSD"]
#         for pair in test_pairs:
#             print(f"\n{'='*50}")
#             print(f"🧪 TEST: {pair}")
#             print(f"{'='*50}")
#             execute_long(pair, 0)



import sys
import os
import time

# Fix import path
current_file = os.path.abspath(__file__)
bybit_dir = os.path.dirname(current_file)
root_dir = os.path.dirname(bybit_dir)
sys.path.insert(0, root_dir)
sys.path.insert(0, bybit_dir)

try:
    import bybit_utils
    import config
except ImportError as e:
    print(f"❌ Import error: {e}")
    raise

def get_order_details(order_id, symbol):
    """Lấy chi tiết order sau khi đặt"""
    try:
        from pybit.unified_trading import HTTP
        from config import BYBIT_API_KEY, BYBIT_API_SECRET, BASE_URL
        
        session = HTTP(
            testnet=BASE_URL.startswith("https://api-demo"),
            api_key=BYBIT_API_KEY,
            api_secret=BYBIT_API_SECRET,
        )
        
        response = session.get_order_history(
            category="linear",
            symbol=symbol,
            orderId=order_id
        )
        
        if response['retCode'] == 0 and response['result']['list']:
            order = response['result']['list'][0]
            avg_price = float(order.get('avgPrice', 0))
            exec_qty = float(order.get('execQty', 0))
            
            print(f"📊 Order details: ID={order_id}, Price=${avg_price}, Qty={exec_qty}")
            
            return {
                'avgPrice': avg_price,
                'execQty': exec_qty,
                'orderStatus': order.get('orderStatus'),
                'cumExecValue': float(order.get('cumExecValue', 0))
            }
    except Exception as e:
        print(f"⚠️ Không lấy được order details: {e}")
    
    return None

def execute_long(symbol, entry_price):
    """Thực thi lệnh LONG tự động với Stop Loss và Take Profit"""
    
    print(f"🎯 NHẬN LỆNH LONG từ webhook")
    print(f"   • Symbol từ webhook: {symbol}")
    print(f"   • Entry price từ webhook: {entry_price}")
    
    # 1. CONVERT SYMBOL (từ TradingView format sang Bybit format)
    bybit_symbol = bybit_utils.convert_symbol(symbol)
    print(f"   • Bybit Symbol: {bybit_symbol}")
    
    # 2. LẤY GIÁ HIỆN TẠI TỪ BYBIT (KHÔNG dùng entry_price từ webhook)
    current_price = bybit_utils.get_current_price(bybit_symbol)
    if not current_price:
        print("❌ Không lấy được giá từ Bybit")
        return False, None
    
    print(f"   • Giá hiện tại từ Bybit: ${current_price}")
    print(f"   • Giá từ webhook (chỉ tham khảo): ${entry_price}")
    
    # 3. TÍNH QUANTITY TỰ ĐỘNG DỰA TRÊN CẶP TIỀN
    quantity = config.get_quantity_for_symbol(symbol, current_price)
    
    # 4. LẤY CÁC CONFIG KHÁC
    leverage = getattr(config, 'LEVERAGE', 10)
    stop_loss_pct = getattr(config, 'STOP_LOSS_PERCENT_LONG', 2.5)
    take_profit_pct = getattr(config, 'TAKE_PROFIT_PERCENT_LONG', 2.5)
    
    print(f"📊 THÔNG TIN LỆNH:")
    print(f"   • Quantity: {quantity}")
    print(f"   • Leverage: {leverage}x")
    print(f"   • Stop Loss: {stop_loss_pct}% giá")
    print(f"   • Take Profit: {take_profit_pct}% giá")
    print(f"   • Risk/Reward: 1:1")
    
    # 5. TÍNH STOP LOSS và TAKE PROFIT DỰA TRÊN GIÁ HIỆN TẠI
    stop_loss_price = round(current_price * (1 - stop_loss_pct/100), 4)
    take_profit_price = round(current_price * (1 + take_profit_pct/100), 4)
    
    print(f"💰 MỨC GIÁ:")
    print(f"   • Stop Loss: ${stop_loss_price}")
    print(f"   • Take Profit: ${take_profit_price}")
    print(f"   • Price Range: {stop_loss_price} ← {current_price} → {take_profit_price}")
    
    # 6. ĐẶT LỆNH MARKET BUY VỚI SL/TP
    print(f"🚀 Đang đặt lệnh Market Buy...")
    
    result = bybit_utils.place_market_order(
        symbol=bybit_symbol,
        side="Buy",
        qty=quantity,
        stop_loss_price=stop_loss_price,
        take_profit_price=take_profit_price
    )
    
    # 7. XỬ LÝ KẾT QUẢ
    if result.get('retCode') == 0:
        order_info = result['result']
        order_id = order_info.get('orderId')
        
        print(f"✅ ĐÃ ĐẶT LỆNH THÀNH CÔNG")
        print(f"   • Order ID: {order_id}")
        
        # Lấy thông tin chi tiết order
        order_details = None
        for i in range(3):  # Thử 3 lần
            time.sleep(1)  # Chờ order được xử lý
            order_details = get_order_details(order_id, bybit_symbol)
            if order_details and order_details['avgPrice'] > 0:
                break
        
        if order_details:
            executed_price = order_details['avgPrice']
            executed_qty = order_details['execQty']
            print(f"   • Giá khớp: ${executed_price}")
            print(f"   • Số lượng khớp: {executed_qty}")
        else:
            executed_price = current_price
            executed_qty = quantity
            print(f"⚠️ Không lấy được chi tiết order, dùng giá ước tính")
            print(f"   • Giá ước tính: ${executed_price}")
            print(f"   • Số lượng ước tính: {executed_qty}")
        
        # 8. KIỂM TRA STOP LOSS/TAKE PROFIT
        time.sleep(2)
        print(f"🔍 Kiểm tra Stop Loss/Take Profit...")
        
        try:
            position_info = bybit_utils.get_position_info(bybit_symbol)
            if position_info.get('retCode') == 0:
                positions = position_info['result']['list']
                for pos in positions:
                    if pos['symbol'] == bybit_symbol:
                        if pos.get('stopLoss'):
                            print(f"✅ STOP LOSS: ${pos['stopLoss']}")
                        else:
                            print(f"⚠️ Chưa thấy Stop Loss")
                        
                        if pos.get('takeProfit'):
                            print(f"✅ TAKE PROFIT: ${pos['takeProfit']}")
                        else:
                            print(f"⚠️ Chưa thấy Take Profit")
                        break
        except Exception as e:
            print(f"ℹ️ Không kiểm tra được SL/TP: {e}")
        
        # 9. TRẢ VỀ DICTIONARY VỚI THÔNG TIN CHO TRACKING
        return True, {
            'order_id': order_id,
            'avg_price': executed_price,
            'qty': executed_qty,
            'symbol': bybit_symbol,
            'stop_loss': stop_loss_price,
            'take_profit': take_profit_price,
            'raw_result': result
        }
    
    else:
        print(f"❌ LỆNH LONG THẤT BẠI!")
        print(f"   • Lỗi: {result.get('retMsg')}")
        print(f"   • Chi tiết: {result}")
        return False, result

# ====== MAIN ======
if __name__ == "__main__":
    if len(sys.argv) >= 3:
        symbol_arg = sys.argv[1]
        price_arg = float(sys.argv[2])
        execute_long(symbol_arg, price_arg)
    else:
        print("🔧 Test Mode: LONG with Stop Loss & Take Profit")
        # Test với các cặp tiền khác nhau
        test_pairs = ["LINKUSD", "BTCUSD", "ETHUSD", "SOLUSD"]
        for pair in test_pairs:
            print(f"\n{'='*50}")
            print(f"🧪 TEST: {pair}")
            print(f"{'='*50}")
            execute_long(pair, 0)
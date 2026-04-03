# # bybit/close_all.py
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

# def close_all_positions():  # ← ĐỔI TÊN HÀM THÀNH close_all_positions
#     """Đóng tất cả vị thế - TRẢ VỀ True nếu thành công"""
#     print("🔧 ĐÓNG TẤT CẢ VỊ THẾ...")
    
#     symbols_to_check = ["LINKUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT"]
#     closed_count = 0
#     total_found = 0
    
#     for symbol in symbols_to_check:
#         print(f"\n🔍 Kiểm tra {symbol}...")
        
#         position_data = bybit_utils.get_position_info(symbol)
        
#         if position_data.get('retCode') == 0:
#             for pos in position_data['result']['list']:
#                 size = float(pos.get('size', 0))
#                 if size > 0:
#                     total_found += 1
#                     side = pos.get('side', '')
#                     print(f"   • Có {size} {symbol} {side}")
                    
#                     close_side = "Sell" if side == "Buy" else "Buy"
                    
#                     print(f"   • Đang đóng bằng lệnh {close_side}...")
                    
#                     result = bybit_utils.place_market_order(
#                         symbol=symbol,
#                         side=close_side,
#                         qty=size
#                     )
                    
#                     if result.get('retCode') == 0:
#                         print(f"   ✅ Đã đóng {symbol}")
#                         closed_count += 1
#                     else:
#                         print(f"   ❌ Lỗi: {result.get('retMsg')}")
                    
#                     time.sleep(1)
    
#     print(f"\n📊 Tổng: {total_found} vị thế, đã đóng: {closed_count}")
    
#     if total_found == 0:
#         print("✅ Không có vị thế nào để đóng")
#         return True
#     elif closed_count == total_found:
#         print("✅ Đã đóng TẤT CẢ vị thế!")
#         return True
#     else:
#         print(f"⚠️ Chỉ đóng được {closed_count}/{total_found} vị thế")
#         return False

# # Giữ nguyên hàm cũ cho tương thích ngược
# def close_all_simple():
#     """Alias cho hàm cũ"""
#     return close_all_positions()

# if __name__ == "__main__":
#     success = close_all_positions()
#     if success:
#         print("🎯 HOÀN TẤT THÀNH CÔNG")
#     else:
#         print("❌ CÓ LỖI KHI ĐÓNG VỊ THẾ")

# bybit/close_all.py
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

def close_position(symbol, side):
    """Đóng position cho một cặp tiền cụ thể - TRẢ VỀ True nếu thành công"""
    print(f"🔧 ĐANG ĐÓNG {side} POSITION CHO {symbol}...")
    
    try:
        # Kiểm tra position thực tế
        position_data = bybit_utils.get_position_info(symbol)
        
        if position_data.get('retCode') == 0:
            position_found = False
            target_size = 0
            
            # Tìm position cho symbol này
            for pos in position_data['result']['list']:
                size = float(pos.get('size', 0))
                pos_side = pos.get('side', '')
                
                # Kiểm tra position có khớp với side không
                if size > 0 and pos_side.upper() == side.upper():
                    position_found = True
                    target_size = size
                    print(f"   • Tìm thấy {size} {symbol} {side}")
                    break
            
            if position_found and target_size > 0:
                # Tạo lệnh ngược lại để đóng position
                close_side = "Sell" if side.upper() == "LONG" or side.upper() == "BUY" else "Buy"
                
                print(f"   • Đang đóng bằng lệnh {close_side} {target_size}...")
                
                # Sử dụng place_market_order với reduce_only=True
                result = bybit_utils.place_market_order(
                    symbol=symbol,
                    side=close_side,
                    qty=target_size,
                    reduce_only=True
                )
                
                if result.get('retCode') == 0:
                    print(f"   ✅ Đã gửi lệnh đóng {symbol}")
                    
                    # Chờ 2 giây để hệ thống xử lý
                    time.sleep(2)
                    
                    # Kiểm tra lại xem đã đóng chưa
                    position_data_after = bybit_utils.get_position_info(symbol)
                    still_open = False
                    
                    if position_data_after.get('retCode') == 0:
                        for pos in position_data_after['result']['list']:
                            size_after = float(pos.get('size', 0))
                            if size_after > 0:
                                still_open = True
                                print(f"   ⚠️ Vẫn còn position {size_after}")
                                break
                    
                    if not still_open:
                        print(f"   ✅ Xác nhận: {symbol} đã đóng hoàn toàn")
                        return True
                    else:
                        print(f"   ⚠️ {symbol} vẫn còn position")
                        return False
                else:
                    print(f"   ❌ Lỗi gửi lệnh: {result.get('retMsg')}")
                    return False
            else:
                print(f"   ℹ️ Không tìm thấy position {side} cho {symbol}")
                return True  # Trả về True vì không có position để đóng
        else:
            print(f"   ❌ Lỗi lấy thông tin position: {position_data.get('retMsg')}")
            return False
            
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def close_all_positions():
    """Đóng tất cả vị thế - TRẢ VỀ True nếu thành công"""
    print("🔧 ĐÓNG TẤT CẢ VỊ THẾ...")
    
    symbols_to_check = ["LINKUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]
    closed_count = 0
    total_found = 0
    
    for symbol in symbols_to_check:
        print(f"\n🔍 Kiểm tra {symbol}...")
        
        position_data = bybit_utils.get_position_info(symbol)
        
        if position_data.get('retCode') == 0:
            for pos in position_data['result']['list']:
                size = float(pos.get('size', 0))
                if size > 0:
                    total_found += 1
                    side = pos.get('side', '')
                    print(f"   • Có {size} {symbol} {side}")
                    
                    close_side = "Sell" if side == "Buy" else "Buy"
                    
                    print(f"   • Đang đóng bằng lệnh {close_side}...")
                    
                    result = bybit_utils.place_market_order(
                        symbol=symbol,
                        side=close_side,
                        qty=size,
                        reduce_only=True
                    )
                    
                    if result.get('retCode') == 0:
                        print(f"   ✅ Đã đóng {symbol}")
                        closed_count += 1
                    else:
                        print(f"   ❌ Lỗi: {result.get('retMsg')}")
                    
                    time.sleep(1)
    
    print(f"\n📊 Tổng: {total_found} vị thế, đã đóng: {closed_count}")
    
    if total_found == 0:
        print("✅ Không có vị thế nào để đóng")
        return True
    elif closed_count == total_found:
        print("✅ Đã đóng TẤT CẢ vị thế!")
        return True
    else:
        print(f"⚠️ Chỉ đóng được {closed_count}/{total_found} vị thế")
        return False

# Hàm alias cho tương thích
def close_all_simple():
    """Alias cho hàm cũ"""
    return close_all_positions()

# TEST
if __name__ == "__main__":
    print("🧪 TESTING CLOSE FUNCTIONS")
    
    # Test close_position
    print("\n1. Test close_position('LINKUSDT', 'LONG'):")
    success1 = close_position("LINKUSDT", "LONG")
    print(f"   Result: {'✅ Success' if success1 else '❌ Failed'}")
    
    print("\n2. Test close_all_positions():")
    success2 = close_all_positions()
    print(f"   Result: {'✅ Success' if success2 else '❌ Failed'}")
    
    if success1 or success2:
        print("\n🎯 HOÀN TẤT THÀNH CÔNG")
    else:
        print("\n❌ CÓ LỖI KHI ĐÓNG VỊ THẾ")
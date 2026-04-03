# config.py
BYBIT_API_KEY = "NrW3AFwAzWQLNWDdLL"
BYBIT_API_SECRET = "ILHihzKvoNXDZGv4wzaPjEExkMKNj93u6zZB"

USE_TESTNET = True
BASE_URL = "https://api-demo.bybit.com" if USE_TESTNET else "https://api.bybit.com"

# Trading settings
STOP_LOSS_PERCENT_LONG = 2.5    
STOP_LOSS_PERCENT_SHORT = 2.5    
TAKE_PROFIT_PERCENT_LONG = 0.2  
TAKE_PROFIT_PERCENT_SHORT = 0.2  
LEVERAGE = 10          # Đòn bẩy

# Symbol mapping
SYMBOL_MAPPING = {
    "LINKUSD": "LINKUSDT",
    "BTCUSD": "BTCUSDT",
    "ETHUSD": "ETHUSDT",
    "SOLUSD": "SOLUSDT",
}

# GIÁ TRỊ POSITION CỐ ĐỊNH CHO TỪNG CẶP (USD)
POSITION_VALUE_USD = {
    "BTCUSDT": 3000,      # BTC: $2000 mỗi lệnh
    "ETHUSDT": 2000,      # ETH: $1500 mỗi lệnh  
    "LINKUSDT": 2000,      # LINK: $800 mỗi lệnh
    "SOLUSDT": 2000,      # SOL: $1000 mỗi lệnh
}

def get_quantity_for_symbol(symbol, price):
    """Tính số lượng hợp đồng theo quy tắc Bybit"""
    
    # STEP SIZES CỦA BYBIT (testnet)
    STEP_SIZES = {
        "BTCUSDT": 0.001,   # 0.001 BTC minimum
        "ETHUSDT": 0.01,    # 0.01 ETH minimum  
        "LINKUSDT": 1,      # 1 LINK minimum
        "SOLUSDT": 1,       # 1 SOL minimum
    }
    
    # POSITION VALUES
    POSITION_VALUES = {
        "BTCUSDT": 3000,     # $100 cho BTC (≈ 0.001 BTC)
        "ETHUSDT": 2000,     # $100 cho ETH (≈ 0.03 ETH)
        "LINKUSDT": 2000,    # $100 cho LINK (≈ 7 LINK)
        "SOLUSDT": 2000,     # $100 cho SOL (≈ 0.67 SOL)
    }
    
    # 1. Chuyển đổi symbol
    if symbol in SYMBOL_MAPPING:
        bybit_symbol = SYMBOL_MAPPING[symbol]
    elif "USD" in symbol:
        bybit_symbol = symbol.replace("USD", "USDT")
    else:
        bybit_symbol = symbol
    
    # 2. Lấy step size
    step_size = STEP_SIZES.get(bybit_symbol, 1)
    position_value = POSITION_VALUES.get(bybit_symbol, 100)
    
    # 3. Tính và làm tròn theo step size
    if price and price > 0:
        quantity = position_value / price
        
        # Làm tròn lên theo step size
        quantity = (quantity // step_size) * step_size
        
        # Đảm bảo tối thiểu
        if quantity < step_size:
            quantity = step_size
        
        print(f"   • Step Size: {step_size}")
        print(f"   • Position Value: ${position_value}")
        print(f"   • Quantity: {quantity}")
        print(f"   • Actual Value: ${quantity * price:.2f}")
        
        return quantity
    
    return step_size  # Trả về step size tối thiểu



# Giữ backward compatibility
DEFAULT_QUANTITY = 500.0
DEFAULT_SYMBOL = "LINKUSDT"
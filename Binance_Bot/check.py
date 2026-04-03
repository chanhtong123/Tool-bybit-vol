# check_ip.py
import requests

def get_my_ip():
    """Lấy IP public của bạn"""
    try:
        response = requests.get('https://api.ipify.org', timeout=5)
        return response.text
    except:
        try:
            response = requests.get('https://ifconfig.me', timeout=5)
            return response.text
        except:
            return "Không lấy được IP"

if __name__ == "__main__":
    my_ip = get_my_ip()
    print("="*50)
    print("🌐 IP CỦA BẠN ĐỂ THÊM VÀO BYBIT:")
    print("="*50)
    print(f"IP: {my_ip}")
    print("\nHƯỚNG DẪN:")
    print("1. Vào Bybit → Quản lý API")
    print("2. Click 'Chỉnh Sửa' trên key PMyrGBq8EmOuTgBEmR")
    print("3. Thêm IP trên vào mục 'IP Whitelist'")
    print("4. Save changes")
    print("="*50)
import os
import re
import time
import requests
import pyfiglet
import threading
import random
from termcolor import colored

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    text = """
  _    _  ____ _______  __          __     _____  
 | |  | |/ __ \__   __| \ \        / /\   |  __ \ 
 | |__| | |  | | | |     \ \  /\  / /  \  | |__) |
 |  __  | |  | | | |      \ \/  \/ / /\ \ |  _  / 
 | |  | | |__| | | |       \  /\  / ____ \| | \ \ 
 |_|  |_|\____/  |_|        \/  \/_/    \_\_|  \_\                                                                                                                                                                                     
    © BẢN QUYỀN CTE VCL! SOURCE CODE PYTHON !!!              
--------------------------------------------------------"""

    start_rgb = (255, 105, 180)  
    end_rgb   = (30, 144, 255)   

    def rgb_to_ansi(r, g, b):
        return f"\033[38;2;{r};{g};{b}m"

    reset = "\033[0m"
    length = sum(1 for ch in text if ch.strip() != "")  
    out, i = "", 0

    for ch in text:
        if ch.strip() != "":
            ratio = i / length
            r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * ratio)
            g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * ratio)
            b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * ratio)
            out += rgb_to_ansi(r, g, b) + ch + reset
            i += 1
        else:
            out += ch
    print(out)

def get_uid(cookie):
    try:
        return re.search(r'c_user=(\d+)', cookie).group(1)
    except:
        return '0'

def get_fb_dtsg_jazoest(cookie, target_id):
    try:
        response = requests.get(
            f'https://mbasic.facebook.com/privacy/touch/block/confirm/?bid={target_id}',
            headers={ 'cookie': cookie, 'user-agent': 'Mozilla/5.0' }
        ).text
        fb_dtsg = re.search('name="fb_dtsg" value="([^"]+)"', response).group(1)
        jazoest = re.search('name="jazoest" value="([^"]+)"', response).group(1)
        return fb_dtsg, jazoest
    except:
        return None, None

def get_eaag_token(cookie):
    try:
        res = requests.get(
            'https://business.facebook.com/business_locations',
            headers={ 'cookie': cookie, 'user-agent': 'Mozilla/5.0' }
        )
        return re.search(r'EAAG\w+', res.text).group()
    except:
        return None

def send_message(idbox, fb_dtsg, jazoest, cookie, message_body):
    try:
        uid = get_uid(cookie)
        timestamp = int(time.time() * 1000)
        data = {
            'thread_fbid': idbox,
            'action_type': 'ma-type:user-generated-message',
            'body': message_body,
            'client': 'mercury',
            'author': f'fbid:{uid}',
            'timestamp': timestamp,
            'offline_threading_id': str(timestamp),
            'message_id': str(timestamp),
            'source': 'source:chat:web',
            '__user': uid,
            '__a': '1',
            '__req': '1b',
            '__rev': '1015919737',
            'fb_dtsg': fb_dtsg,
            'jazoest': jazoest
        }
        headers = {
            'Cookie': cookie,
            'User-Agent': 'Mozilla/5.0',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        response = requests.post('https://www.facebook.com/messaging/send/', data=data, headers=headers)
        return response.status_code == 200
    except Exception as e:
        print(f'Lỗi gửi tới ID {idbox}: {e}')
        return False

def worker(cookie_data, id_list, message_list, base_delay):
    cookie = cookie_data['cookie']

    while True:
        try:
            fb_dtsg, jazoest = get_fb_dtsg_jazoest(cookie, id_list[0])
            if not fb_dtsg or not jazoest:
                print(f"Không lấy được fb_dtsg/jazoest")
                time.sleep(60)
                continue

            for idbox in id_list:
                for message_body in message_list:
                    success = send_message(idbox, fb_dtsg, jazoest, cookie, message_body)
                    if success:
                        print(f"Gửi tin nhắn thành công tới: {idbox}")
                    else:
                        print(f"Gửi tin nhắn thất bại tới: {idbox}")
                    
                    delay = base_delay + random.uniform(-0.5, 0.5)
                    if delay < 0:
                        delay = 0
                    time.sleep(delay)
        except Exception as err:
            print(f"Lỗi không xác định: {err}")
            time.sleep(60)

def treo_mess():
    cookie_list = []
    while True:
        ck = input(colored("=> Nhập cookie (Hoặc ấn 'enter' để dừng): ", 'white', attrs=['bold'])).strip()
        if ck.lower() in ['']:
            break
        if 'c_user=' in ck and 'xs=' in ck:
            cookie_list.append(ck)

    id_list = []
    while True:
        idbox = input(colored("=> Nhập ID Box (Hoặc ấn 'enter' để dừng): ", 'white', attrs=['bold'])).strip()
        if idbox.lower() in ['']:
            break
        if idbox.isdigit():
            id_list.append(idbox)

    file_list = []
    while True:
        name_file = input(colored("=> Nhập file.txt (Hoặc ấn 'enter' để dừng): ", 'white', attrs=['bold'])).strip()
        if name_file.lower() in ['']:
            break
        if name_file.endswith('.txt'):
            file_list.append(name_file)

    base_delay = int(input(colored('=> Nhập delay: ', 'white', attrs=['bold'])))

    user_data_list = []
    for index, ck in enumerate(cookie_list, 1):
        try:
            uid = get_uid(ck)
            token = get_eaag_token(ck)

            if token:
                res = requests.get(
                    f'https://graph.facebook.com/{uid}?fields=name&access_token={token}',
                    headers={'cookie': ck, 'user-agent': 'Mozilla/5.0'}
                ).json()
                name = res.get('name', f'User_{index}')
            else:
                name = f'User_{index}'

            user_data_list.append({'name': name, 'id': uid, 'cookie': ck})
        except Exception as e:
            print(f"[{index}] Lỗi lấy thông tin user: {e}")

    message_list = []
    for f in file_list:
        try:
            with open(f, 'r', encoding='utf-8') as file:
                content = file.read().strip()
                if content:
                    message_list.append(content)
        except Exception as e:
            print(f'Lỗi đọc file {f}: {e}')

    if not user_data_list:
        print("❌ cookie không hợp lệ!")
        return
    if not id_list:
        print("❌ Không có ID Box!")
        return
    if not message_list:
        print("Không có nội dung tin nhắn để gửi")
        return

    for data in user_data_list:
        thread = threading.Thread(target=worker, args=(data, id_list, message_list, base_delay), daemon=True)
        thread.start()

    print(pastel(173, 216, 230, "☘️ 𝘊𝘵𝘦𝘝𝘤𝘭 𝘍𝘰𝘳𝘦𝘷𝘦𝘳"))
    print("\n=== 🚀 BẮT ĐẦU TRIỂN KHAI SPAM ===")
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print(pastel(255, 182, 193, "👋 Goodbye!"))

def nhay_mess():
    cookie_list = []
    while True:
        ck = input(colored("=> Nhập cookie (Hoặc ấn 'enter' để dừng): ", 'cyan', attrs=['bold'])).strip()
        if ck == "":
            break
        if 'c_user=' in ck and 'xs=' in ck:
            cookie_list.append(ck)

    id_list = []
    while True:
        idbox = input(colored("=> Nhập ID Box (Hoặc ấn 'enter' để dừng): ", 'cyan', attrs=['bold'])).strip()
        if idbox == "":
            break
        if idbox.isdigit():
            id_list.append(idbox)

    name_file = input(colored("=> Nhập file ngôn [ví dụ file.txt]: ", 'cyan', attrs=['bold'])).strip()
    if name_file == "":
        name_file = ""

    base_delay = int(input(colored('=> Nhập delay: ', 'cyan', attrs=['bold'])))

    user_data_list = []
    for index, ck in enumerate(cookie_list, 1):
        try:
            uid = get_uid(ck)
            token = get_eaag_token(ck)

            if token:
                res = requests.get(
                    f'https://graph.facebook.com/{uid}?fields=name&access_token={token}',
                    headers={'cookie': ck, 'user-agent': 'Mozilla/5.0'}
                ).json()
                name = res.get('name', f'User_{index}')
            else:
                name = f'User_{index}'

            user_data_list.append({'name': name, 'id': uid, 'cookie': ck})
        except Exception as e:
            print(f"[{index}] Lỗi lấy thông tin user: {e}")

    try:
        with open(name_file, 'r', encoding='utf-8') as file:
            message_list = [line.strip() for line in file if line.strip()]
    except Exception as e:
        print(f'Lỗi đọc file {name_file}: {e}')
        return

    if not user_data_list:
        print("Không có cookie hợp lệ để chạy")
        return
    if not id_list:
        print("Không có ID Box nào được nhập")
        return
    if not message_list:
        print(f"File {name_file} không có nội dung")
        return

    def auto_worker(cookie_data, id_list, message_list, base_delay):
        cookie = cookie_data['cookie']
        index = 0
        while True:
            try:
                fb_dtsg, jazoest = get_fb_dtsg_jazoest(cookie, id_list[0])
                if not fb_dtsg or not jazoest:
                    print(f"Không lấy được fb_dtsg/jazoest")
                    time.sleep(60)
                    continue

                for idbox in id_list:
                    message_body = message_list[index]
                    success = send_message(idbox, fb_dtsg, jazoest, cookie, message_body)
                    if success:
                        print(f"Gửi tin nhắn thành công: {name_file}")
                    else:
                        print(f"Gửi tin nhắn thất bại: {name_file}")
                    
                    index = (index + 1) % len(message_list)
                    delay = base_delay + random.uniform(-0.5, 0.5)
                    if delay < 0:
                        delay = 0
                    time.sleep(delay)
            except Exception as err:
                print(f"Lỗi không xác định: {err}")
                time.sleep(60)

    for data in user_data_list:
        thread = threading.Thread(target=auto_worker, args=(data, id_list, message_list, base_delay), daemon=True)
        thread.start()

    print(pastel(173, 216, 230, "☘️ 𝘊𝘵𝘦𝘝𝘤𝘭 𝘍𝘰𝘳𝘦𝘷𝘦𝘳"))
    print("=== 🚀 BẮT ĐẦU TRIỂN KHAI SPAM ===")
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print(pastel(255, 182, 193, "👋 Goodbye!"))  

def pastel(r, g, b, text):
    return f"\033[38;2;{r};{g};{b}m{text}\033[0m"

def main():
    clear()
    banner()
    print(pastel(255, 215, 128, "=" * 50))
    print("         TOOL WAR BOX MESSENGER ĐA ❄️")
    print(pastel(255, 215, 128, "=" * 50))
    print(pastel(255, 182, 193, "➩ 1. Treo Ngôn Messenger"))
    print(pastel(255, 215, 128, "--" * 25))
    print(pastel(144, 238, 144, "➩ 2. Treo Nhây Messenger"))
    print(pastel(255, 215, 128, "--" * 25))
    print(pastel(173, 216, 230, "➩ 3. Thoát!"))
    print(pastel(255, 215, 128, "--" * 25))

    choice = input(pastel(255, 215, 128, "➩ Chọn chức năng [ví dụ: 1]: ")).strip()
    if choice == '1':
        treo_mess()
    elif choice == '2':
        nhay_mess()
    else:
        print(pastel(255, 215, 128, "👋 Goodbye!"))

if __name__ == '__main__':
    main()

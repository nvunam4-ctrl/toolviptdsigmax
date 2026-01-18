import os
import sys
import time
import requests
import json
import re
import threading
from datetime import datetime

# ==========================================
# [ CONFIGURATION & UI SYSTEM ]
# ==========================================

class Colors:
    """Hệ thống màu sắc nâng cao"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'
    WHITE = '\033[1;37m'
    MAGENTA = '\033[1;35m'
    
    @staticmethod
    def gradient(text):
        """Tạo hiệu ứng gradient cho văn bản (giả lập)"""
        colors = [Colors.RED, Colors.YELLOW, Colors.GREEN, Colors.CYAN, Colors.BLUE, Colors.MAGENTA]
        result = ""
        for i, char in enumerate(text):
            if char != ' ':
                result += colors[i % len(colors)] + char
            else:
                result += " "
        return result + Colors.RESET

class UI:
    """Quản lý giao diện người dùng"""
    def __init__(self):
        self.clear()

    @staticmethod
    def clear():
        os.system("cls" if os.name == "nt" else "clear")

    @staticmethod
    def banner():
        art = f"""
{Colors.CYAN}╔══════════════════════════════════════════════════════════════════╗
║{Colors.WHITE}                      {Colors.RED}I N S T A G R A M   T O O L{Colors.CYAN}                 
╠══════════════════════════════════════════════════════════════════╣
║  {Colors.RED}▄▄▄█████▓▓█████▄   ██████  ██▓  ▄████ {Colors.CYAN}                      
║  {Colors.RED}▓  ██▒ ▓▒▒██▀ ██▌▒██    ▒ ▓██▒ ██▒ ▀█▒{Colors.CYAN}                      
║  {Colors.RED}▒ ▓██░ ▒░░██   █▌░ ▓██▄   ▒██▒▒██░▄▄▄░{Colors.CYAN}                      
║  {Colors.RED}░ ▓██▓ ░ ░▓█▄   ▌  ▒   ██▒░██░░▓█  ██▓{Colors.CYAN}                      
║  {Colors.RED}  ▒██▒ ░ ░▒████▓ ▒██████▒▒░██░░▒▓███▀▒{Colors.CYAN}                      
║  {Colors.RED}  ▒ ░░    ▒▒▓  ▒ ▒ ▒▓▒ ▒ ░░▓   ░▒   ▒ {Colors.CYAN}                      
║  {Colors.RED}    ░     ░ ▒  ▒ ░ ░▒  ░ ░ ▒ ░  ░   ░ {Colors.CYAN}                      
║  {Colors.RED}  ░       ░ ░  ░ ░  ░  ░   ▒ ░░ ░   ░ {Colors.CYAN}                      
║  {Colors.RED}            ░          ░   ░        ░ {Colors.CYAN}                      
║  {Colors.RED}          ░                            {Colors.CYAN}                      
╚══════════════════════════════════════════════════════════════════╝
        """
        # Animation typing effect for banner
        for line in art.split('\n'):
            sys.stdout.write(line + '\n')
            sys.stdout.flush()
            time.sleep(0.005)
        print(f"{Colors.WHITE}{'='*68}")

    @staticmethod
    def print_info(label, value, color=Colors.CYAN):
        print(f"{Colors.WHITE}[{color}•{Colors.WHITE}] {label}: {color}{value}{Colors.RESET}")

    @staticmethod
    def print_success(text):
        print(f"{Colors.GREEN}[SUCCESS] {Colors.WHITE}{text}")

    @staticmethod
    def print_error(text):
        print(f"{Colors.RED}[ERROR] {Colors.WHITE}{text}")

    @staticmethod
    def print_warning(text):
        print(f"{Colors.YELLOW}[WARNING] {Colors.WHITE}{text}")

class Dashboard:
    """Hiển thị Dashboard thống kê trực tiếp"""
    def __init__(self):
        self.stats = {
            'total': 0,
            'success': 0,
            'fail': 0,
            'xp': 0,
            'job_type': 'WAITING'
        }
        self.running = True

    def update(self, success=False, job_type='RUNNING', xp=0):
        self.stats['total'] += 1
        if success:
            self.stats['success'] += 1
            self.stats['xp'] += xp
        else:
            self.stats['fail'] += 1
        self.stats['job_type'] = job_type
        self.render()

    def render(self):
        # Di chuyển con trỏ lên trên để ghi đè dashboard
        sys.stdout.write(f"\033[2;0H") 
        dashboard_ui = f"""
{Colors.BLUE}╔══════════════════════════════════════════════════════════════════╗
║{Colors.WHITE}  STATUS MONITORING SYSTEM - INSTAGRAM TOOL {Colors.BLUE}                  ║
╠══════════════════════════════════════════════════════════════════╣
║  {Colors.CYAN}Job Type   :{Colors.WHITE} {self.stats['job_type']:<15} {Colors.BLUE}│{Colors.CYAN} Total Jobs :{Colors.WHITE} {self.stats['total']:<10} {Colors.BLUE}║
║  {Colors.GREEN}Success    :{Colors.WHITE} {self.stats['success']:<15} {Colors.BLUE}│{Colors.RED} Fail       :{Colors.WHITE} {self.stats['fail']:<10} {Colors.BLUE}║
║  {Colors.YELLOW}Coins Earned:{Colors.WHITE} {self.stats['xp']:<15} {Colors.BLUE}│{Colors.MAGENTA} Time       :{Colors.WHITE} {datetime.now().strftime('%H:%M:%S'):<10} {Colors.BLUE}║
╚══════════════════════════════════════════════════════════════════╝
"""
        sys.stdout.write(dashboard_ui)
        sys.stdout.flush()

# ==========================================
# [ NETWORK & API HANDLER ]
# ==========================================

class RequestManager:
    """Quản lý Request Session và Headers"""
    def __init__(self, cookie):
        self.session = requests.Session()
        self.cookie = cookie
        self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        self.csrf_token = None
        self.app_id = None
        self.ig_ajax = None
        self.viewer_id = None
        self._init_ig_session()

    def _init_ig_session(self):
        """Khởi tạo session và lấy token từ Instagram"""
        try:
            headers = {
                'User-Agent': self.user_agent,
                'Cookie': self.cookie,
                'Referer': 'https://www.instagram.com/',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            }
            response = self.session.get('https://www.instagram.com/', headers=headers, timeout=10)
            
            # Sử dụng Regex để lấy token (chính xác hơn split)
            csrf_match = re.search(r'"csrf_token":"(.*?)"', response.text)
            app_id_match = re.search(r'"X-IG-App-ID":"(.*?)"', response.text)
            ajax_match = re.search(r'"rev":\s*"(\d+)"', response.text)
            viewer_match = re.search(r'"viewerId":"(.*?)"', response.text)

            if csrf_match and app_id_match:
                self.csrf_token = csrf_match.group(1)
                self.app_id = app_id_match.group(1)
                self.ig_ajax = ajax_match.group(1) if ajax_match else "1"
                self.viewer_id = viewer_match.group(1) if viewer_match else "0"
                return True
            return False
        except Exception as e:
            UI.print_error(f"Lỗi kết nối IG: {e}")
            return False

    def get_headers(self, referer='https://www.instagram.com/'):
        """Trả về headers chuẩn cho mỗi request"""
        return {
            'authority': 'www.instagram.com',
            'accept': '*/*',
            'accept-language': 'vi-VN,vi;q=0.9',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'referer': referer,
            'user-agent': self.user_agent,
            'viewport-width': '1920',
            'x-asbd-id': '198387',
            'x-csrftoken': self.csrf_token,
            'x-ig-app-id': self.app_id,
            'x-ig-www-claim': 'hmac.AR0kbnnl4Sg351vNHgTi5an3lniwX9V0L8BktreD7ETXQhLL',
            'x-instagram-ajax': self.ig_ajax,
            'x-requested-with': 'XMLHttpRequest',
            'cookie': self.cookie,
        }

    def post(self, url, data=None, referer='https://www.instagram.com/'):
        return self.session.post(url, headers=self.get_headers(referer), data=data)

    def get(self, url):
        return self.session.get(url)

class TraoDoiSubAPI:
    """Tương tác với API Traodoisub"""
    def __init__(self, token):
        self.token = token
        self.base_url = 'https://traodoisub.com/api/'
        self.user_info = None
        self._login()

    def _login(self):
        url = f"{self.base_url}?fields=profile&access_token={self.token}"
        try:
            res = requests.get(url).json()
            if 'success' in res:
                self.user_info = res['data']
                UI.print_success("Đăng nhập TĐS thành công!")
                return True
            else:
                UI.print_error("Sai Token TĐS hoặc hết hạn!")
                return False
        except:
            UI.print_error("Không thể kết nối tới Traodoisub!")
            return False

    def check_config(self, ig_id):
        url = f"{self.base_url}?fields=instagram_run&id={ig_id}&access_token={self.token}"
        try:
            res = requests.get(url).json()
            if 'success' in res:
                return res['data']
            return None
        except:
            return None

    def get_job(self, type_field):
        url = f"{self.base_url}?fields={type_field}&access_token={self.token}"
        try:
            res = requests.get(url).json()
            if 'success' in res and len(res['data']) > 0:
                return res['data'][0]
            return None
        except:
            return None

    def submit_job(self, type_cache, job_id):
        url = f"{self.base_url}coin/?type={type_cache}&id={job_id}&access_token={self.token}"
        try:
            res = requests.get(url).json()
            return res
        except:
            return None

# ==========================================
# [ CORE LOGIC ]
# ==========================================

class InstaBotPro:
    def __init__(self):
        self.ui = UI()
        self.dashboard = Dashboard()
        self.tds = None
        self.req_manager = None
        self.running = False

    def start(self):
        self.ui.banner()
        
        # 1. Login TDS
        token = input(f"{Colors.CYAN}[{Colors.WHITE}INPUT{Colors.CYAN}] Nhập Token TĐS: {Colors.WHITE}")
        if not self.tds_login(token):
            return

        # 2. Input Cookie & Init IG
        cookie = input(f"{Colors.CYAN}[{Colors.WHITE}INPUT{Colors.CYAN}] Nhập Cookie Instagram: {Colors.WHITE}")
        print(f"{Colors.YELLOW}Đang phân tích cookie và kết nối Instagram...")
        
        self.req_manager = RequestManager(cookie)
        if not self.req_manager.csrf_token:
            UI.print_error("Cookie chết hoặc không lấy được CSRF Token!")
            return

        # 3. Check Config
        config = self.tds.check_config(self.req_manager.viewer_id)
        if config:
            self.ui.print_info("User Cấu Hình", config['uniqueID'], Colors.GREEN)
        else:
            UI.print_warning("Chưa cấu hình ID trên TĐS nhưng có thể vẫn chạy được.")

        # 4. Menu
        self.ui.clear()
        self.ui.banner()
        self.ui.print_info("User TĐS", self.tds.user_info['user'], Colors.YELLOW)
        self.ui.print_info("Xu Còn Lại", self.tds.user_info['xu'], Colors.GREEN)
        
        print(f"""
{Colors.WHITE}Chọn Nhiệm Vụ:
 {Colors.GREEN}[1]{Colors.WHITE} --- Chạy Like (Tym) Post
 {Colors.GREEN}[2]{Colors.WHITE} --- Chạy Follow Người Dùng
 {Colors.GREEN}[3]{Colors.WHITE} --- Chạy Like Comment
        """)
        
        choice = input(f"{Colors.CYAN}[{Colors.WHITE}SELECT{Colors.CYAN}] Nhập lựa chọn (1-3): {Colors.WHITE}")
        delay = int(input(f"{Colors.CYAN}[{Colors.WHITE}INPUT{Colors.CYAN}] Nhập Delay (giây): {Colors.WHITE}"))

        self.ui.clear()
        self.ui.banner()
        print(f"\n{Colors.GREEN}KHỞI ĐỘNG TRÌNH TỰ ĐỘNG...{Colors.RESET}\n")
        time.sleep(1)
        
        # Chạy Dashboard ở luồng riêng (Mock vì python console đơn luồng khó cập nhật real-time với print log)
        # Ở đây ta sẽ update dashboard sau mỗi vòng lặp chính.
        
        mode_map = {
            '1': ('instagram_like', 'INS_LIKE_CACHE', self.run_like),
            '2': ('instagram_follow', 'INS_FOLLOW_CACHE', self.run_follow),
            '3': ('instagram_likecmt', 'INS_LIKECMT_CACHE', self.run_like_cmt)
        }

        if choice in mode_map:
            field, cache_type, func = mode_map[choice]
            self.running = True
            try:
                func(field, cache_type, delay)
            except KeyboardInterrupt:
                print(f"\n{Colors.RED}Đã dừng bot bởi người dùng.")
        else:
            UI.print_error("Lựa chọn không hợp lệ!")

    def tds_login(self, token):
        self.tds = TraoDoiSubAPI(token)
        return self.tds.user_info is not None

    def animate_progress(self, seconds, message="Đợi tiếp theo"):
        """Hiệu ứng đếm ngược thanh tiến trình"""
        width = 30
        for i in range(seconds + 1):
            percent = i / seconds
            filled = int(width * percent)
            bar = '█' * filled + '░' * (width - filled)
            sys.stdout.write(f"\r{Colors.CYAN}{message} {Colors.WHITE}|{Colors.GREEN}{bar}{Colors.WHITE}| {i}/{seconds}s")
            sys.stdout.flush()
            time.sleep(1)
        sys.stdout.write("\r" + " " * (width + 20) + "\r") # Xóa dòng

    def run_like(self, field, cache_type, delay):
        while self.running:
            self.dashboard.render() # Cập nhật giao diện
            
            # Lấy Job
            job = self.tds.get_job(field)
            if not job:
                UI.print_warning("Hết nhiệm vụ hoặc đang tải...")
                self.animate_progress(5, "Đang tìm nhiệm vụ")
                continue

            job_id = job['id']
            target_id = job_id.split('_')[0] # Lấy ID post
            link = job['link']
            
            # Xử lý action
            headers = self.req_manager.get_headers(link)
            url = f"https://www.instagram.com/web/likes/{target_id}/like/"
            
            try:
                res = self.req_manager.post(url, headers=headers)
                
                # Submit coin
                submit = self.tds.submit_job(cache_type, job_id)
                
                if 'ok' in res.text or res.status_code == 200:
                    msg = submit.get('data', {}).get('msg', 'Done')
                    pending = submit.get('data', {}).get('pending', 0)
                    
                    self.dashboard.update(success=True, job_type="LIKE POST", xp=5) # Giả định xp
                    print(f"\r{Colors.GREEN}[{Colors.WHITE}SUCCESS{Colors.GREEN}] {Colors.WHITE}ID: {target_id} | {Colors.YELLOW}{msg} {Colors.WHITE}| Pending: {pending}")
                else:
                    self.dashboard.update(success=False, job_type="LIKE FAIL")
                    print(f"\r{Colors.RED}[{Colors.WHITE}FAIL{Colors.RED}] {Colors.WHITE}ID: {target_id} | {Colors.RED}Lỗi Server IG hoặc TDS")
                
            except Exception as e:
                self.dashboard.update(success=False, job_type="ERROR")
                print(f"\r{Colors.RED}[{Colors.WHITE}EXCEPTION{Colors.RED}] {str(e)}")

            self.animate_progress(delay, "Delay")

    def run_follow(self, field, cache_type, delay):
        while self.running:
            self.dashboard.render()
            
            job = self.tds.get_job(field)
            if not job:
                self.animate_progress(5, "Đang tìm nhiệm vụ")
                continue

            job_id = job['id']
            target_id = job_id.split('_')[0]
            link = job['link']

            headers = self.req_manager.get_headers(link)
            url = f"https://www.instagram.com/web/friendships/{target_id}/follow/"
            
            try:
                res = self.req_manager.post(url, headers=headers)
                submit = self.tds.submit_job(cache_type, job_id)
                
                if 'ok' in res.text or res.status_code == 200:
                    msg = submit.get('data', {}).get('msg', 'Done')
                    pending = submit.get('data', {}).get('pending', 0)
                    
                    self.dashboard.update(success=True, job_type="FOLLOW", xp=8)
                    print(f"\r{Colors.GREEN}[{Colors.WHITE}SUCCESS{Colors.GREEN}] {Colors.WHITE}ID: {target_id} | {Colors.YELLOW}{msg} {Colors.WHITE}| Pending: {pending}")
                else:
                    self.dashboard.update(success=False)
                    print(f"\r{Colors.RED}[{Colors.WHITE}FAIL{Colors.RED}] {Colors.WHITE}ID: {target_id}")
            
            except Exception as e:
                self.dashboard.update(success=False)
                print(f"\r{Colors.RED}[{Colors.WHITE}EXCEPTION{Colors.RED}] {str(e)}")

            self.animate_progress(delay, "Delay")

    def run_like_cmt(self, field, cache_type, delay):
        while self.running:
            self.dashboard.render()
            
            job = self.tds.get_job(field)
            if not job:
                self.animate_progress(5, "Đang tìm nhiệm vụ")
                continue

            job_id = job['id']
            target_id = job_id.split('_')[0]
            link = job.get('link_web', job.get('link', ''))

            headers = self.req_manager.get_headers(link)
            url = f"https://www.instagram.com/web/comments/like/{target_id}"
            
            try:
                res = self.req_manager.post(url, headers=headers)
                submit = self.tds.submit_job(cache_type, job_id)
                
                if 'ok' in res.text or res.status_code == 200:
                    msg = submit.get('data', {}).get('msg', 'Done')
                    pending = submit.get('data', {}).get('pending', 0)
                    
                    self.dashboard.update(success=True, job_type="LIKE CMT", xp=6)
                    print(f"\r{Colors.GREEN}[{Colors.WHITE}SUCCESS{Colors.GREEN}] {Colors.WHITE}ID: {target_id} | {Colors.YELLOW}{msg} {Colors.WHITE}| Pending: {pending}")
                else:
                    self.dashboard.update(success=False)
                    print(f"\r{Colors.RED}[{Colors.WHITE}FAIL{Colors.RED}] {Colors.WHITE}ID: {target_id}")
            
            except Exception as e:
                self.dashboard.update(success=False)
                print(f"\r{Colors.RED}[{Colors.WHITE}EXCEPTION{Colors.RED}] {str(e)}")

            self.animate_progress(delay, "Delay")

# ==========================================
# [ MAIN ENTRY ]
# ==========================================

if __name__ == "__main__":
    try:
        bot = InstaBotPro()
        bot.start()
    except Exception as e:
        print(f"{Colors.RED}Lỗi hệ thống: {e}")
        input(f"{Colors.WHITE}Nhấn Enter để thoát...")
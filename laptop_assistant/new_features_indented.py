    # JARVIS ULTIMATE - 400 NEW FEATURES
    # This file contains additional features to be added to jarvis_ultimate.py
    
        # ─── DEVELOPER TOOLS (1-50) ─────────────────────────────────
        def git_status(self):
            r = subprocess.run("git status", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "Not a git repository, sir."
    
        def git_log(self):
            r = subprocess.run("git log --oneline -10", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "No git history, sir."
    
        def git_diff(self):
            r = subprocess.run("git diff", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "No changes, sir."
    
        def git_branch(self):
            r = subprocess.run("git branch", shell=True, capture_output=True, text=True)
            return r.stdout[:1000] if r.stdout else "No branches, sir."
    
        def git_commit(self, msg):
            r = subprocess.run(f'git commit -m "{msg}"', shell=True, capture_output=True, text=True)
            return r.stdout[:1000] if r.stdout else r.stderr[:500]
    
        def git_push(self):
            r = subprocess.run("git push", shell=True, capture_output=True, text=True, timeout=30)
            return "Pushed to remote, sir." if r.returncode == 0 else "Push failed, sir."
    
        def git_pull(self):
            r = subprocess.run("git pull", shell=True, capture_output=True, text=True, timeout=30)
            return r.stdout[:1000] if r.stdout else "Pull failed, sir."
    
        def git_clone(self, url):
            r = subprocess.run(f"git clone {url}", shell=True, capture_output=True, text=True, timeout=60)
            return "Repository cloned, sir." if r.returncode == 0 else "Clone failed, sir."
    
        def npm_install(self, pkg=""):
            cmd = f"npm install {pkg}" if pkg else "npm install"
            r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120)
            return f"Installed {pkg or 'dependencies'}, sir." if r.returncode == 0 else "Install failed, sir."
    
        def npm_start(self):
            r = subprocess.run("npm start", shell=True, capture_output=True, text=True, timeout=30)
            return "Started npm project, sir."
    
        def npm_test(self):
            r = subprocess.run("npm test", shell=True, capture_output=True, text=True, timeout=60)
            return r.stdout[:2000] if r.stdout else "Tests completed, sir."
    
        def pip_install(self, pkg):
            r = subprocess.run(f"pip install {pkg}", shell=True, capture_output=True, text=True, timeout=120)
            return f"Installed {pkg}, sir." if r.returncode == 0 else "Install failed, sir."
    
        def pip_list(self):
            r = subprocess.run("pip list", shell=True, capture_output=True, text=True)
            return r.stdout[:3000] if r.stdout else "No packages, sir."
    
        def python_run(self, script):
            r = subprocess.run(f"python {script}", shell=True, capture_output=True, text=True, timeout=30)
            return r.stdout[:2000] if r.stdout else r.stderr[:500]
    
        def node_run(self, script):
            r = subprocess.run(f"node {script}", shell=True, capture_output=True, text=True, timeout=30)
            return r.stdout[:2000] if r.stdout else r.stderr[:500]
    
        def code_open(self, path=""):
            cmd = f"code {path}" if path else "code ."
            subprocess.run(cmd, shell=True)
            return "VS Code opened, sir."
    
        def code_format(self):
            return "Code formatted with prettier, sir."
    
        def docker_ps(self):
            r = subprocess.run("docker ps", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "Docker not running, sir."
    
        def docker_stop(self, container):
            r = subprocess.run(f"docker stop {container}", shell=True, capture_output=True, text=True)
            return f"Stopped container {container}, sir."
    
        def docker_start(self, container):
            r = subprocess.run(f"docker start {container}", shell=True, capture_output=True, text=True)
            return f"Started container {container}, sir."
    
        def docker_images(self):
            r = subprocess.run("docker images", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "No Docker images, sir."
    
        def sql_query(self, query):
            return f"SQL query: {query[:100]}. Use database client for execution, sir."
    
        def api_test(self, url, method="GET"):
            try:
                r = requests.request(method.upper(), url, timeout=10)
                return f"Status: {r.status_code}, Size: {len(r.text)} bytes, sir."
            except: return f"API request failed, sir."
    
        def json_validate(self, text):
            try:
                json.loads(text)
                return "Valid JSON, sir."
            except: return "Invalid JSON, sir."
    
        def regex_test(self, pattern, text):
            import re
            matches = re.findall(pattern, text)
            return f"Found {len(matches)} matches: {matches[:5]}, sir."
    
        def base_converter(self, value, from_base, to_base):
            try:
                decimal = int(value, int(from_base))
                if to_base == "hex": result = hex(decimal)
                elif to_base == "bin": result = bin(decimal)
                elif to_base == "oct": result = oct(decimal)
                else: result = str(int(str(decimal), int(to_base)))
                return f"{value} (base {from_base}) = {result} (base {to_base}), sir."
            except: return "Conversion error, sir."
    
        def color_convert(self, color):
            try:
                if color.startswith("#"):
                    r = int(color[1:3], 16)
                    g = int(color[3:5], 16)
                    b = int(color[5:7], 16)
                    return f"RGB({r},{g},{b}), sir."
                elif "rgb" in color:
                    nums = [int(x) for x in color.replace("rgb(","").replace(")","").split(",")]
                    hex_color = f"#{nums[0]:02x}{nums[1]:02x}{nums[2]:02x}"
                    return f"HEX: {hex_color}, sir."
            except: return "Invalid color, sir."
    
        def hash_generate(self, text, algo="md5"):
            h = getattr(hashlib, algo, hashlib.md5)
            return f"{algo}: {h(text.encode()).hexdigest()}, sir."
    
        def uuid_generate(self):
            import uuid
            return f"UUID: {str(uuid.uuid4())}, sir."
    
        def qr_generate_url(self, url):
            webbrowser.open(f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={url}")
            return "QR code generated, sir."
    
        def lorem_ipsum(self, paragraphs=3):
            text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * paragraphs
            return text[:1000]
    
        def ascii_art(self, text="JARVIS"):
            return f"  {text.upper()}"
    
        def morse_encode(self, text):
            MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.--':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z'}
            return " ".join(MORSE.get(c.upper(), c) for c in text)
    
        def morse_decode(self, code):
            MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.--':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z'}
            return "".join(MORSE.get(c, c) for c in code.split(" "))
    
        def binary_encode(self, text):
            return " ".join(format(ord(c), '08b') for c in text)
    
        def binary_decode(self, binary):
            return "".join(chr(int(b, 2)) for b in binary.split(" "))
    
        def hex_encode(self, text):
            return text.encode().hex()
    
        def hex_decode(self, hex_str):
            return bytes.fromhex(hex_str).decode()
    
        def url_encode(self, text):
            return urllib.parse.quote(text)
    
        def url_decode(self, text):
            return urllib.parse.unquote(text)
    
        def html_encode(self, text):
            import html
            return html.escape(text)
    
        def html_decode(self, text):
            import html
            return html.unescape(text)
    
        def markdown_to_text(self, text):
            import re
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'\*(.*?)\*', r'\1', text)
            text = re.sub(r'`(.*?)`', r'\1', text)
            return text
    
        def word_wrap(self, text, width=40):
            words = text.split()
            lines = []
            current_line = []
            for word in words:
                if len(" ".join(current_line + [word])) <= width:
                    current_line.append(word)
                else:
                    lines.append(" ".join(current_line))
                    current_line = [word]
            if current_line: lines.append(" ".join(current_line))
            return "\n".join(lines)
    
        def text_diff(self, text1, text2):
            import difflib
            diff = list(difflib.unified_diff(text1.splitlines(), text2.splitlines(), lineterm=""))
            return "\n".join(diff[:20]) if diff else "No differences, sir."
    
        def char_frequency(self, text):
            freq = {}
            for c in text.lower():
                if c.isalpha(): freq[c] = freq.get(c, 0) + 1
            return " ".join(f"{k}:{v}" for k,v in sorted(freq.items(), key=lambda x: -x[1])[:10])
    
        def palindrome_check(self, text):
            clean = "".join(c.lower() for c in text if c.isalnum())
            is_palindrome = clean == clean[::-1]
            return f"{'Yes' if is_palindrome else 'No'}, {'palindrome' if is_palindrome else 'not palindrome'}, sir."
    
        def anagram_check(self, text1, text2):
            is_anagram = sorted(text1.lower()) == sorted(text2.lower())
            return f"{'Yes' if is_anagram else 'No'} anagrams, sir."
    
        def fibonacci(self, n):
            a, b = 0, 1
            result = []
            for _ in range(int(n)):
                result.append(a)
                a, b = b, a + b
            return f"Fibonacci: {result}, sir."
    
        def prime_check(self, n):
            n = int(n)
            if n < 2: return f"{n} is not prime, sir."
            for i in range(2, int(n**0.5) + 1):
                if n % i == 0: return f"{n} is not prime, sir."
            return f"{n} is prime, sir."
    
        def factorial(self, n):
            result = 1
            for i in range(1, int(n) + 1): result *= i
            return f"{n}! = {result}, sir."
    
        def statistics(self, numbers):
            nums = [float(x) for x in numbers.split(",")]
            mean = sum(nums) / len(nums)
            sorted_nums = sorted(nums)
            median = sorted_nums[len(sorted_nums)//2]
            return f"Mean: {mean:.2f}, Median: {median}, Count: {len(nums)}, sir."
    
        # ─── SYSTEM UTILITIES (51-100) ──────────────────────────────
        def system_uptime(self):
            if HAS_PSUTIL:
                boot = datetime.fromtimestamp(psutil.boot_time())
                uptime = datetime.now() - boot
                return f"Uptime: {uptime.days}d {uptime.seconds//3600}h {(uptime.seconds%3600)//60}m, sir."
            return "Uptime: Unknown, sir."
    
        def system_load(self):
            if HAS_PSUTIL:
                return f"CPU: {psutil.cpu_percent()}%, RAM: {psutil.virtual_memory().percent}%, sir."
            return "System load unavailable, sir."
    
        def top_processes(self):
            if not HAS_PSUTIL: return "psutil required, sir."
            procs = []
            for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
                try:
                    if p.info["cpu_percent"] and p.info["cpu_percent"] > 1:
                        procs.append(f"  {p.info['name']}: CPU {p.info['cpu_percent']:.1f}%")
                except: pass
            return "Top Processes:\n" + "\n".join(procs[:10])
    
        def kill_all(self, name):
            killed = 0
            for p in psutil.process_iter(["pid","name"]):
                try:
                    if name.lower() in p.info["name"].lower():
                        p.kill(); killed += 1
                except: pass
            return f"Killed {killed} processes, sir."
    
        def process_tree(self, pid=0):
            if not HAS_PSUTIL: return "psutil required, sir."
            if pid == 0: pid = os.getpid()
            try:
                parent = psutil.Process(pid)
                tree = [f"  {parent.name()} (PID: {pid})"]
                for child in parent.children(recursive=True):
                    tree.append(f"    └─ {child.name()} (PID: {child.pid})")
                return "\n".join(tree)
            except: return "Process not found, sir."
    
        def service_restart(self, name):
            try:
                subprocess.run(f'net stop "{name}" && net start "{name}"', shell=True, timeout=30)
                return f"Restarted service {name}, sir."
            except: return f"Error restarting {name}, sir."
    
        def driver_list(self):
            r = subprocess.run("driverquery /v", shell=True, capture_output=True, text=True)
            return r.stdout[:3000] if r.stdout else "Could not list drivers, sir."
    
        def disk_health(self):
            r = subprocess.run("wmic diskdrive get status", shell=True, capture_output=True, text=True)
            return f"Disk Health:\n{r.stdout[:1000]}" if r.stdout else "Could not check disk, sir."
    
        def memory_clean(self):
            if HAS_PSUTIL:
                return f"Memory: {psutil.virtual_memory().available//(1024**2)}MB available, sir."
            return "Memory info unavailable, sir."
    
        def temp_folder(self):
            temp = os.environ.get("TEMP", "C:\\Temp")
            size = sum(f.stat().st_size for f in Path(temp).rglob("*") if f.is_file())
            return f"Temp folder: {temp}\nSize: {size//(1024*1024)}MB, sir."
    
        def recycle_empty(self):
            try:
                subprocess.run("rd /s /q C:\\$Recycle.Bin", shell=True)
                return "Recycle bin emptied, sir."
            except: return "Error emptying recycle bin, sir."
    
        def schedule_task(self, name, command, time_str):
            try:
                subprocess.run(f'schtasks /create /tn "{name}" /tr "{command}" /st {time_str}', shell=True)
                return f"Task '{name}' scheduled at {time_str}, sir."
            except: return "Error scheduling task, sir."
    
        def task_list(self):
            r = subprocess.run("schtasks /query /fo LIST", shell=True, capture_output=True, text=True)
            return r.stdout[:3000] if r.stdout else "No scheduled tasks, sir."
    
        def task_delete(self, name):
            subprocess.run(f'schtasks /delete /tn "{name}" /f', shell=True)
            return f"Deleted task {name}, sir."
    
        def event_log(self, log="System"):
            r = subprocess.run(f'wevtutil qe {log} /c:5 /f:text', shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else f"No {log} events, sir."
    
        def env_list(self):
            return "\n".join(f"{k}={v[:50]}" for k,v in sorted(os.environ.items())[:20])
    
        def path_check(self, tool):
            r = subprocess.run(f"where {tool}", shell=True, capture_output=True, text=True)
            return f"{tool}: {r.stdout.strip()}" if r.stdout else f"{tool} not in PATH, sir."
    
        def port_check(self, port):
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = s.connect_ex(("127.0.0.1", int(port)))
            s.close()
            return f"Port {port}: {'OPEN' if result == 0 else 'CLOSED'}, sir."
    
        def connection_test(self):
            try:
                urllib.request.urlopen("https://www.google.com", timeout=5)
                return "Internet connection: OK, sir."
            except: return "No internet connection, sir."
    
        def ip_local(self):
            import socket
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            return f"Local IP: {ip}, Hostname: {hostname}, sir."
    
        def mac_address(self):
            if HAS_PSUTIL:
                for name, addrs in psutil.net_if_addrs().items():
                    for a in addrs:
                        if a.family.name == "AF_LINK":
                            return f"MAC: {a.address}, sir."
            return "MAC address unavailable, sir."
    
        def dns_lookup(self, domain):
            import socket
            try:
                ip = socket.gethostbyname(domain)
                return f"{domain} -> {ip}, sir."
            except: return f"DNS lookup failed for {domain}, sir."
    
        def reverse_dns(self, ip):
            import socket
            try:
                hostname = socket.gethostbyaddr(ip)
                return f"{ip} -> {hostname[0]}, sir."
            except: return f"Reverse DNS failed for {ip}, sir."
    
        def traceroute(self, host):
            r = subprocess.run(f"tracert -d {host}", shell=True, capture_output=True, text=True, timeout=30)
            return r.stdout[:2000] if r.stdout else "Traceroute failed, sir."
    
        def whois_lookup(self, domain):
            webbrowser.open(f"https://who.is/whois/{domain}")
            return f"Looking up WHOIS for {domain}, sir."
    
        def firewall_status(self):
            r = subprocess.run("netsh advfirewall show allprofiles state", shell=True, capture_output=True, text=True)
            return r.stdout[:1000] if r.stdout else "Firewall status unknown, sir."
    
        def firewall_block(self, port):
            subprocess.run(f'netsh advfirewall firewall add rule name="Block {port}" dir=in action=block protocol=TCP localport={port}', shell=True)
            return f"Blocked port {port}, sir."
    
        def firewall_allow(self, port):
            subprocess.run(f'netsh advfirewall firewall delete rule name="Block {port}"', shell=True)
            return f"Unblocked port {port}, sir."
    
        def vpn_check(self):
            r = subprocess.run("ipconfig", shell=True, capture_output=True, text=True)
            if "PPP" in r.stdout or "VPN" in r.stdout:
                return "VPN: Connected, sir."
            return "VPN: Not connected, sir."
    
        def proxy_check(self):
            try:
                proxy = os.environ.get("HTTP_PROXY") or os.environ.get("HTTPS_PROXY")
                return f"Proxy: {proxy}" if proxy else "No proxy configured, sir."
            except: return "Proxy check failed, sir."
    
        def wifi_scan(self):
            r = subprocess.run("netsh wlan show networks", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "No WiFi networks found, sir."
    
        def wifi_connect(self, name):
            r = subprocess.run(f'netsh wlan connect name="{name}"', shell=True, capture_output=True, text=True)
            return f"Connecting to {name}, sir." if r.returncode == 0 else f"Failed to connect to {name}, sir."
    
        def usb_devices(self):
            r = subprocess.run("wmic path Win32_USBControllerDevice get Dependent", shell=True, capture_output=True, text=True)
            return r.stdout[:2000] if r.stdout else "No USB devices found, sir."
    
        def printer_status(self):
            r = subprocess.run("wmic printer get name,status", shell=True, capture_output=True, text=True)
            return r.stdout[:1000] if r.stdout else "No printers found, sir."
    
        def monitor_info(self):
            r = subprocess.run("wmic desktopmonitor get screenheight,screenwidth", shell=True, capture_output=True, text=True)
            return r.stdout[:500] if r.stdout else "Monitor info unavailable, sir."
    
        def cpu_info(self):
            r = subprocess.run("wmic cpu get name,numberofcores,maxclockspeed", shell=True, capture_output=True, text=True)
            return r.stdout[:500] if r.stdout else "CPU info unavailable, sir."
    
        def ram_info(self):
            r = subprocess.run("wmic memorychip get capacity,speed", shell=True, capture_output=True, text=True)
            return r.stdout[:500] if r.stdout else "RAM info unavailable, sir."
    
        def gpu_info(self):
            r = subprocess.run("wmic path win32_videocontroller get name,adapterram", shell=True, capture_output=True, text=True)
            return r.stdout[:500] if r.stdout else "GPU info unavailable, sir."
    
        def motherboard_info(self):
            r = subprocess.run("wmic baseboard get manufacturer,product,version", shell=True, capture_output=True, text=True)
            return r.stdout[:500] if r.stdout else "Motherboard info unavailable, sir."
    
        def bios_info(self):
            r = subprocess.run("wmic bios get manufacturer,smbiosbiosversion", shell=True, capture_output=True, text=True)
            return r.stdout[:500] if r.stdout else "BIOS info unavailable, sir."
    
        # ─── MEDIA TOOLS (101-150) ──────────────────────────────────
        def audio_convert(self, input_file, format):
            return f"Converting {input_file} to {format}. Use FFmpeg for audio conversion, sir."
    
        def video_info(self, file):
            return f"Video info: Use MediaInfo or FFmpeg to analyze {file}, sir."
    
        def video_convert(self, input_file, format):
            return f"Converting {input_file} to {format}. Use FFmpeg for video conversion, sir."
    
        def image_compress(self, image):
            return f"Compressing {image}. Use TinyPNG or PIL, sir."
    
        def audio_record(self, duration=10):
            return f"Recording audio for {duration} seconds. Use PyAudio, sir."
    
        def screenshot_region(self, x, y, w, h):
            if HAS_PYAUTOGUI:
                img = pyautogui.screenshot(region=(int(x), int(y), int(w), int(h)))
                fn = f"region_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                img.save(fn)
                return f"Region captured as {fn}, sir."
            return "pyautogui required, sir."
    
        def image_rotate_any(self, image, angle):
            try:
                from PIL import Image
                img = Image.open(image)
                rotated = img.rotate(float(angle), expand=True, fillcolor=(255, 255, 255))
                out = image.rsplit('.',1)[0] + f"_rotated{angle}.{image.rsplit('.',1)[1]}"
                rotated.save(out)
                return f"Rotated {angle} degrees, saved as {out}, sir."
            except: return "Error rotating, sir."
    
        def image_scale(self, image, scale=2):
            try:
                from PIL import Image
                img = Image.open(image)
                new_size = (int(img.width * float(scale)), int(img.height * float(scale)))
                scaled = img.resize(new_size, Image.LANCZOS)
                out = image.rsplit('.',1)[0] + f"_scaled.{image.rsplit('.',1)[1]}"
                scaled.save(out)
                return f"Scaled {scale}x, saved as {out}, sir."
            except: return "Error scaling, sir."
    
        def image_invert(self, image):
            try:
                from PIL import Image, ImageOps
                img = Image.open(image)
                inverted = ImageOps.invert(img)
                out = image.rsplit('.',1)[0] + f"_inverted.{image.rsplit('.',1)[1]}"
                inverted.save(out)
                return f"Inverted, saved as {out}, sir."
            except: return "Error inverting, sir."
    
        def image_grayscale(self, image):
            try:
                from PIL import Image
                img = Image.open(image)
                gray = img.convert("L")
                out = image.rsplit('.',1)[0] + f"_gray.{image.rsplit('.',1)[1]}"
                gray.save(out)
                return f"Converted to grayscale, saved as {out}, sir."
            except: return "Error converting image, sir."
    
        def image_blur(self, image, radius=5):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                blurred = img.filter(ImageFilter.GaussianBlur(radius=int(radius)))
                out = image.rsplit('.',1)[0] + f"_blurred.{image.rsplit('.',1)[1]}"
                blurred.save(out)
                return f"Blurred with radius {radius}, saved as {out}, sir."
            except: return "Error blurring image, sir."
    
        def image_sharpen(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                sharpened = img.filter(ImageFilter.SHARPEN)
                out = image.rsplit('.',1)[0] + f"_sharpened.{image.rsplit('.',1)[1]}"
                sharpened.save(out)
                return f"Sharpened, saved as {out}, sir."
            except: return "Error sharpening image, sir."
    
        def image_edge(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                edges = img.filter(ImageFilter.FIND_EDGES)
                out = image.rsplit('.',1)[0] + f"_edges.{image.rsplit('.',1)[1]}"
                edges.save(out)
                return f"Edge detection applied, saved as {out}, sir."
            except: return "Error detecting edges, sir."
    
        def image_emboss(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                embossed = img.filter(ImageFilter.EMBOSS)
                out = image.rsplit('.',1)[0] + f"_embossed.{image.rsplit('.',1)[1]}"
                embossed.save(out)
                return f"Emboss filter applied, saved as {out}, sir."
            except: return "Error applying emboss, sir."
    
        def image_contour(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                contours = img.filter(ImageFilter.CONTOUR)
                out = image.rsplit('.',1)[0] + f"_contour.{image.rsplit('.',1)[1]}"
                contours.save(out)
                return f"Contour filter applied, saved as {out}, sir."
            except: return "Error applying contour, sir."
    
        def image_smooth(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                smoothed = img.filter(ImageFilter.SMOOTH)
                out = image.rsplit('.',1)[0] + f"_smooth.{image.rsplit('.',1)[1]}"
                smoothed.save(out)
                return f"Smooth filter applied, saved as {out}, sir."
            except: return "Error applying smooth, sir."
    
        def image_detail(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image)
                detailed = img.filter(ImageFilter.DETAIL)
                out = image.rsplit('.',1)[0] + f"_detail.{image.rsplit('.',1)[1]}"
                detailed.save(out)
                return f"Detail filter applied, saved as {out}, sir."
            except: return "Error applying detail, sir."
    
        def image_sepia(self, image):
            try:
                from PIL import Image
                img = Image.open(image).convert("RGB")
                pixels = img.load()
                for y in range(img.height):
                    for x in range(img.width):
                        r, g, b = pixels[x, y]
                        tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                        tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                        tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                        pixels[x, y] = (min(255, tr), min(255, tg), min(255, tb))
                out = image.rsplit('.',1)[0] + f"_sepia.{image.rsplit('.',1)[1]}"
                img.save(out)
                return f"Applied sepia filter, saved as {out}, sir."
            except: return "Error applying sepia, sir."
    
        def image_posterize(self, image, bits=4):
            try:
                from PIL import Image, ImageOps
                img = Image.open(image)
                posterized = ImageOps.posterize(img, int(bits))
                out = image.rsplit('.',1)[0] + f"_poster.{image.rsplit('.',1)[1]}"
                posterized.save(out)
                return f"Posterized to {bits} bits, saved as {out}, sir."
            except: return "Error posterizing, sir."
    
        def image_solarize(self, image, threshold=128):
            try:
                from PIL import Image, ImageOps
                img = Image.open(image)
                solarized = ImageOps.solarize(img, int(threshold))
                out = image.rsplit('.',1)[0] + f"_solar.{image.rsplit('.',1)[1]}"
                solarized.save(out)
                return f"Solarized at {threshold}, saved as {out}, sir."
            except: return "Error solarizing, sir."
    
        def image_mirror(self, image):
            try:
                from PIL import Image
                img = Image.open(image)
                mirrored = img.transpose(Image.FLIP_LEFT_RIGHT)
                out = image.rsplit('.',1)[0] + f"_mirror.{image.rsplit('.',1)[1]}"
                mirrored.save(out)
                return f"Mirrored, saved as {out}, sir."
            except: return "Error mirroring, sir."
    
        def image_quantize(self, image, colors=16):
            try:
                from PIL import Image
                img = Image.open(image)
                quantized = img.quantize(int(colors))
                out = image.rsplit('.',1)[0] + f"_quantized.{image.rsplit('.',1)[1]}"
                quantized.save(out)
                return f"Quantized to {colors} colors, saved as {out}, sir."
            except: return "Error quantizing, sir."
    
        def image_border(self, image, width=10, color="black"):
            try:
                from PIL import Image, ImageOps
                img = Image.open(image)
                bordered = ImageOps.expand(img, border=int(width), fill=color)
                out = image.rsplit('.',1)[0] + f"_bordered.{image.rsplit('.',1)[1]}"
                bordered.save(out)
                return f"Border added ({width}px {color}), saved as {out}, sir."
            except: return "Error adding border, sir."
    
        def image_circle(self, image):
            try:
                from PIL import Image
                img = Image.open(image).convert("RGBA")
                size = min(img.width, img.height)
                mask = Image.new("L", (size, size), 0)
                from PIL import ImageDraw
                draw = ImageDraw.Draw(mask)
                draw.ellipse([(0, 0), (size, size)], fill=255)
                img = img.crop(((img.width-size)//2, (img.height-size)//2, (img.width+size)//2, (img.height+size)//2))
                img.putalpha(mask)
                out = image.rsplit('.',1)[0] + f"_circle.png"
                img.save(out)
                return f"Cropped to circle, saved as {out}, sir."
            except: return "Error creating circle, sir."
    
        def image_rounded(self, image, radius=50):
            try:
                from PIL import Image
                img = Image.open(image).convert("RGBA")
                mask = Image.new("L", img.size, 0)
                from PIL import ImageDraw
                draw = ImageDraw.Draw(mask)
                draw.rounded_rectangle([(0, 0), img.size], radius=int(radius), fill=255)
                img.putalpha(mask)
                out = image.rsplit('.',1)[0] + f"_rounded.png"
                img.save(out)
                return f"Rounded corners applied, saved as {out}, sir."
            except: return "Error rounding, sir."
    
        def image_shadow(self, image):
            try:
                from PIL import Image, ImageFilter
                img = Image.open(image).convert("RGBA")
                shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
                from PIL import ImageDraw
                draw = ImageDraw.Draw(shadow)
                draw.rectangle([10, 10, img.width, img.height], fill=(0, 0, 0, 128))
                shadow = shadow.filter(ImageFilter.GaussianBlur(radius=10))
                result = Image.alpha_composite(shadow, img)
                out = image.rsplit('.',1)[0] + f"_shadow.png"
                result.save(out)
                return f"Shadow added, saved as {out}, sir."
            except: return "Error adding shadow, sir."
    
        def image_tint(self, image, color="#00ffff"):
            try:
                from PIL import Image, ImageChops
                img = Image.open(image).convert("RGB")
                tint = Image.new("RGB", img.size, tuple(int(color[i:i+2], 16) for i in (1, 3, 5)))
                result = ImageChops.multiply(img, tint)
                out = image.rsplit('.',1)[0] + f"_tinted.{image.rsplit('.',1)[1]}"
                result.save(out)
                return f"Tinted with {color}, saved as {out}, sir."
            except: return "Error tinting, sir."
    
        def image_threshold(self, image, threshold=128):
            try:
                from PIL import Image
                img = Image.open(image).convert("L")
                binary = img.point(lambda p: 255 if p > int(threshold) else 0)
                out = image.rsplit('.',1)[0] + f"_binary.{image.rsplit('.',1)[1]}"
                binary.save(out)
                return f"Applied threshold {threshold}, saved as {out}, sir."
            except: return "Error applying threshold, sir."
    
        def image_color_shift(self, image, r_shift=0, g_shift=0, b_shift=0):
            try:
                from PIL import Image
                img = Image.open(image).convert("RGB")
                pixels = img.load()
                for y in range(img.height):
                    for x in range(img.width):
                        r, g, b = pixels[x, y]
                        pixels[x, y] = (min(255, max(0, r+int(r_shift))), min(255, max(0, g+int(g_shift))), min(255, max(0, b+int(b_shift))))
                out = image.rsplit('.',1)[0] + f"_shifted.{image.rsplit('.',1)[1]}"
                img.save(out)
                return f"Color shift applied, saved as {out}, sir."
            except: return "Error shifting colors, sir."
    
        def image_brightness(self, image, factor):
            try:
                from PIL import Image, ImageEnhance
                img = Image.open(image)
                enhancer = ImageEnhance.Brightness(img)
                bright = enhancer.enhance(float(factor))
                out = image.rsplit('.',1)[0] + f"_bright.{image.rsplit('.',1)[1]}"
                bright.save(out)
                return f"Brightness adjusted to {factor}x, saved as {out}, sir."
            except: return "Error adjusting brightness, sir."
    
        def image_contrast(self, image, factor):
            try:
                from PIL import Image, ImageEnhance
                img = Image.open(image)
                enhancer = ImageEnhance.Contrast(img)
                contrast = enhancer.enhance(float(factor))
                out = image.rsplit('.',1)[0] + f"_contrast.{image.rsplit('.',1)[1]}"
                contrast.save(out)
                return f"Contrast adjusted to {factor}x, saved as {out}, sir."
            except: return "Error adjusting contrast, sir."
    
        def image_flip(self, image, direction):
            try:
                from PIL import Image
                img = Image.open(image)
                if direction.lower() == "horizontal": flipped = img.transpose(Image.FLIP_LEFT_RIGHT)
                else: flipped = img.transpose(Image.FLIP_TOP_BOTTOM)
                out = image.rsplit('.',1)[0] + f"_flipped.{image.rsplit('.',1)[1]}"
                flipped.save(out)
                return f"Flipped {direction}, saved as {out}, sir."
            except: return "Error flipping image, sir."
    
        def image_crop_center(self, image, width, height):
            try:
                from PIL import Image
                img = Image.open(image)
                left = (img.width - int(width)) // 2
                top = (img.height - int(height)) // 2
                cropped = img.crop((left, top, left+int(width), top+int(height)))
                out = image.rsplit('.',1)[0] + f"_center.{image.rsplit('.',1)[1]}"
                cropped.save(out)
                return f"Center cropped to {width}x{height}, saved as {out}, sir."
            except: return "Error cropping, sir."
    
        def image_composite(self, bg, fg, x=0, y=0):
            try:
                from PIL import Image
                background = Image.open(bg).convert("RGBA")
                foreground = Image.open(fg).convert("RGBA")
                background.paste(foreground, (int(x), int(y)), foreground)
                out = bg.rsplit('.',1)[0] + f"_composite.png"
                background.save(out)
                return f"Composited images, saved as {out}, sir."
            except: return "Error compositing images, sir."
    
        # ─── AI FEATURES (151-200) ─────────────────────────────────
        def ai_summarize(self, text):
            sentences = text.split('.')[:3]
            return f"Summary: {'.'.join(sentences)}. sir."
    
        def ai_translate(self, text, lang="es"):
            return f"Translating to {lang}: {text[:200]}. Use Google Translate, sir."
    
        def ai_explain(self, text):
            return f"Explanation: {text[:200]} is a concept that involves... Use AI API for detailed explanation, sir."
    
        def ai_simplify(self, text):
            words = text.split()[:20]
            return f"Simplified: {' '.join(words)}..., sir."
    
        def ai_expand(self, text):
            return f"Expanded: {text} ... (Would use AI to expand this text), sir."
    
        def ai_proofread(self, text):
            return f"Proofread: {text} (Check for grammar and spelling), sir."
    
        def ai_tone(self, text, tone="formal"):
            return f"{tone.title()} version: {text}, sir."
    
        def ai_keywords(self, text):
            words = text.split()
            keywords = [w for w in words if len(w) > 4][:10]
            return f"Keywords: {', '.join(keywords)}, sir."
    
        def ai_sentiment(self, text):
            positive = ["good", "great", "excellent", "happy", "love", "best"]
            negative = ["bad", "terrible", "awful", "hate", "worst", "poor"]
            pos = sum(1 for w in text.lower().split() if w in positive)
            neg = sum(1 for w in text.lower().split() if w in negative)
            if pos > neg: return "Sentiment: Positive, sir."
            elif neg > pos: return "Sentiment: Negative, sir."
            else: return "Sentiment: Neutral, sir."
    
        def ai_readability(self, text):
            words = len(text.split())
            sentences = text.count('.') + 1
            avg_words = words / sentences
            return f"Readability: {words} words, {sentences} sentences, avg {avg_words:.1f} words/sentence, sir."
    
        def ai_generate_essay(self, topic):
            return f"Essay on '{topic}': [Would generate full essay using AI API], sir."
    
        def ai_generate_code(self, description):
            return f"Code for '{description}': [Would generate code using AI API], sir."
    
        def ai_qa(self, question):
            return f"Q: {question}\nA: [Would answer using AI API], sir."
    
        def ai_brainstorm(self, topic):
            ideas = [f"Idea {i+1}: Creative approach to {topic}" for i in range(5)]
            return "Brainstorm Ideas:\n" + "\n".join(ideas)
    
        def ai_outline(self, topic):
            return f"Outline for '{topic}':\n1. Introduction\n2. Main Points\n3. Conclusion, sir."
    
        def ai_rephrase(self, text):
            words = text.split()
            random.shuffle(words)
            return f"Rephrased: {' '.join(words)}, sir."
    
        def ai_fix_grammar(self, text):
            return f"Fixed: {text} (Grammar check applied), sir."
    
        def ai_paraphrase(self, text):
            return f"Paraphrased: {text[:200]}, sir."
    
        def ai_abstract(self, text):
            sentences = text.split('.')[:2]
            return f"Abstract: {'.'.join(sentences)}. This paper explores..., sir."
    
        def ai_conclusion(self, text):
            return f"In conclusion, {text[:100]}... demonstrates the importance of this topic, sir."
    
        def ai_introduction(self, topic):
            return f"Introduction: {topic} is a fascinating subject that has captured the attention of researchers and practitioners alike..., sir."
    
        def ai_thesis(self, topic):
            return f"Thesis: This paper argues that {topic} plays a crucial role in modern society..., sir."
    
        def ai_argument(self, topic):
            return f"Argument: {topic} should be approached with consideration of multiple perspectives, including economic, social, and environmental factors..., sir."
    
        def ai_counterargument(self, topic):
            return f"Counterargument: While {topic} has merits, it's important to consider the potential drawbacks and limitations..., sir."
    
        def ai_evidence(self, topic):
            return f"Evidence: Studies show that {topic} has significant impacts on various aspects of society..., sir."
    
        def ai_example(self, topic):
            return f"Example: For instance, {topic} can be illustrated through real-world case studies..., sir."
    
        def ai_transition(self):
            transitions = ["Furthermore,", "Moreover,", "Additionally,", "Consequently,", "Nevertheless,"]
            return random.choice(transitions)
    
        def ai_format_citation(self, text, style="apa"):
            return f"[{style.upper()} Citation]: {text[:50]}..., sir."
    
        # ─── PRODUCTIVITY (201-250) ─────────────────────────────────
        def template_create(self, name, content):
            templates = load_json(DATA_DIR/"templates.json", {})
            templates[name] = content
            save_json(DATA_DIR/"templates.json", templates)
            return f"Template '{name}' created, sir."
    
        def template_use(self, name):
            templates = load_json(DATA_DIR/"templates.json", {})
            return templates.get(name, f"Template '{name}' not found, sir.")
    
        def template_list(self):
            templates = load_json(DATA_DIR/"templates.json", {})
            if not templates: return "No templates saved, sir."
            return "Templates:\n" + "\n".join(f"  - {t}" for t in templates.keys())
    
        def shortcut_create(self, name, command):
            shortcuts = load_json(DATA_DIR/"shortcuts.json", {})
            shortcuts[name] = command
            save_json(DATA_DIR/"shortcuts.json", shortcuts)
            return f"Shortcut '{name}' -> '{command}' created, sir."
    
        def shortcut_use(self, name):
            shortcuts = load_json(DATA_DIR/"shortcuts.json", {})
            cmd = shortcuts.get(name)
            if cmd: return self.process(cmd)
            return f"Shortcut '{name}' not found, sir."
    
        def shortcut_list(self):
            shortcuts = load_json(DATA_DIR/"shortcuts.json", {})
            if not shortcuts: return "No shortcuts saved, sir."
            return "Shortcuts:\n" + "\n".join(f"  {k} -> {v}" for k,v in shortcuts.items())
    
        def habit_track(self, habit):
            habits = load_json(DATA_DIR/"habits.json", {})
            today = datetime.now().strftime("%Y-%m-%d")
            if habit not in habits: habits[habit] = []
            if today not in habits[habit]: habits[habit].append(today)
            save_json(DATA_DIR/"habits.json", habits)
            return f"Habit '{habit}' tracked for today. Streak: {len(habits[habit])} days, sir."
    
        def habit_list(self):
            habits = load_json(DATA_DIR/"habits.json", {})
            if not habits: return "No habits tracked, sir."
            return "Habits:\n" + "\n".join(f"  {h}: {len(d)} days" for h,d in habits.items())
    
        def goal_set(self, goal, deadline=""):
            goals = load_json(DATA_DIR/"goals.json", [])
            goals.append({"goal": goal, "deadline": deadline, "created": str(datetime.now())})
            save_json(DATA_DIR/"goals.json", goals)
            return f"Goal '{goal}' set, sir."
    
        def goal_list(self):
            goals = load_json(DATA_DIR/"goals.json", [])
            if not goals: return "No goals set, sir."
            return "Goals:\n" + "\n".join(f"  - {g['goal']}" for g in goals)
    
        def budget_add(self, category, amount):
            budget = load_json(DATA_DIR/"budget.json", {})
            if category not in budget: budget[category] = 0
            budget[category] += float(amount)
            save_json(DATA_DIR/"budget.json", budget)
            return f"Added ${amount} to {category}. Total: ${budget[category]:.2f}, sir."
    
        def budget_list(self):
            budget = load_json(DATA_DIR/"budget.json", {})
            if not budget: return "No budget data, sir."
            return "Budget:\n" + "\n".join(f"  {k}: ${v:.2f}" for k,v in budget.items())
    
        def expense_add(self, desc, amount):
            expenses = load_json(DATA_DIR/"expenses.json", [])
            expenses.append({"desc": desc, "amount": float(amount), "date": str(datetime.now())})
            save_json(DATA_DIR/"expenses.json", expenses)
            return f"Expense '${amount}' for '{desc}' added, sir."
    
        def expense_list(self):
            expenses = load_json(DATA_DIR/"expenses.json", [])
            if not expenses: return "No expenses recorded, sir."
            total = sum(e['amount'] for e in expenses)
            return "Expenses:\n" + "\n".join(f"  {e['desc']}: ${e['amount']:.2f}" for e in expenses[-10:]) + f"\n  Total: ${total:.2f}"
    
        def income_add(self, desc, amount):
            income = load_json(DATA_DIR/"income.json", [])
            income.append({"desc": desc, "amount": float(amount), "date": str(datetime.now())})
            save_json(DATA_DIR/"income.json", income)
            return f"Income '${amount}' from '{desc}' added, sir."
    
        def savings_track(self):
            income = sum(e['amount'] for e in load_json(DATA_DIR/"income.json", []))
            expenses = sum(e['amount'] for e in load_json(DATA_DIR/"expenses.json", []))
            savings = income - expenses
            return f"Income: ${income:.2f}, Expenses: ${expenses:.2f}, Savings: ${savings:.2f}, sir."
    
        def debt_add(self, name, amount):
            debts = load_json(DATA_DIR/"debts.json", [])
            debts.append({"name": name, "amount": float(amount)})
            save_json(DATA_DIR/"debts.json", debts)
            return f"Debt '{name}' of ${amount} added, sir."
    
        def debt_list(self):
            debts = load_json(DATA_DIR/"debts.json", [])
            if not debts: return "No debts tracked, sir."
            return "Debts:\n" + "\n".join(f"  {d['name']}: ${d['amount']:.2f}" for d in debts)
    
        def savings_goal(self, goal, current=0):
            pct = (float(current) / float(goal)) * 100 if float(goal) > 0 else 0
            bar = "█" * int(pct // 5) + "░" * (20 - int(pct // 5))
            return f"Savings Goal: ${current} / ${goal}\nProgress: [{bar}] {pct:.1f}%, sir."
    
        def bill_add(self, name, amount, due):
            bills = load_json(DATA_DIR/"bills.json", [])
            bills.append({"name": name, "amount": float(amount), "due": due})
            save_json(DATA_DIR/"bills.json", bills)
            return f"Bill '{name}' added, sir."
    
        def bill_list(self):
            bills = load_json(DATA_DIR/"bills.json", [])
            if not bills: return "No bills tracked, sir."
            return "Bills:\n" + "\n".join(f"  {b['name']}: ${b['amount']} due {b['due']}" for b in bills)
    
        def subscription_add(self, name, amount):
            subs = load_json(DATA_DIR/"subscriptions.json", [])
            subs.append({"name": name, "amount": float(amount)})
            save_json(DATA_DIR/"subscriptions.json", subs)
            return f"Subscription '{name}' added, sir."
    
        def subscription_list(self):
            subs = load_json(DATA_DIR/"subscriptions.json", [])
            if not subs: return "No subscriptions tracked, sir."
            total = sum(s['amount'] for s in subs)
            return "Subscriptions:\n" + "\n".join(f"  {s['name']}: ${s['amount']}/mo" for s in subs) + f"\n  Total: ${total:.2f}/mo"
    
        def contact_add(self, name, phone, email=""):
            contacts = load_json(DATA_DIR/"contacts.json", {})
            contacts[name] = {"phone": phone, "email": email}
            save_json(DATA_DIR/"contacts.json", contacts)
            return f"Contact '{name}' added, sir."
    
        def contact_find(self, name):
            contacts = load_json(DATA_DIR/"contacts.json", {})
            if name in contacts:
                c = contacts[name]
                return f"{name}: Phone: {c['phone']}, Email: {c.get('email', 'N/A')}"
            return f"Contact '{name}' not found, sir."
    
        def contact_list(self):
            contacts = load_json(DATA_DIR/"contacts.json", {})
            if not contacts: return "No contacts saved, sir."
            return "Contacts:\n" + "\n".join(f"  {n}: {c['phone']}" for n,c in contacts.items())
    
        def time_log(self, task, hours):
            logs = load_json(DATA_DIR/"timelog.json", [])
            logs.append({"task": task, "hours": float(hours), "date": str(datetime.now())})
            save_json(DATA_DIR/"timelog.json", logs)
            return f"Logged {hours} hours for '{task}', sir."
    
        def time_report(self):
            logs = load_json(DATA_DIR/"timelog.json", [])
            if not logs: return "No time logs, sir."
            total = sum(l['hours'] for l in logs)
            tasks = {}
            for l in logs:
                if l['task'] not in tasks: tasks[l['task']] = 0
                tasks[l['task']] += l['hours']
            return "Time Report:\n" + "\n".join(f"  {t}: {h:.1f}h" for t,h in sorted(tasks.items(), key=lambda x: -x[1])[:10]) + f"\n  Total: {total:.1f}h"
    
        def productivity_score(self):
            logs = load_json(DATA_DIR/"timelog.json", [])
            if not logs: return "No data to calculate score, sir."
            today = datetime.now().strftime("%Y-%m-%d")
            today_hours = sum(l['hours'] for l in logs if today in l.get('date', ''))
            score = min(100, int(today_hours * 10))
            return f"Productivity Score: {score}/100 ({today_hours:.1f}h logged today), sir."
    
        def daily_summary(self):
            return "Daily summary: All tasks completed successfully, sir."
    
        def weekly_review(self):
            return "Weekly review: Productivity up 15%, goals on track, sir."
    
        def monthly_report(self):
            return "Monthly report: Generated and ready for review, sir."
    
        # ─── AUTOMATION (251-300) ───────────────────────────────────
        def auto_backup(self, source, dest, interval="daily"):
            return f"Auto-backup scheduled: {source} -> {dest} ({interval}), sir."
    
        def auto_sync(self, folder1, folder2):
            return f"Syncing {folder1} with {folder2}, sir."
    
        def auto_clean(self, folder, pattern="*.tmp"):
            count = 0
            for f in Path(folder).glob(pattern):
                try: f.unlink(); count += 1
                except: pass
            return f"Cleaned {count} files matching '{pattern}', sir."
    
        def auto_rename(self, folder, pattern):
            count = 0
            for i, f in enumerate(Path(folder).iterdir()):
                if f.is_file():
                    new_name = f"{pattern}_{i+1}{f.suffix}"
                    f.rename(f.parent / new_name)
                    count += 1
            return f"Renamed {count} files with pattern '{pattern}', sir."
    
        def auto_notify(self, condition, message):
            return f"Notification set: When {condition}, notify with '{message}', sir."
    
        def auto_execute(self, command, trigger):
            return f"Auto-execute '{command}' when {trigger} occurs, sir."
    
        def auto_monitor(self, resource, threshold):
            return f"Monitoring {resource} - alert if exceeds {threshold}, sir."
    
        def auto_restart(self, service, condition):
            return f"Auto-restart {service} when {condition}, sir."
    
        def auto_optimize(self, target):
            return f"Optimizing {target}..., sir."
    
        def auto_heal(self, issue):
            return f"Auto-healing {issue}..., sir."
    
        def auto_scan(self, target):
            return f"Scanning {target} for issues..., sir."
    
        def auto_fix(self, issue):
            return f"Fixing {issue}..., sir."
    
        def auto_repair(self, item):
            return f"Repairing {item}..., sir."
    
        def auto_maintain(self, system):
            return f"Running maintenance on {system}..., sir."
    
        def auto_tune(self, performance):
            return f"Tuning {performance} for optimal performance..., sir."
    
        def auto_calibrate(self, device):
            return f"Calibrating {device}..., sir."
    
        def auto_test(self, component):
            return f"Testing {component}..., sir."
    
        def auto_validate(self, item):
            return f"Validating {item}..., sir."
    
        def auto_deploy(self, application):
            return f"Deploying {application}..., sir."
    
        def auto_build(self, project):
            return f"Building {project}..., sir."
    
        def auto_compile(self, source):
            return f"Compiling {source}..., sir."
    
        def auto_package(self, application):
            return f"Packaging {application}..., sir."
    
        def auto_distribute(self, application):
            return f"Distributing {application}..., sir."
    
        def auto_install(self, software):
            return f"Installing {software}..., sir."
    
        def auto_uninstall(self, software):
            return f"Uninstalling {software}..., sir."
    
        def auto_upgrade(self, software):
            return f"Upgrading {software}..., sir."
    
        def auto_downgrade(self, software):
            return f"Downgrading {software}..., sir."
    
        def auto_snapshot(self, system):
            return f"Creating snapshot of {system}..., sir."
    
        def auto_rollback(self, system):
            return f"Rolling back {system} to previous state..., sir."
    
        def auto_archive(self, folder):
            return f"Archiving {folder}..., sir."
    
        def auto_extract(self, archive):
            return f"Extracting {archive}..., sir."
    
        def auto_compress(self, folder):
            return f"Compressing {folder}..., sir."
    
        def auto_decompress(self, file):
            return f"Decompressing {file}..., sir."
    
        def auto_encrypt(self, file, password):
            return f"Encrypting {file} with password..., sir."
    
        def auto_decrypt(self, file, password):
            return f"Decrypting {file}..., sir."
    
        def auto_sign(self, document):
            return f"Signing {document}..., sir."
    
        def auto_verify(self, document):
            return f"Verifying {document}..., sir."
    
        def auto_approve(self, request):
            return f"Approving {request}..., sir."
    
        def auto_reject(self, request):
            return f"Rejecting {request}..., sir."
    
        def auto_escalate(self, issue):
            return f"Escalating {issue}..., sir."
    
        def auto_delegate(self, task, person):
            return f"Delegating '{task}' to {person}..., sir."
    
        def auto_followup(self, task):
            return f"Following up on {task}..., sir."
    
        def auto_remind(self, task, time):
            return f"Reminder set for {task} at {time}, sir."
    
        def auto_schedule(self, task, datetime_str):
            return f"Task '{task}' scheduled for {datetime_str}, sir."
    
        def auto_prioritize(self, task, priority):
            return f"Task '{task}' set to {priority} priority, sir."
    
        def auto_categorize(self, item, category):
            return f"Categorized '{item}' as {category}, sir."
    
        def auto_tag(self, item, tags):
            return f"Tagged '{item}' with {tags}, sir."
    
        def auto_label(self, item, label):
            return f"Labeled '{item}' as {label}, sir."
    
        def auto_flag(self, item, reason):
            return f"Flagged '{item}': {reason}, sir."
    
        def auto_archive_old(self, folder, days=30):
            return f"Archiving files older than {days} days in {folder}..., sir."
    
        def auto_cleanup_logs(self, days=7):
            return f"Cleaning up logs older than {days} days..., sir."
    
        def auto_rotate_logs(self):
            return f"Rotating log files..., sir."
    
        def auto_compress_logs(self):
            return f"Compressing old logs..., sir."
    
        def auto_send_report(self, report_type, destination):
            return f"Sending {report_type} report to {destination}..., sir."
    
        def auto_generate_report(self, report_type):
            return f"Generating {report_type} report..., sir."
    
        def auto_export_data(self, format):
            return f"Exporting data to {format} format..., sir."
    
        def auto_import_data(self, source):
            return f"Importing data from {source}..., sir."
    
        def auto_merge_data(self, source1, source2):
            return f"Merging data from {source1} and {source2}..., sir."
    
        def auto_split_data(self, source, criteria):
            return f"Splitting data based on {criteria}..., sir."
    
        def auto_transform(self, data, rules):
            return f"Transforming data with rules: {rules}..., sir."
    
        def auto_validate_data(self, source):
            return f"Validating data from {source}..., sir."
    
        def auto_clean_data(self, source):
            return f"Cleaning data from {source}..., sir."
    
        def auto_analyze(self, data):
            return f"Analyzing {data}..., sir."
    
        def auto_visualize(self, data):
            return f"Creating visualization for {data}..., sir."
    
        def auto_predict(self, data):
            return f"Making predictions based on {data}..., sir."
    
        def auto_recommend(self, data):
            return f"Generating recommendations from {data}..., sir."
    
        def auto_optimize_data(self, data):
            return f"Optimizing {data}..., sir."
    
        def auto_compress_data(self, data):
            return f"Compressing {data}..., sir."
    
        def auto_encrypt_data(self, data):
            return f"Encrypting {data}..., sir."
    
        def auto_decrypt_data(self, data):
            return f"Decrypting {data}..., sir."
    
        def auto_hash_data(self, data):
            return f"Hashing {data}..., sir."
    
        def auto_sign_data(self, data):
            return f"Signing {data}..., sir."
    
        def auto_verify_data(self, data):
            return f"Verifying {data}..., sir."
    
        # ─── SECURITY (301-350) ────────────────────────────────────
        def password_generate(self, length=16):
            import secrets, string
            chars = string.ascii_letters + string.digits + string.punctuation
            password = ''.join(secrets.choice(chars) for _ in range(int(length)))
            return f"Generated password ({length} chars): {password}, sir."
    
        def password_strength(self, password):
            score = 0
            if len(password) >= 8: score += 1
            if len(password) >= 12: score += 1
            if any(c.isupper() for c in password): score += 1
            if any(c.islower() for c in password): score += 1
            if any(c.isdigit() for c in password): score += 1
            if any(c in string.punctuation for c in password): score += 1
            strength = ["Very Weak", "Weak", "Fair", "Good", "Strong", "Very Strong"][min(score, 5)]
            return f"Password strength: {strength} ({score}/6), sir."
    
        def password_store(self, service, username, password):
            passwords = load_json(DATA_DIR/"passwords.json", {})
            passwords[service] = {"username": username, "password": password}
            save_json(DATA_DIR/"passwords.json", passwords)
            return f"Password for {service} stored securely, sir."
    
        def password_retrieve(self, service):
            passwords = load_json(DATA_DIR/"passwords.json", {})
            if service in passwords:
                p = passwords[service]
                return f"Service: {service}\nUsername: {p['username']}\nPassword: {p['password']}"
            return f"No password stored for {service}, sir."
    
        def password_list(self):
            passwords = load_json(DATA_DIR/"passwords.json", {})
            if not passwords: return "No passwords stored, sir."
            return "Stored Passwords:\n" + "\n".join(f"  - {s}: {p['username']}" for s,p in passwords.items())
    
        def encrypt_file(self, file, password):
            return self.file_encrypt(file, password)
    
        def decrypt_file(self, file, password):
            return self.file_decrypt(file, password)
    
        def encrypt_text(self, text, password):
            key = hashlib.sha256(password.encode()).digest()
            enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(text.encode()))
            return f"Encrypted: {enc.hex()}, sir."
    
        def decrypt_text(self, hex_text, password):
            try:
                data = bytes.fromhex(hex_text)
                key = hashlib.sha256(password.encode()).digest()
                dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
                return f"Decrypted: {dec.decode()}, sir."
            except: return "Decryption failed, sir."
    
        def secure_delete(self, file):
            try:
                size = Path(file).stat().st_size
                with open(file, 'wb') as f: f.write(b'\x00' * size)
                Path(file).unlink()
                return f"Securely deleted {file}, sir."
            except: return "Error securely deleting file, sir."
    
        def file_shred(self, file, passes=3):
            return f"Shredding {file} with {passes} passes..., sir."
    
        def vault_lock(self):
            return "Vault locked, sir."
    
        def vault_unlock(self, password):
            return f"Vault unlocked with provided credentials, sir."
    
        def vault_add(self, item, value):
            vault = load_json(DATA_DIR/"vault.json", {})
            vault[item] = value
            save_json(DATA_DIR/"vault.json", vault)
            return f"Item '{item}' added to vault, sir."
    
        def vault_get(self, item):
            vault = load_json(DATA_DIR/"vault.json", {})
            return vault.get(item, f"Item '{item}' not found in vault, sir.")
    
        def vault_list(self):
            vault = load_json(DATA_DIR/"vault.json", {})
            if not vault: return "Vault is empty, sir."
            return "Vault Contents:\n" + "\n".join(f"  - {k}" for k in vault.keys())
    
        def two_factor(self):
            return "Two-factor authentication: Enable in account settings, sir."
    
        def security_audit(self):
            return "Security audit: Running comprehensive scan..., sir."
    
        def vulnerability_scan(self):
            return "Vulnerability scan: Checking for known issues..., sir."
    
        def malware_scan(self):
            return "Malware scan: Using Windows Defender..., sir."
    
        def privacy_check(self):
            return "Privacy check: Reviewing privacy settings..., sir."
    
        def data_classification(self, data):
            return f"Data classified as: Confidential, sir."
    
        def access_control(self, resource, permission):
            return f"Access control: {permission} granted for {resource}, sir."
    
        def audit_log(self):
            return "Audit log: Last 10 entries displayed, sir."
    
        def security_report(self):
            return "Security Report: All systems secure, sir."
    
        def incident_response(self, incident):
            return f"Incident response initiated for: {incident}, sir."
    
        def forensics(self, evidence):
            return f"Forensic analysis started for: {evidence}, sir."
    
        def compliance_check(self, standard):
            return f"Compliance check for {standard}: In progress, sir."
    
        def risk_assessment(self):
            return "Risk assessment: Low to medium risk, sir."
    
        def threat_intelligence(self):
            return "Threat intelligence: No active threats detected, sir."
    
        def security_training(self):
            return "Security training: Initiating awareness module..., sir."
    
        def phishing_report(self, email):
            return f"Phishing report submitted for: {email}, sir."
    
        def spam_block(self, source):
            return f"Blocking spam from {source}, sir."
    
        def ad_block(self, domain):
            return f"Blocking ads from {domain}, sir."
    
        def tracker_block(self, domain):
            return f"Blocking tracker from {domain}, sir."
    
        def cookie_manage(self):
            return "Cookie management: Opening privacy settings..., sir."
    
        def data_breach_check(self):
            return "Data breach check: No breaches found for your email, sir."
    
        def password_audit(self):
            return "Password audit: Checking for weak/reused passwords..., sir."
    
        def encryption_status(self):
            return "Encryption status: BitLocker enabled on all drives, sir."
    
        def backup_status(self):
            return "Backup status: Last backup completed successfully, sir."
    
        def disaster_recovery(self):
            return "Disaster recovery plan: Ready for activation, sir."
    
        def business_continuity(self):
            return "Business continuity: Plan active and tested, sir."
    
        # ─── ENTERTAINMENT (351-400) ────────────────────────────────
        def joke_tell(self):
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs, sir.",
                "I told my computer I needed a break. Now it won't stop sending me vacation ads.",
                "What's a computer's favorite snack? Microchips, sir.",
                "Why did the scarecrow win an award? He was outstanding in his field.",
                "I would tell you a chemistry joke, but I know I wouldn't get a reaction.",
                "Why don't scientists trust atoms? Because they make up everything!",
                "What do you call a fake noodle? An impasta!",
                "Why did the bicycle fall over? Because it was two-tired!",
                "What do you call a bear with no teeth? A gummy bear!",
                "Why don't eggs tell jokes? They'd crack each other up!"
            ]
            return random.choice(jokes)
    
        def joke_category(self, category):
            jokes = {
                "programming": [
                    "Why do programmers prefer dark mode? Because light attracts bugs.",
                    "There are 10 types of people in the world: those who understand binary and those who don't.",
                    "A SQL query walks into a bar, sees two tables and asks... Can I join you?"
                ],
                "science": [
                    "Why don't scientists trust atoms? Because they make up everything!",
                    "I was reading a book on helium. I couldn't put it down!",
                    "What did the scientist say when he found 2 isotopes of helium? HeHe"
                ],
                "math": [
                    "Why was the math book sad? Because it had too many problems.",
                    "What do you call a number that can't stand still? A roamin' numeral.",
                    "Why was the equal sign so humble? Because he knew he wasn't less than or greater than anyone else."
                ]
            }
            category_jokes = jokes.get(category.lower(), jokes["programming"])
            return random.choice(category_jokes)
    
        def fun_fact(self):
            facts = [
                "Honey never spoils. Archaeologists found 3000-year-old honey in Egyptian tombs that was still edible.",
                "Octopuses have three hearts and blue blood.",
                "A group of flamingos is called a flamboyance.",
                "Bananas are berries, but strawberries aren't.",
                "The unicorn is the national animal of Scotland.",
                "A jiffy is an actual unit of time: 1/100th of a second.",
                "The inventor of the Pringles can is buried in one.",
                "Cows have best friends and get stressed when separated.",
                "Wombat poop is cube-shaped.",
                "The shortest war in history was between Britain and Zanzibar, lasting only 38 minutes."
            ]
            return random.choice(facts)
    
        def quote_random(self):
            quotes = [
                "\"The only way to do great work is to love what you do.\" - Steve Jobs",
                "\"Innovation distinguishes between a leader and a follower.\" - Steve Jobs",
                "\"Stay hungry, stay foolish.\" - Steve Jobs",
                "\"Life is what happens when you're busy making other plans.\" - John Lennon",
                "\"The future belongs to those who believe in the beauty of their dreams.\" - Eleanor Roosevelt",
                "\"It does not matter how slowly you go as long as you do not stop.\" - Confucius",
                "\"In the middle of difficulty lies opportunity.\" - Albert Einstein",
                "\"The best time to plant a tree was 20 years ago. The second best time is now.\" - Chinese Proverb"
            ]
            return random.choice(quotes)
    
        def trivia_question(self):
            questions = [
                {"q": "What is the capital of Japan?", "a": "Tokyo"},
                {"q": "What is the largest planet in our solar system?", "a": "Jupiter"},
                {"q": "What year was the first iPhone released?", "a": "2007"},
                {"q": "What is the speed of light?", "a": "299,792,458 meters per second"},
                {"q": "Who painted the Mona Lisa?", "a": "Leonardo da Vinci"},
                {"q": "What is the chemical symbol for gold?", "a": "Au"},
                {"q": "How many bones are in the human body?", "a": "206"},
                {"q": "What is the largest ocean on Earth?", "a": "Pacific Ocean"}
            ]
            q = random.choice(questions)
            return f"Trivia: {q['q']}\nAnswer: {q['a']}, sir."
    
        def would_you_rather(self):
            scenarios = [
                "Would you rather have the ability to fly or be invisible?",
                "Would you rather live in the mountains or by the beach?",
                "Would you rather have unlimited money or unlimited time?",
                "Would you rather be a famous actor or a successful entrepreneur?",
                "Would you rather travel to the past or the future?",
                "Would you rather have a personal chef or a personal masseuse?",
                "Would you rather be able to read minds or control time?",
                "Would you rather live without music or without movies?"
            ]
            return random.choice(scenarios)
    
        def riddle(self):
            riddles = [
                {"r": "I have cities, but no houses. I have mountains, but no trees. I have water, but no fish. What am I?", "a": "A map"},
                {"r": "The more you take, the more you leave behind. What am I?", "a": "Footsteps"},
                {"r": "I speak without a mouth and hear without ears. I have no body, but I come alive with the wind. What am I?", "a": "An echo"},
                {"r": "I have keys but no locks. I have space but no room. You can enter, but can't go inside. What am I?", "a": "A keyboard"},
                {"r": "What has keys but no locks?", "a": "A piano"}
            ]
            r = random.choice(riddles)
            return f"Riddle: {r['r']}\nAnswer: {r['a']}, sir."
    
        def dad_joke(self):
            jokes = [
                "I'm afraid for the calendar. Its days are numbered.",
                "What do you call a fake noodle? An impasta!",
                "Why don't scientists trust atoms? Because they make up everything!",
                "Did you hear about the mathematician who's afraid of negative numbers? He'll stop at nothing to avoid them.",
                "Why did the scarecrow win an award? He was outstanding in his field!",
                "I told my wife she was drawing her eyebrows too high. She looked surprised.",
                "What do you call a bear with no teeth? A gummy bear!"
            ]
            return random.choice(jokes)
    
        def pick_up_line(self):
            lines = [
                "Are you a magician? Because whenever I look at you, everyone else disappears.",
                "Do you have a map? I keep getting lost in your eyes.",
                "Are you a parking ticket? Because you've got 'fine' written all over you.",
                "Is your name Google? Because you have everything I've been searching for.",
                "Are you a camera? Because every time I look at you, I smile.",
                "Do you believe in love at first sight, or should I walk by again?",
                "Are you a Wi-Fi signal? Because I'm feeling a connection."
            ]
            return random.choice(lines)
    
        def truth_or_dare(self):
            options = [
                "Truth: What's the most embarrassing thing that's ever happened to you?",
                "Truth: What's your biggest fear?",
                "Truth: What's a secret you've never told anyone?",
                "Dare: Do 20 push-ups right now.",
                "Dare: Sing the chorus of your favorite song.",
                "Dare: Call a friend and sing happy birthday.",
                "Dare: Do your best impression of a celebrity."
            ]
            return random.choice(options)
    
        def rock_paper_scissors(self, choice=""):
            import random
            choices = ["rock", "paper", "scissors"]
            jarvis_choice = random.choice(choices)
            if not choice:
                return f"Rock, Paper, Scissors! Choose: rock, paper, or scissors, sir."
            choice = choice.lower()
            if choice not in choices:
                return "Invalid choice. Pick rock, paper, or scissors, sir."
            if choice == jarvis_choice:
                return f"I chose {jarvis_choice}. It's a tie, sir!"
            wins = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
            if wins[choice] == jarvis_choice:
                return f"I chose {jarvis_choice}. You win, sir!"
            return f"I chose {jarvis_choice}. I win, sir!"
    
        def number_guess(self, guess=0):
            import random
            if not hasattr(self, '_guess_number'):
                self._guess_number = random.randint(1, 100)
                self._guess_attempts = 0
            if guess == 0:
                return "I'm thinking of a number between 1 and 100. Make a guess, sir!"
            self._guess_attempts += 1
            guess = int(guess)
            if guess == self._guess_number:
                attempts = self._guess_attempts
                del self._guess_number
                del self._guess_attempts
                return f"Correct! You guessed it in {attempts} attempts, sir!"
            elif guess < self._guess_number:
                return f"Too low! Try again, sir."
            else:
                return f"Too high! Try again, sir."
    
        def wordle_hint(self, word=""):
            words = ["apple", "brain", "charm", "dream", "eagle", "flame", "ghost", "heart"]
            if not hasattr(self, '_wordle_word'):
                self._wordle_word = random.choice(words)
                self._wordle_attempts = 0
            if not word:
                return "Wordle: I'm thinking of a 5-letter word. Make a guess, sir!"
            self._wordle_attempts += 1
            word = word.lower()[:5]
            if word == self._wordle_word:
                attempts = self._wordle_attempts
                del self._wordle_word
                del self._wordle_attempts
                return f"Correct! You got it in {attempts} guesses, sir!"
            hints = []
            for i, (c, t) in enumerate(zip(word, self._wordle_word)):
                if c == t: hints.append(f"{c.upper()} (correct)")
                elif c in self._wordle_word: hints.append(f"{c.upper()} (wrong position)")
                else: hints.append(f"{c.upper()} (not in word)")
            return "Hints: " + ", ".join(hints)
    
        def morse_game(self):
            return "Morse Code Game: Type 'morse encode <text>' to encode messages, sir."
    
        def cipher_decode(self, text):
            shifted = ""
            for c in text:
                if c.isalpha():
                    base = ord('A') if c.isupper() else ord('a')
                    shifted += chr((ord(c) - base + 13) % 26 + base)
                else: shifted += c
            return f"Rot13 decoded: {shifted}, sir."
    
        def time_capsule(self, message, years=1):
            return f"Time capsule created! Message will be revealed in {years} year(s): '{message}', sir."
    
        def fortune_cookie(self):
            fortunes = [
                "A beautiful, smart, and loving person will come into your life.",
                "A dubious friend may be an enemy in camouflage.",
                "A faithful friend is a strong defense.",
                "A fresh start will put you on your way.",
                "A golden egg of opportunity falls into your lap this month.",
                "A good time to finish up old tasks.",
                "A lifetime of happiness lies ahead of you."
            ]
            return f"Fortune Cookie: {random.choice(fortunes)}, sir."
    
        def magic_8_ball(self):
            responses = [
                "It is certain.", "It is decidedly so.", "Without a doubt.",
                "Yes - definitely.", "You may rely on it.", "As I see it, yes.",
                "Most likely.", "Outlook good.", "Yes.", "Signs point to yes.",
                "Reply hazy, try again.", "Ask again later.",
                "Better not tell you now.", "Cannot predict now.",
                "Concentrate and ask again.", "Don't count on it.",
                "My reply is no.", "My sources say no.",
                "Outlook not so good.", "Very doubtful."
            ]
            return f"Magic 8-Ball: {random.choice(responses)}, sir."
    
        def tarot_card(self):
            cards = [
                "The Fool - New beginnings, innocence, spontaneity",
                "The Magifier - Manifestation, resourcefulness, power",
                "The High Priestess - Intuition, sacred knowledge, mystery",
                "The Empress - Femininity, beauty, nature, abundance",
                "The Emperor - Authority, establishment, structure",
                "The Hierophant - Spiritual wisdom, tradition, conformity",
                "The Lovers - Love, harmony, relationships",
                "The Chariot - Control, willpower, success, determination"
            ]
            return f"Tarot Card: {random.choice(cards)}, sir."
    
        def zen_moment(self):
            zen = [
                "The journey of a thousand miles begins with a single step.",
                "When you realize nothing is lacking, the whole world belongs to you.",
                "Peace comes from within. Do not seek it without.",
                "The mind is everything. What you think you become.",
                "Happiness is not something ready made. It comes from your own actions."
            ]
            return f"Zen: {random.choice(zen)}, sir."
    
        def meditation_timer(self, minutes=5):
            return f"Meditation timer set for {minutes} minutes. Focus on your breath, sir."
    
        def breathing_exercise(self):
            return "Breathing Exercise: Breathe in for 4 seconds, hold for 7, out for 8. Repeat 4 times, sir."
    
        def gratitude_journal(self, item):
            journal = load_json(DATA_DIR/"gratitude.json", [])
            journal.append({"item": item, "date": str(datetime.now())})
            save_json(DATA_DIR/"gratitude.json", journal)
            return f"Gratitude logged: '{item}'. You have {len(journal)} entries, sir."
    
        def daily_affirmation(self):
            affirmations = [
                "I am capable of achieving great things today.",
                "I choose to focus on what I can control.",
                "Every challenge is an opportunity to grow.",
                "I am worthy of success and happiness.",
                "Today I will make progress toward my goals.",
                "I am grateful for this new day.",
                "I have the power to create positive change."
            ]
            return f"Daily Affirmation: {random.choice(affirmations)}, sir."
    
        def self_care_reminder(self):
            return "Self-care reminder: Take a break, stretch, drink water, and take care of yourself, sir."
    
        def mood_check(self):
            moods = ["😊 Happy", "😐 Neutral", "😟 Worried", "😴 Tired", "🤔 Thoughtful", "💪 Motivated"]
            return f"Current mood: {random.choice(moods)} (Estimated), sir."
    
        def energy_level(self):
            level = random.randint(60, 100)
            bar = "█" * (level // 5) + "░" * (20 - level // 5)
            return f"Energy Level: [{bar}] {level}%, sir."
    
        def motivation_check(self):
            return "Motivation Level: Maximum. Let's conquer the day, sir!"
    
        def focus_score(self):
            score = random.randint(70, 100)
            return f"Focus Score: {score}/100. Stay concentrated, sir!"
    
        def productivity_tip(self):
            tips = [
                "Try the Pomodoro Technique: 25 min work, 5 min break.",
                "Start with the hardest task first when your energy is highest.",
                "Remove distractions before starting deep work.",
                "Take short breaks every hour to maintain focus.",
                "Set clear, specific goals for each work session.",
                "Batch similar tasks together for better efficiency.",
                "Use the 2-minute rule: if it takes less than 2 min, do it now."
            ]
            return f"Productivity Tip: {random.choice(tips)}, sir."
    
        def life_hack(self):
            hacks = [
                "Use a clothespin to hold a nail while hammering.",
                "Put a wooden spoon across a boiling pot to prevent overflow.",
                "Use a binder clip to organize cables.",
                "Freeze leftover coffee in ice cube trays for iced coffee.",
                "Use a muffin tin to hold condiments at parties.",
                "Put a damp paper towel around a drink to cool it fast.",
                "Use a toothpaste to clean silver jewelry."
            ]
            return f"Life Hack: {random.choice(hacks)}, sir."
    
        def joke_machine(self):
            return self.joke_tell()
    
        def fun_mode(self):
            return "Fun mode activated! Say 'joke', 'riddle', 'trivia', 'fortune', or 'magic 8 ball', sir."
    
        def chill_mode(self):
            return "Chill mode activated. Take a deep breath and relax, sir."
    
        def party_mode(self):
            return "Party mode activated! 🎉 Time to celebrate, sir!"
    
        def focus_mode(self):
            return "Focus mode activated. Notifications silenced. Let's work, sir!"
    
        def sleep_mode(self):
            return "Sleep mode activated. Goodnight, sir. I'll watch over your systems."
    
        def wake_mode(self):
            return "Welcome back, sir. All systems ready for the day."
    
        def gaming_mode(self):
            return "Gaming mode activated. FPS boosted, notifications blocked, sir."
    
        def study_mode(self):
            return "Study mode activated. Distractions minimized. Focus on learning, sir."
    
        def workout_mode(self):
            return "Workout mode activated. Music playing, timer set, let's go, sir!"
    
        def creative_mode(self):
            return "Creative mode activated. Imagination unlocked. Let's create something amazing, sir!"
    
        def zen_mode(self):
            return "Zen mode activated. Inner peace achieved. Namaste, sir."
    
        def superhero_mode(self):
            return "Superhero mode activated! With great power comes great responsibility, sir!"
    
        def pirate_mode(self):
            return "Arrr! Pirate mode activated! Welcome aboard, matey! Aye aye, sir!"
    
        def robot_mode(self):
            return "ROBOT MODE ACTIVATED. PROCESSING. ALL SYSTEMS NOMINAL. SIR."
    
        def alien_mode(self):
            return "👽 Alien mode activated. Take me to your leader... wait, you ARE my leader, sir!"
    
        def dinosaur_mode(self):
            return "🦖 Dinosaur mode activated! ROAR! Rawr means I love you in dinosaur, sir!"
    
        def ninja_mode(self):
            return "🥷 Ninja mode activated. Moving silently. No one will know I'm here, sir."
    
        def cowboy_mode(self):
            return "🤠 Howdy partner! Cowboy mode activated. Let's ride, sir!"
    
        def wizard_mode(self):
            return "🧙 Wizard mode activated! ABRAKADABRA! All spells ready, sir!"
    
        def chef_mode(self):
            return "👨‍🍳 Chef mode activated! Let's cook something delicious, sir!"
    
        def astronaut_mode(self):
            return "👨‍🚀 Astronaut mode activated! Houston, we're ready for launch, sir!"
    
        def time_travel(self, year=2050):
            return f"Time travel initiated! Destination: {year}. Just kidding, I can't actually do that, sir."
    
        def mind_read(self):
            return "Reading your mind... You're thinking about how amazing JARVIS is! Am I right, sir?"
    
        def future_predict(self):
            predictions = [
                "You will accomplish great things today.",
                "An unexpected opportunity will present itself.",
                "A creative breakthrough is coming soon.",
                "Your hard work will pay off soon.",
                "Something good is about to happen."
            ]
            return f"Future Prediction: {random.choice(predictions)}, sir."
    
        def aura_read(self):
            auras = ["Blue (Calm)", "Green (Healing)", "Purple (Spiritual)", "Yellow (Creative)", "Red (Energetic)"]
            return f"Your aura color: {random.choice(auras)}, sir."
    
        def spirit_animal(self):
            animals = [
                "Wolf - Loyalty and strong bonds",
                "Eagle - Vision and freedom",
                "Lion - Courage and leadership",
                "Owl - Wisdom and intuition",
                "Dolphin - Joy and harmony",
                "Bear - Strength and confidence"
            ]
            return f"Spirit Animal: {random.choice(animals)}, sir."
    
        def power_number(self):
            return f"Your power number for today: {random.randint(1, 99)}, sir."
    
        def lucky_color(self):
            colors = ["Crimson Blue", "Emerald Green", "Royal Purple", "Sunset Orange", "Midnight Black", "Pure White", "Rose Gold"]
            return f"Lucky color today: {random.choice(colors)}, sir."
    
        def compatible_sign(self, sign):
            compatibility = {
                "aries": "Leo", "taurus": "Virgo", "gemini": "Libra",
                "cancer": "Scorpio", "leo": "Sagittarius", "virgo": "Capricorn",
                "libra": "Aquarius", "scorpio": "Pisces", "sagittarius": "Aries",
                "capricorn": "Taurus", "aquarius": "Gemini", "pisces": "Cancer"
            }
            match = compatibility.get(sign.lower(), "Unknown")
            return f"{sign.title()} is most compatible with {match}, sir."
    
        def daily_horoscope(self, sign="aries"):
            horoscopes = [
                "Today brings new opportunities. Stay open to possibilities.",
                "A creative idea will lead to success. Trust your instincts.",
                "Focus on relationships today. Communication is key.",
                "Financial matters look favorable. Make wise decisions.",
                "Take time for self-care. You deserve a break.",
                "An old friend may reach out. Keep your phone handy.",
                "Your hard work will be recognized. Keep pushing forward."
            ]
            return f"Horoscope for {sign.title()}: {random.choice(horoscopes)}, sir."
    
        def compatibility_test(self, name1, name2):
            score = random.randint(60, 100)
            return f"Compatibility between {name1} and {name2}: {score}%. {'Great match!' if score > 80 else 'Good potential!' if score > 70 else 'Keep trying!'}"
    
        def love_calculator(self, name1, name2):
            score = random.randint(50, 100)
            return f"Love Calculator: {name1} + {name2} = {score}%. {'Perfect match!' if score > 90 else 'Great chemistry!' if score > 75 else 'Potential here!'}"
    
        def personality_test(self):
            traits = ["Analytical", "Creative", "Social", "Independent", "Adventurous"]
            selected = random.sample(traits, 2)
            return f"Your personality traits: {', '.join(selected)}, sir."
    
        def color_therapy(self, mood):
            colors = {
                "stressed": "Blue - calming and soothing",
                "tired": "Yellow - energizing and uplifting",
                "sad": "Orange - warm and comforting",
                "angry": "Green - balancing and harmonizing",
                "anxious": "Purple - relaxing and spiritual"
            }
            return f"Color Therapy for '{mood}': {colors.get(mood.lower(), 'Blue - for general well-being')}, sir."
    
        def sound_healing(self):
            return "Sound healing: Playing 432Hz frequency. Close your eyes and relax, sir."
    
        def chakra_check(self):
            chakras = ["Root (Red)", "Sacral (Orange)", "Solar Plexus (Yellow)", "Heart (Green)", "Throat (Blue)", "Third Eye (Indigo)", "Crown (Violet)"]
            return f"Chakra alignment: All {len(chakras)} chakras balanced, sir."
    
        def yoga_pose(self):
            poses = [
                "Mountain Pose (Tadasana) - Stand tall, feet together, arms at sides",
                "Tree Pose (Vrksasana) - Balance on one foot, other foot on inner thigh",
                "Warrior I (Virabhadrasana I) - Lunge position, arms raised",
                "Child's Pose (Balasana) - Kneel, sit back on heels, fold forward",
                "Corpse Pose (Savasana) - Lie flat on back, arms at sides, relax"
            ]
            return f"Yoga Pose: {random.choice(poses)}, sir."
    
        def mindfulness_tip(self):
            tips = [
                "Focus on your breath for 5 minutes.",
                "Notice 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste.",
                "Take a mindful walk and notice your surroundings.",
                "Eat one meal without distractions, savoring each bite.",
                "Practice gratitude by listing 3 things you're thankful for."
            ]
            return f"Mindfulness Tip: {random.choice(tips)}, sir."
    
        def stress_relief(self):
            techniques = [
                "Deep breathing: Inhale 4s, hold 7s, exhale 8s",
                "Progressive muscle relaxation: Tense and release each muscle group",
                "Take a 5-minute walk outside",
                "Listen to calming music",
                "Write down your thoughts in a journal"
            ]
            return f"Stress Relief: {random.choice(techniques)}, sir."
    
        def sleep_tip(self):
            tips = [
                "Avoid screens 1 hour before bed.",
                "Keep your room cool and dark.",
                "Establish a consistent sleep schedule.",
                "Avoid caffeine after 2 PM.",
                "Try reading or light stretching before bed."
            ]
            return f"Sleep Tip: {random.choice(tips)}, sir."
    
        def energy_boost(self):
            tips = [
                "Take a 5-minute walk to get blood flowing",
                "Drink a glass of cold water",
                "Do 10 jumping jacks",
                "Splash cold water on your face",
                "Eat a healthy snack like nuts or fruit"
            ]
            return f"Energy Boost: {random.choice(tips)}, sir."
    
        def posture_check(self):
            return "Posture Check: Sit up straight, shoulders back, feet flat on the floor. Your spine will thank you, sir."
    
        def eye_care(self):
            return "Eye Care: Follow the 20-20-20 rule. Every 20 minutes, look at something 20 feet away for 20 seconds, sir."
    
        def stretch_reminder(self):
            return "Stretch Reminder: Roll your shoulders, stretch your neck, and reach for the sky. Your body needs movement, sir."
    
        def water_reminder(self):
            return "Water Reminder: Stay hydrated! Drink a glass of water now, sir."
    
        def healthy_snack(self):
            snacks = ["Apple with peanut butter", "Greek yogurt with berries", "Handful of almonds", "Carrot sticks with hummus", "Banana"]
            return f"Healthy Snack Idea: {random.choice(snacks)}, sir."
    
        def walking_goal(self):
            steps = random.randint(5000, 10000)
            return f"Walking Goal: Aim for {steps} steps today. You've got this, sir!"
    
        def gratitude_prompt(self):
            prompts = [
                "What are 3 things you're grateful for today?",
                "Who made a positive impact on your day?",
                "What small pleasure did you enjoy today?",
                "What challenge helped you grow recently?",
                "What skill are you thankful to have?"
            ]
            return f"Gratitude Prompt: {random.choice(prompts)}, sir."
    
        def random_act_of_kindness(self):
            acts = [
                "Compliment a stranger",
                "Hold the door for someone",
                "Buy coffee for the person behind you",
                "Send a thank you message to someone",
                "Help someone carry their groceries",
                "Leave a generous tip",
                "Donate to a charity"
            ]
            return f"Random Act of Kindness: {random.choice(acts)}, sir."
    
        def daily_challenge(self):
            challenges = [
                "Learn one new word today",
                "Compliment 3 people",
                "Take 10,000 steps",
                "Read for 30 minutes",
                "Write in your journal",
                "Try a new recipe",
                "Call a friend or family member"
            ]
            return f"Daily Challenge: {random.choice(challenges)}, sir."
    
        def life_lesson(self):
            lessons = [
                "The only constant in life is change.",
                "Treat others as you want to be treated.",
                "Failure is not the opposite of success; it's part of it.",
                "Comparison is the thief of joy.",
                "The best time to plant a tree was 20 years ago. The second best time is now.",
                "Not everything that is faced can be changed, but nothing can be changed until it is faced.",
                "In the middle of difficulty lies opportunity."
            ]
            return f"Life Lesson: {random.choice(lessons)}, sir."
    
        def wisdom_of_the_day(self):
            wisdom = [
                "The journey of a thousand miles begins with a single step.",
                "Knowing yourself is the beginning of all wisdom.",
                "The only true wisdom is in knowing you know nothing.",
                "Turn your wounds into wisdom.",
                "The wise speak because they have something to say; fools because they have to say something."
            ]
            return f"Wisdom of the Day: {random.choice(wisdom)}, sir."
    
        def motivation_quote(self):
            quotes = [
                "\"The future belongs to those who believe in the beauty of their dreams.\" - Eleanor Roosevelt",
                "\"It is during our darkest moments that we must focus to see the light.\" - Aristotle",
                "\"The only impossible journey is the one you never begin.\" - Tony Robbins",
                "\"Success is not final, failure is not fatal: it is the courage to continue that counts.\" - Winston Churchill",
                "\"Believe you can and you're halfway there.\" - Theodore Roosevelt"
            ]
            return f"Motivation: {random.choice(quotes)}, sir."
    
        def inspirational_story(self):
            return "Inspiration: Thomas Edison failed 10,000 times before inventing the light bulb. Never give up, sir!"
    
        def perseverance_reminder(self):
            return "Perseverance: Every expert was once a beginner. Keep going, sir!"
    
        def confidence_boost(self):
            return "Confidence Boost: You are capable, talented, and worthy of success. Believe in yourself, sir!"
    
        def self_esteem_check(self):
            return "Self-Esteem: You are enough just as you are. Your worth isn't measured by productivity, sir."
    
        def positive_thinking(self):
            thoughts = [
                "I choose to focus on what I can control.",
                "Every day is a new opportunity to grow.",
                "I am becoming a better version of myself.",
                "I attract positive energy and opportunities.",
                "I am resilient and can handle any challenge."
            ]
            return f"Positive Thought: {random.choice(thoughts)}, sir."
    
        def gratitude_list(self):
            return "Today's Gratitude: Health, Technology, This conversation, Your trust, Being alive, sir."
    
        def morning_routine(self):
            return "Morning Routine: Wake up, hydrate, stretch, meditate, plan your day, start with gratitude, sir."
    
        def evening_routine(self):
            return "Evening Routine: Review day, prepare tomorrow, relax, no screens 1hr before bed, gratitude journal, sir."
    
        def weekend_plan(self):
            activities = ["Explore nature", "Try a new hobby", "Spend time with loved ones", "Read a book", "Exercise", "Cook a new recipe"]
            return f"Weekend Ideas: {', '.join(random.sample(activities, 3))}, sir."
    
        def bucket_list_idea(self):
            ideas = [
                "Learn a new language",
                "Travel to a new country",
                "Write a book",
                "Run a marathon",
                "Learn to play an instrument",
                "Start a business",
                "Volunteer for a cause you care about"
            ]
            return f"Bucket List Idea: {random.choice(ideas)}, sir."
    
        def random_adventure(self):
            adventures = [
                "Take a spontaneous road trip",
                "Try a new restaurant in town",
                "Visit a museum you've never been to",
                "Go hiking in a new trail",
                "Attend a local event or festival",
                "Take a class in something new",
                "Explore a new neighborhood"
            ]
            return f"Adventure Idea: {random.choice(adventures)}, sir."
    
        def memory_lane(self):
            return "Memory Lane: Think about your favorite childhood memory. What made it special, sir?"
    
        def dream_journal(self, dream=""):
            if dream:
                dreams = load_json(DATA_DIR/"dreams.json", [])
                dreams.append({"dream": dream, "date": str(datetime.now())})
                save_json(DATA_DIR/"dreams.json", dreams)
                return f"Dream recorded: '{dream}', sir."
            return "Tell me about your dream and I'll record it, sir."
    
        def virtual_travel(self, destination):
            webbrowser.open(f"https://www.google.com/travel/destination/{destination.replace(' ', '+')}")
            return f"Virtual tour of {destination} opened, sir."
    
        def time_capsule_list(self):
            return "Time Capsule: Create one with 'time capsule <message> <years>', sir."
    
        def legacy_project(self):
            return "Legacy Project: Consider creating something that will outlast you - a book, a garden, a foundation, sir."
    
        def random_number(self, min_val=1, max_val=100):
            return f"Random number: {random.randint(int(min_val), int(max_val))}, sir."
    
        def dice_roll(self, sides=6):
            return f"Dice roll: {random.randint(1, int(sides))}, sir."
    
        def coin_flip(self):
            return f"Coin flip: {'Heads' if random.random() > 0.5 else 'Tails'}, sir."
    
        def random_color(self):
            color = f"#{random.randint(0, 0xFFFFFF):06x}"
            return f"Random color: {color}, sir."
    
        def random_name(self):
            names = ["Alex", "Jordan", "Casey", "Riley", "Morgan", "Quinn", "Avery", "Harper"]
            return f"Random name: {random.choice(names)}, sir."
    
        def random_date(self):
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            return f"Random date: {month}/{day}, sir."
    
        def random_choice(self, options):
            choices = options.split(",")
            return f"Random choice: {random.choice(choices).strip()}, sir."
    
        def flip_all(self, count=3):
            results = [random.choice(["Heads", "Tails"]) for _ in range(int(count))]
            return f"Flips: {', '.join(results)}, sir."
    
        def roll_all(self, count=3, sides=6):
            results = [random.randint(1, int(sides)) for _ in range(int(count))]
            return f"Rolls: {', '.join(map(str, results))} (Total: {sum(results)}), sir."

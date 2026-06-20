# 🌐 J.A.R.V.I.S. Self-Browsing System - Complete Guide

## 🎯 **Overview**

The JARVIS Self-Browsing System is an integrated web browser designed to:
- **Browse the web** directly from your virtual desktop
- **Display AI projects** and dashboards
- **Integrate with hardware screens** (external monitors/displays)
- **Show real-time data** from local servers and IoT devices
- **Access AI tools** and web applications

---

## 🚀 **Features**

### **1. Full Web Browser**
✅ Tab-based browsing  
✅ Navigate to any URL  
✅ Back/Forward/Reload controls  
✅ URL bar with auto-complete  
✅ Multiple tabs support  
✅ Tab management (open/close/switch)  

### **2. AI Projects Integration**
✅ Pre-configured AI project links  
✅ One-click access to AI tools  
✅ Categories: AI Tools, Hardware, Monitoring, IoT, Dashboard  
✅ Custom project cards with descriptions  
✅ Quick launch interface  

### **3. Hardware Screen Support**
✅ Detect connected displays  
✅ Move browser to external screen  
✅ Multi-monitor support  
✅ Screen information display  
✅ Hardware project viewing  

### **4. Bookmarks**
✅ Save favorite URLs  
✅ Persistent storage  
✅ Quick access to frequently visited sites  

---

## 📂 **Button Location**

**Row 2**: MONITOR | TASKS | NOTES | CALC | CLIP | WEATHER | APPS | **BROWSER**

- **Button**: BROWSER (Cyan/Blue)
- **File**: `jarvis_browser.py`

---

## 🖥️ **Hardware Screen Integration**

### **How It Works:**

1. **Detect Displays**
   - System automatically detects all connected monitors
   - Shows screen resolution and position
   - Identifies primary vs. secondary displays

2. **Move Browser to External Screen**
   - Click **🖥️ Screen** button
   - Select target display
   - Browser window moves to that screen
   - Perfect for showing AI projects on separate monitor

3. **Use Cases:**
   - **Dashboard Display**: Show system metrics on secondary screen
   - **AI Project Demo**: Present AI tools to clients
   - **Monitoring Station**: Dedicated screen for live data
   - **Camera Feeds**: View security cameras on external display
   - **IoT Dashboard**: Monitor smart home devices

---

## 🤖 **AI Projects Gallery**

Click **🤖 AI Projects** to access:

### **AI Tools**
- **OpenAI ChatGPT** - AI conversation
- **Stable Diffusion** - AI image generation (localhost:7860)
- **Ollama WebUI** - Local AI models (localhost:3000)
- **LM Studio** - AI model management

### **Hardware Integration**
- **Camera Feed** - Live webcam stream (localhost:5000)
- **Robot Control** - Robot interface (localhost:5001)
- **Sensor Dashboard** - IoT sensor data (localhost:5002)

### **Monitoring**
- **System Monitor** - Real-time metrics (localhost:8080)
- **Grafana** - Data visualization (localhost:3000)
- **JARVIS Dashboard** - Main control panel (localhost:3000)

### **IoT**
- **Home Assistant** - Smart home control (localhost:8123)

---

## 🎮 **How to Use**

### **Basic Browsing:**

1. **Open Browser**
   ```
   Click BROWSER button (cyan, row 2)
   ```

2. **Navigate to Website**
   - Type URL in address bar
   - Press Enter
   - Page loads automatically

3. **Use Tabs**
   - Click **+** for new tab
   - Click **✕** on tab to close
   - Click tab to switch

4. **Navigation**
   - **◀** - Go back
   - **▶** - Go forward
   - **⟳** - Reload page

### **View AI Projects:**

1. Click **🤖 AI Projects** button
2. Browse projects by category
3. Click **🚀 Open in Browser** on any project
4. Opens in new tab automatically

### **Move to External Screen:**

1. Connect external monitor
2. Click **🖥️ Screen** button
3. Dialog shows available screens
4. Click OK to move browser
5. Browser appears on external display

---

## 💻 **Hardware Setup Examples**

### **Example 1: Dual Monitor Setup**

**Primary Monitor (Laptop):**
- Run JARVIS main interface
- Control panel
- Voice commands

**Secondary Monitor (External):**
- Open Browser
- Move to external screen
- Display AI project dashboard
- Show live camera feeds
- Monitor system metrics

### **Example 2: AI Project Demo**

1. Connect to projector/TV
2. Open Browser in JARVIS
3. Click **🤖 AI Projects**
4. Select your AI project
5. Click **🖥️ Screen** → Move to projector
6. Present your project!

### **Example 3: IoT Monitoring Station**

1. Connect Raspberry Pi to HDMI display
2. Run JARVIS browser
3. Open Home Assistant (localhost:8123)
4. Move to external screen
5. Dedicated smart home control panel!

---

## 📁 **Data Storage**

### **Browser Data:**
```
data/browser/
├── bookmarks.json      # Saved bookmarks
└── settings.json       # Browser settings
```

### **Default Bookmarks:**
- AI project URLs
- Local development servers
- Hardware interfaces

---

## 🔧 **Configuration**

### **Add Custom AI Projects:**

Edit `jarvis_browser.py` and add to `AI_PROJECTS` list:

```python
AIProject(
    "My AI Project",           # Name
    "http://localhost:8000",   # URL
    "Description of project",   # Description
    "AI Tools"                 # Category
)
```

### **Categories Available:**
- AI Tools
- Hardware
- Monitoring
- IoT
- Dashboard

---

## 🌐 **Supported URLs**

### **Local Development Servers:**
```
http://localhost:3000    # React/Next.js apps
http://localhost:5000    # Flask apps
http://localhost:8000    # Django apps
http://localhost:8080    # General servers
http://localhost:7860    # Stable Diffusion
http://localhost:8123    # Home Assistant
```

### **Web URLs:**
```
https://chat.openai.com
https://github.com
https://huggingface.co
Any valid HTTP/HTTPS URL
```

### **File URLs:**
```
file:///C:/path/to/file.html
Local HTML files
```

---

## ⚙️ **Technical Details**

### **Dependencies:**
```bash
pip install PyQt6
pip install PyQt6-WebEngine  # For full browser functionality
pip install screeninfo       # For multi-monitor detection
```

### **Web Engine:**
- Uses PyQt6-WebEngine (Chromium-based)
- Full JavaScript support
- Modern web standards
- Hardware acceleration

### **Threading:**
- UI runs on main thread
- Page loading in background
- Responsive interface
- No freezing

---

## 🎨 **UI Layout**

```
┌─────────────────────────────────────────────┐
│ 🌐 J.A.R.V.I.S. BROWSER  [URL Bar] [+][🖥️] │
├─────────────────────────────────────────────┤
│ [Tab 1] [Tab 2] [Tab 3]                   │
├─────────────────────────────────────────────┤
│                                             │
│                                             │
│          Web Content Area                   │
│                                             │
│                                             │
├─────────────────────────────────────────────┤
│ Ready                        3 tab(s)       │
└─────────────────────────────────────────────┘
```

---

## 🚀 **Integration with AI Projects**

### **Show Your AI Project on Hardware Screen:**

1. **Start Your AI Project Server:**
   ```bash
   # Example: Flask app
   python app.py
   # Runs on http://localhost:5000
   ```

2. **Open in JARVIS Browser:**
   - Click BROWSER
   - Type: `http://localhost:5000`
   - Press Enter

3. **Move to External Display:**
   - Click **🖥️ Screen**
   - Select external monitor
   - Project now showing on hardware screen!

### **Real-Time Monitoring:**

1. Connect sensors/IoT devices
2. Start data collection server
3. Open dashboard URL in browser
4. Move to external screen
5. **Live monitoring station!**

---

## 📊 **Use Cases**

### **1. Development Workstation**
- **Screen 1**: Code editor (VS Code)
- **Screen 2**: JARVIS Browser with API docs
- **Screen 3**: Live preview of your app

### **2. AI Research Lab**
- **Screen 1**: JARVIS control panel
- **Screen 2**: AI model training dashboard
- **Screen 3**: Real-time results visualization

### **3. Smart Home Control**
- **Wall-mounted tablet**: Home Assistant via browser
- **Laptop**: JARVIS main interface
- **Voice control**: Through JARVIS

### **4. Security Monitoring**
- **TV/Monitor**: Multiple camera feeds
- **Laptop**: JARVIS control
- **Browser**: View all cameras simultaneously

### **5. Presentation Mode**
- **Projector**: AI project demo
- **Laptop**: JARVIS controls
- **Browser**: Full-screen project display

---

## 🐛 **Troubleshooting**

### **Browser Not Loading Pages:**
1. Check if PyQt6-WebEngine is installed:
   ```bash
   pip install PyQt6-WebEngine
   ```
2. Verify internet connection
3. Check URL is correct

### **External Screen Not Detected:**
1. Ensure monitor is connected
2. Check Windows display settings
3. Install screeninfo:
   ```bash
   pip install screeninfo
   ```
4. Restart JARVIS

### **AI Projects Not Accessible:**
1. Verify local server is running
2. Check correct port number
3. Ensure firewall allows connection
4. Try accessing URL in regular browser first

---

## 🌟 **Advanced Features**

### **Planned Enhancements:**
- [ ] Download manager
- [ ] Developer tools
- [ ] Inspect element
- [ ] JavaScript console
- [ ] Network monitoring
- [ ] Screenshot capture
- [ ] Full-screen mode
- [ ] Split-screen viewing
- [ ] Screen recording
- [ ] Remote desktop integration

---

## 📝 **Tips & Tricks**

### **1. Quick Access to Local Projects:**
- Add all your localhost URLs to AI Projects
- One-click access to all dev servers
- No need to remember port numbers

### **2. Dedicated Monitoring Screen:**
- Move browser to external display
- Open system monitoring dashboard
- Leave running for real-time updates

### **3. AI Project Showcase:**
- Pre-load all project URLs
- Use screen button to switch displays
- Professional demo setup

### **4. Multi-Tasking:**
- Open multiple tabs
- Each tab can show different content
- Switch between projects instantly

---

## 🎯 **Quick Start Guide**

### **1. Basic Browsing:**
```
1. Click BROWSER button
2. Type URL
3. Press Enter
4. Browse!
```

### **2. View AI Project:**
```
1. Click 🤖 AI Projects
2. Select project
3. Click 🚀 Open
4. Project loads in browser
```

### **3. Move to External Screen:**
```
1. Connect external monitor
2. Click 🖥️ Screen
3. Click OK
4. Browser moves to external display
```

---

## 🎉 **Summary**

The JARVIS Self-Browsing System gives you:

✅ **Full web browser** integrated into virtual desktop  
✅ **AI project gallery** with one-click access  
✅ **Hardware screen support** for external displays  
✅ **Multi-tab browsing** for productivity  
✅ **Perfect for demos** and presentations  
✅ **IoT integration** for smart home control  
✅ **Real-time monitoring** dashboards  
✅ **Professional showcase** for AI projects  

---

## 🚀 **Start Browsing!**

Launch JARVIS, click **BROWSER**, and explore the web, AI projects, and hardware integration like never before!

**Happy browsing!** 🌐✨

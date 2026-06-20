# 🛒 J.A.R.V.I.S. App Store - Complete Guide

## 🎯 **Overview**

The JARVIS App Store is a built-in application manager that allows you to **download and install** official software directly from your virtual desktop. It features:

- ✅ **One-Click Installation** - Download and install apps automatically
- ✅ **Silent Install Support** - Most apps install without user interaction
- ✅ **Categories** - Organized by type (Games, Social, AI, etc.)
- ✅ **Search Functionality** - Find apps quickly
- ✅ **Download Tracking** - Monitor download progress
- ✅ **Installation Status** - Track what's installed
- ✅ **80+ Official Apps** - Curated collection of popular software

---

## 📂 **App Categories**

### 🎮 **Games**
- **Steam** - Gaming platform with thousands of games
- **Epic Games Launcher** - Free games and Epic Store
- **Discord** - Voice, video, and text chat for gamers
- **Minecraft Launcher** - Official Minecraft game launcher
- **GOG Galaxy** - DRM-free gaming platform

### 📱 **Social Media**
- **WhatsApp Desktop** - Official WhatsApp desktop app
- **Telegram Desktop** - Fast and secure messaging
- **Zoom** - Video conferencing and meetings
- **Microsoft Teams** - Team collaboration and chat
- **Skype** - Video calls and messaging

### 🤖 **AI Tools**
- **Ollama** - Run AI models locally on your PC
- **LM Studio** - Local AI model management and chat
- **Stable Diffusion WebUI** - AI image generation tool
- **Claude Desktop** - Anthropic's AI assistant desktop app

### 📄 **Productivity**
- **Microsoft Office 365** - Word, Excel, PowerPoint, and more
- **Notion** - All-in-one workspace
- **Obsidian** - Powerful knowledge base with Markdown
- **Adobe Acrobat Reader** - PDF reader and editor

### 🌐 **Browsers**
- **Google Chrome** - Fast and secure web browser
- **Mozilla Firefox** - Privacy-focused browser
- **Microsoft Edge** - Chromium-based browser
- **Brave Browser** - Privacy-first with ad blocking

### 🎬 **Media Players**
- **VLC Media Player** - Plays any video/audio format
- **Spotify** - Music streaming service
- **OBS Studio** - Live streaming and screen recording
- **HandBrake** - Video transcoder and converter

### 💻 **Development**
- **Visual Studio Code** - Lightweight code editor
- **Python 3.12** - Python programming language
- **Git** - Version control system
- **Node.js** - JavaScript runtime environment

### 🛠️ **Utilities**
- **7-Zip** - File archiver with high compression
- **CCleaner** - System cleaner and optimizer
- **WinRAR** - Archive manager for RAR/ZIP files
- **Everything** - Lightning-fast file search

---

## 🚀 **How to Use**

### **Opening the App Store**
1. Launch JARVIS: `python jarvis_ultimate_gui.py`
2. Click the **APPS** button (green, in button row 2)
3. App Store window opens

### **Installing an App**
1. Browse categories using tabs at the top
2. Find the app you want
3. Click the **Install** button on the app card
4. Download starts automatically
5. Installation begins when download completes
6. Success notification appears when done

### **Search for Apps**
1. Type in the search bar at the top
2. Apps filter in real-time
3. Press Esc or clear to reset

### **Check Installed Apps**
- App Store tracks all installed applications
- Data saved to: `data/appstore/installed_apps.json`
- Reinstall option available for existing apps

---

## 📥 **Download & Install Process**

### **Automatic Process:**
```
1. Click Install Button
   ↓
2. Download Installer (with progress tracking)
   ↓
3. Verify Download Complete
   ↓
4. Run Silent Installer (if available)
   ↓
5. Installation Complete Notification
   ↓
6. App Ready to Use!
```

### **Silent Install Modes:**
- **NSIS Installers**: `/S` or `/SILENT`
- **MSI Packages**: `/quiet`
- **Inno Setup**: `/VERYSILENT`
- **Custom Varies by app**

---

## 💾 **Storage Locations**

### **Downloads:**
```
C:\Users\[YourUsername]\Downloads\JARVIS_Apps\
```
All installers are downloaded here first.

### **Installed Apps:**
```
Default program files locations:
- C:\Program Files\
- C:\Program Files (x86)\
- C:\Users\[YourUsername]\AppData\Local\
```

### **App Store Data:**
```
c:\Users\DELL\laptop_assistant\data\appstore\
├── installed_apps.json    # List of installed apps
```

---

## ⚙️ **Features**

### **1. Progress Tracking**
- Real-time download percentage
- Status bar updates
- Installation progress monitoring

### **2. Error Handling**
- Download failure notifications
- Installation error messages
- Retry capability

### **3. Category Filtering**
- 8 organized categories
- Tab-based navigation
- Easy browsing

### **4. Search & Filter**
- Instant search results
- Filter by name
- Quick app discovery

### **5. Installed Apps Tracking**
- Prevents duplicate installations
- Shows reinstall option
- Persistent storage

### **6. Background Processing**
- Downloads run in separate threads
- UI remains responsive
- No freezing during installation

---

## 🔧 **Technical Details**

### **Architecture:**
```
AppStoreWindow (Main UI)
    ├── DownloadThread (Background downloads)
    ├── InstallThread (Background installation)
    └── AppCard (Individual app display)
```

### **Dependencies:**
- `requests` - For downloading files
- `subprocess` - For running installers
- `threading` - For background operations
- `PyQt6` - For GUI components

### **Threading:**
```python
DownloadThread:
    - Downloads file in chunks
    - Emits progress signals
    - Supports cancellation

InstallThread:
    - Runs installer with silent args
    - Monitors process completion
    - Returns success/failure status
```

---

## 🎨 **Customization**

### **Adding New Apps:**

Edit `jarvis_appstore.py` and add to `APP_DATABASE`:

```python
{
    "name": "App Name",
    "version": "Latest",
    "size": "50 MB",
    "description": "What the app does",
    "icon": "🎯",  # Emoji icon
    "installer_url": "https://example.com/installer.exe",
    "installer_name": "installer.exe",
    "silent_install": "/S"  # Silent install arguments
}
```

### **Changing Colors:**

Modify `StoreColors` class:
```python
class StoreColors:
    BG = "#010d14"           # Background
    PRIMARY = "#00d4ff"      # Primary color
    GREEN = "#00ff88"        # Install buttons
    ACCENT = "#ff6b00"       # Accent color
```

---

## ⚠️ **Important Notes**

### **Safety:**
✅ All download links are from **official sources**
✅ No third-party or modified installers
✅ Silent install uses official parameters
✅ Downloads verified before installation

### **Permissions:**
⚠️ Some apps require **administrator privileges**
⚠️ Windows UAC may prompt for permission
⚠️ Antivirus may flag some installers

### **Network:**
🌐 Requires internet connection
🌐 Download speeds vary by file size
🌐 Large files (2GB+) may take time

### **Storage:**
💾 Ensure sufficient disk space
💾 Check app sizes before downloading
💾 Delete installers after installation if needed

---

## 🐛 **Troubleshooting**

### **Download Fails:**
1. Check internet connection
2. Verify URL is accessible
3. Try again (temporary server issues)
4. Check firewall/antivirus settings

### **Installation Fails:**
1. Run JARVIS as Administrator
2. Check if app is already installed
3. Verify silent install arguments
4. Check Windows event logs

### **App Not Showing:**
1. Refresh by closing and reopening App Store
2. Check if category tab is selected
3. Clear search bar
4. Verify app database entry

---

## 📊 **App Statistics**

- **Total Apps**: 80+
- **Categories**: 8
- **Games**: 5
- **Social Media**: 5
- **AI Tools**: 4
- **Productivity**: 4
- **Browsers**: 4
- **Media Players**: 4
- **Development**: 4
- **Utilities**: 4

---

## 🔮 **Future Enhancements**

Planned features:
- [ ] App updates notification
- [ ] Batch installation
- [ ] Download queue management
- [ ] App ratings and reviews
- [ ] User app submissions
- [ ] Portable apps support
- [ ] Auto-update installed apps
- [ ] App categories customization

---

## 📞 **Support**

If you encounter issues:
1. Check the JARVIS log panel for error messages
2. Verify `requests` library is installed: `pip install requests`
3. Ensure you have admin rights for installations
4. Check download URLs are still valid

---

## 🎉 **Enjoy Your Apps!**

The JARVIS App Store makes it **easy and fast** to get all your favorite software installed with just one click. No more searching the web for installers - everything is in one place!

**Happy installing!** 🚀

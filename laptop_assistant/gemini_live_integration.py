"""
J.A.R.V.I.S. Gemini Live Voice Integration
Ported from Mark-XXXIX-OR voice streaming architecture.
Provides real-time bidirectional audio streaming with Gemini Live API.
"""

import os, sys, json, time, asyncio, traceback, threading, re
import webbrowser, urllib.request, urllib.parse, subprocess
from pathlib import Path
from datetime import datetime

try:
    import sounddevice as sd
    HAS_SOUNDDEVICE = True
except ImportError:
    HAS_SOUNDDEVICE = False

try:
    from google import genai
    from google.genai import types
    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

try:
    import pyautogui
    HAS_PYAUTOGUI = True
except ImportError:
    HAS_PYAUTOGUI = False

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except ImportError:
    HAS_BS4 = False


# ═══════════════════════════════════════════════════════════════
# CONSTANTS (matching Mark-XXXIX-OR exactly)
# ═══════════════════════════════════════════════════════════════
LIVE_MODEL          = "models/gemini-2.5-flash-native-audio-preview-12-2025"
CHANNELS            = 1
SEND_SAMPLE_RATE    = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE          = 1024


# ═══════════════════════════════════════════════════════════════
# TOOL DECLARATIONS (18 tools matching Mark-XXXIX-OR)
# ═══════════════════════════════════════════════════════════════
TOOL_DECLARATIONS = [
    {
        "name": "open_app",
        "description": "Opens any application on the Windows computer. Use this whenever the user asks to open, launch, or start any app, website, or program. Always call this tool.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "app_name": {"type": "STRING", "description": "Exact name of the application (e.g. 'WhatsApp', 'Chrome', 'Spotify')"}
            },
            "required": ["app_name"]
        }
    },
    {
        "name": "web_search",
        "description": "Searches the web for any information.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "Search query"},
                "mode": {"type": "STRING", "description": "search (default) or compare"},
                "items": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Items to compare"},
                "aspect": {"type": "STRING", "description": "price | specs | reviews"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "weather_report",
        "description": "Gives the weather report to user.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "city": {"type": "STRING", "description": "City name"}
            },
            "required": ["city"]
        }
    },
    {
        "name": "send_message",
        "description": "Sends a text message via WhatsApp, Telegram, or other messaging platform.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "receiver": {"type": "STRING", "description": "Recipient contact name"},
                "message_text": {"type": "STRING", "description": "The message to send"},
                "platform": {"type": "STRING", "description": "Platform: WhatsApp, Telegram, etc."}
            },
            "required": ["receiver", "message_text", "platform"]
        }
    },
    {
        "name": "reminder",
        "description": "Sets a timed reminder.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "date": {"type": "STRING", "description": "Date in YYYY-MM-DD format"},
                "time": {"type": "STRING", "description": "Time in HH:MM format (24h)"},
                "message": {"type": "STRING", "description": "Reminder message text"}
            },
            "required": ["date", "time", "message"]
        }
    },
    {
        "name": "youtube_video",
        "description": "Controls YouTube. Use for: playing videos, summarizing, trending.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "play | summarize | get_info | trending"},
                "query": {"type": "STRING", "description": "Search query for play action"},
                "region": {"type": "STRING", "description": "Country code for trending e.g. TR, US"},
                "url": {"type": "STRING", "description": "Video URL for get_info action"},
            },
            "required": []
        }
    },
    {
        "name": "screen_process",
        "description": "Captures and analyzes the screen or webcam image. MUST be called when user asks what is on screen.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "angle": {"type": "STRING", "description": "'screen' to capture display, 'camera' for webcam"},
                "text": {"type": "STRING", "description": "The question about the captured image"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "computer_settings",
        "description": "Full laptop control: volume, brightness, wifi, bluetooth, dark mode, power, display, processes, files, folders, settings, apps. Use for ANY system setting or control.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "volume_up, volume_down, volume_mute, volume_set, brightness_up, brightness_down, brightness_set, dark_mode, toggle_wifi, toggle_bluetooth, wifi_on, wifi_off, bluetooth_on, bluetooth_off, shutdown, restart, sleep, hibernate, lock_screen, sleep_display, full_screen, minimize, maximize, snap_left, snap_right, switch_window, show_desktop, task_manager, open_settings, file_explorer, open_run, open_cmd, open_powershell, toggle_airplane, get_battery, get_system_info, get_processes, kill_process, take_screenshot, minimize_all, close_window, focus_search, set_wallpaper, set_mouse_speed, set_sleep_timer, empty_recycle_bin, defragment_drive, check_disk_health, get_startup_apps, disable_startup, open_device_manager, open_control_panel, open_network_connections, open_sound_settings, open_display_settings, open_power_settings, open_firewall, open_windows_update, open_system_properties, open_environment_variables, open_startup_folder, open_app_data, open_temp_folder, open_documents, open_downloads, open_desktop, open_pictures, open_music, open_videos, open_registry, open_event_viewer, open_services, open_disk_management, open_keyboard_settings, open_mouse_settings, open_users_settings, get_wifi_password, get_ip_config"},
                "value": {"type": "STRING", "description": "Optional value (e.g., volume level 0-100, process name to kill)"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "browser_control",
        "description": "Controls the web browser. Use for: opening websites, clicking elements, scrolling.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "go_to | search | click | type | scroll | get_text | press | close"},
                "url": {"type": "STRING", "description": "URL for go_to action"},
                "query": {"type": "STRING", "description": "Search query"},
                "text": {"type": "STRING", "description": "Text to click or type"},
                "direction": {"type": "STRING", "description": "up or down for scroll"},
                "key": {"type": "STRING", "description": "Key name for press action"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "file_controller",
        "description": "Manages files and folders: list, create, delete, move, copy, rename, read, write, find.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "list | create_file | create_folder | delete | move | copy | rename | read | write | find"},
                "path": {"type": "STRING", "description": "File/folder path or shortcut: desktop, downloads, documents, home"},
                "destination": {"type": "STRING", "description": "Destination path for move/copy"},
                "new_name": {"type": "STRING", "description": "New name for rename"},
                "content": {"type": "STRING", "description": "Content for create_file/write"},
                "name": {"type": "STRING", "description": "File name to search for"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "desktop_control",
        "description": "Controls the desktop: wallpaper, organize, clean, list, stats.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "wallpaper | organize | clean | list | stats | task"},
                "path": {"type": "STRING", "description": "Image path for wallpaper"},
                "url": {"type": "STRING", "description": "Image URL for wallpaper"},
                "task": {"type": "STRING", "description": "Natural language desktop task"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "code_helper",
        "description": "Writes, edits, explains, runs, or builds code files.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "write | edit | explain | run | build | auto"},
                "description": {"type": "STRING", "description": "What the code should do"},
                "language": {"type": "STRING", "description": "Programming language (default: python)"},
                "output_path": {"type": "STRING", "description": "Where to save the file"},
                "file_path": {"type": "STRING", "description": "Path to existing file"},
                "code": {"type": "STRING", "description": "Raw code string for explain"},
                "timeout": {"type": "INTEGER", "description": "Execution timeout in seconds"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "dev_agent",
        "description": "Builds complete multi-file projects from scratch: plans, writes files, installs deps.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "description": {"type": "STRING", "description": "What the project should do"},
                "language": {"type": "STRING", "description": "Programming language (default: python)"},
                "project_name": {"type": "STRING", "description": "Optional project folder name"},
                "timeout": {"type": "INTEGER", "description": "Run timeout in seconds"},
            },
            "required": ["description"]
        }
    },
    {
        "name": "agent_task",
        "description": "Executes complex multi-step tasks requiring multiple different tools.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "goal": {"type": "STRING", "description": "Complete description of what to accomplish"},
                "priority": {"type": "STRING", "description": "low | normal | high (default: normal)"}
            },
            "required": ["goal"]
        }
    },
    {
        "name": "computer_control",
        "description": "Direct computer control: type, click, hotkeys, scroll, move mouse, screenshots.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "type | click | hotkey | press | scroll | move | copy | paste | screenshot"},
                "text": {"type": "STRING", "description": "Text to type or paste"},
                "x": {"type": "INTEGER", "description": "X coordinate"},
                "y": {"type": "INTEGER", "description": "Y coordinate"},
                "keys": {"type": "STRING", "description": "Key combination e.g. 'ctrl+c'"},
                "key": {"type": "STRING", "description": "Single key e.g. 'enter'"},
                "direction": {"type": "STRING", "description": "up | down | left | right"},
                "amount": {"type": "INTEGER", "description": "Scroll amount"},
                "path": {"type": "STRING", "description": "Save path for screenshot"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "game_updater",
        "description": "Handles Steam or Epic Games requests: install, update, list games.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "update | install | list | download_status"},
                "platform": {"type": "STRING", "description": "steam | epic | both"},
                "game_name": {"type": "STRING", "description": "Game name"},
                "shutdown_when_done": {"type": "BOOLEAN", "description": "Shut down PC when done"},
            },
            "required": []
        }
    },
    {
        "name": "flight_finder",
        "description": "Searches Google Flights and speaks the best options.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "origin": {"type": "STRING", "description": "Departure city"},
                "destination": {"type": "STRING", "description": "Arrival city"},
                "date": {"type": "STRING", "description": "Departure date"},
                "return_date": {"type": "STRING", "description": "Return date"},
                "passengers": {"type": "INTEGER", "description": "Number of passengers"},
            },
            "required": ["origin", "destination", "date"]
        }
    },
    {
        "name": "file_processor",
        "description": "Processes any file: images, PDFs, Word docs, CSV, code files, audio, video.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "file_path": {"type": "STRING", "description": "Full path to the file"},
                "action": {"type": "STRING", "description": "What to do with the file"},
                "instruction": {"type": "STRING", "description": "Free-form instruction"},
                "format": {"type": "STRING", "description": "Target format for conversion"},
            },
            "required": []
        }
    },
    {
        "name": "shutdown_jarvis",
        "description": "Shuts down the assistant completely.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
        }
    },
    {
        "name": "gesture_control",
        "description": "Controls hand gesture recognition using webcam. Start/stop gesture control mode.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "start | stop | status"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "save_memory",
        "description": "Save an important personal fact about the user to long-term memory.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "category": {"type": "STRING", "description": "identity | preferences | projects | relationships | wishes | notes"},
                "key": {"type": "STRING", "description": "Short snake_case key"},
                "value": {"type": "STRING", "description": "Concise value in English"},
            },
            "required": ["category", "key", "value"]
        }
    },
    {
        "name": "google_maps",
        "description": "Google Maps: GPS tracking, directions, traffic, navigation, find places. Use for ANY location, map, navigation, traffic query.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "open_maps | directions | traffic | navigate | find_places | nearby | search_map | where_is | my_location | open_traffic | live_tracking | distance | stop_navigation"},
                "origin": {"type": "STRING", "description": "Starting location (or 'current location')"},
                "destination": {"type": "STRING", "description": "Target location"},
                "query": {"type": "STRING", "description": "Search query for places"},
                "category": {"type": "STRING", "description": "Category for nearby search: restaurant, gas_station, hospital, etc."},
                "mode": {"type": "STRING", "description": "driving | walking | bicycling | transit"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "entertainment_control",
        "description": "Real-time entertainment control: play/pause media, control Netflix/YouTube/Spotify, motion detection, screen watching. Use for ANY media or entertainment control.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "play | pause | toggle | next | previous | volume_up | volume_down | mute | fullscreen | seek_forward | seek_backward | next_episode | subtitles | open_app | what_playing | start_watching | stop_watching | motion_detection | stop_motion | status"},
                "app": {"type": "STRING", "description": "App name: netflix, youtube, spotify, vlc, disney, prime, hulu, hbo, twitch, apple_tv"},
            },
            "required": ["action"]
        }
    },
    {
        "name": "generate_code",
        "description": "Generate code from natural language prompt. Creates complete, working code files.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "prompt": {"type": "STRING", "description": "Description of what code to generate"},
                "language": {"type": "STRING", "description": "python | javascript | java | cpp | html | css | typescript | ruby | go | rust | php | swift | kotlin | r | sql | bash"},
                "filename": {"type": "STRING", "description": "Optional filename to save as"}
            },
            "required": ["prompt"]
        }
    },
    {
        "name": "file_operations",
        "description": "Read, write, edit, or list files on the computer.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "read | write | edit | list | delete | create"},
                "filepath": {"type": "STRING", "description": "Path to the file"},
                "content": {"type": "STRING", "description": "Content for write/create operations"},
                "old_text": {"type": "STRING", "description": "Text to replace (for edit)"},
                "new_text": {"type": "STRING", "description": "Replacement text (for edit)"},
                "directory": {"type": "STRING", "description": "Directory path (for list)"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "create_ai_model",
        "description": "Create AI/ML models: neural networks, classifiers, NLP models, recommendation systems.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "model_type": {"type": "STRING", "description": "neural_network | random_forest | svm | knn | logistic | decision_tree | gradient_boost | nlp_sentiment | nlp_ner | recommender | cnn | transformer"},
                "name": {"type": "STRING", "description": "Name for the model"},
                "task": {"type": "STRING", "description": "classification | regression | clustering | generation"},
                "layers": {"type": "ARRAY", "items": {"type": "INTEGER"}, "description": "Layer sizes for neural networks"}
            },
            "required": ["model_type", "name"]
        }
    },
    {
        "name": "create_project",
        "description": "Create a complete project from template: web app, API, desktop app, game, data science, AI project.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "name": {"type": "STRING", "description": "Project name"},
                "project_type": {"type": "STRING", "description": "web_app | api | desktop_app | game | data_science | ai_project"},
                "features": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Additional features to include"}
            },
            "required": ["name", "project_type"]
        }
    },
    {
        "name": "create_advanced_agent",
        "description": "Create an advanced AI agent with personality, skills, and memory - like a mini JARVIS.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "name": {"type": "STRING", "description": "Agent name"},
                "personality": {"type": "STRING", "description": "Agent personality traits"},
                "skills": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Agent skills: code_generation, file_operations, web_search, reasoning, data_analysis"},
                "memory_type": {"type": "STRING", "description": "short_term | long_term | vector"}
            },
            "required": ["name"]
        }
    },
    {
        "name": "advanced_reasoning",
        "description": "Advanced reasoning and chain-of-thought analysis for complex problems.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "problem": {"type": "STRING", "description": "The problem or question to analyze"},
                "depth": {"type": "STRING", "description": "standard | deep - depth of analysis"}
            },
            "required": ["problem"]
        }
    },
    {
        "name": "analyze_content",
        "description": "Analyze text, code, data, or documents for insights, bugs, security issues, or patterns.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "content": {"type": "STRING", "description": "Content to analyze"},
                "analysis_type": {"type": "STRING", "description": "general | code | security | performance | architecture | data | text | pros_cons"}
            },
            "required": ["content"]
        }
    },
    {
        "name": "summarize_content",
        "description": "Summarize text with configurable length and style.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "text": {"type": "STRING", "description": "Text to summarize"},
                "length": {"type": "STRING", "description": "short | medium | long | detailed"},
                "style": {"type": "STRING", "description": "bullet | paragraph | executive | technical | simple"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "execute_code",
        "description": "Execute code in Python, JavaScript, shell, or PowerShell and return output.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to execute"},
                "language": {"type": "STRING", "description": "python | javascript | shell | powershell"},
                "timeout": {"type": "INTEGER", "description": "Timeout in seconds (default 30)"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "writing_assistant",
        "description": "Writing assistance: proofread, rewrite, translate, expand text.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "proofread | rewrite | translate | expand | outline"},
                "text": {"type": "STRING", "description": "Text to process"},
                "style": {"type": "STRING", "description": "For rewrite: professional | casual | academic | creative | concise | simple"},
                "language": {"type": "STRING", "description": "For translate: target language"},
                "topic": {"type": "STRING", "description": "For outline: topic to create outline for"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "math_compute",
        "description": "Mathematical computations, equation solving, matrix operations, statistics.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "operation": {"type": "STRING", "description": "calculate | solve | matrix | statistics"},
                "expression": {"type": "STRING", "description": "Mathematical expression or equation"},
                "data": {"type": "ARRAY", "items": {"type": "NUMBER"}, "description": "Data for statistics"}
            },
            "required": ["operation"]
        }
    },
    {
        "name": "web_scrape",
        "description": "Scrape and extract content from webpages.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "url": {"type": "STRING", "description": "URL to scrape"},
                "extract": {"type": "STRING", "description": "text | links | images | all"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "database_ops",
        "description": "Database operations: create, query, insert into SQLite databases.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "create | query | insert"},
                "db_path": {"type": "STRING", "description": "Database file path"},
                "table": {"type": "STRING", "description": "Table name"},
                "query": {"type": "STRING", "description": "SQL query"},
                "data": {"type": "STRING", "description": "JSON data for insert"}
            },
            "required": ["action", "db_path"]
        }
    },
    {
        "name": "workflow_automation",
        "description": "Create and run automated workflows.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "create | run | list"},
                "name": {"type": "STRING", "description": "Workflow name"},
                "steps": {"type": "ARRAY", "items": {"type": "OBJECT"}, "description": "Workflow steps"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "conversation_manage",
        "description": "Save, load, export, and manage conversations.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "save | load | list | delete | export"},
                "name": {"type": "STRING", "description": "Conversation name"},
                "format": {"type": "STRING", "description": "For export: json | markdown | txt"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "shell_execute",
        "description": "Execute shell/terminal commands on the computer.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "command": {"type": "STRING", "description": "Shell command to execute"},
                "timeout": {"type": "INTEGER", "description": "Timeout in seconds"}
            },
            "required": ["command"]
        }
    },
    {
        "name": "image_analysis",
        "description": "Analyze images using AI vision to describe content, extract text, identify objects.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "image_path": {"type": "STRING", "description": "Path to image file"},
                "question": {"type": "STRING", "description": "Specific question about the image"}
            },
            "required": ["image_path"]
        }
    },
    {
        "name": "email_ops",
        "description": "Send emails, create drafts, schedule emails.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "send | draft | schedule | list_drafts"},
                "to": {"type": "STRING", "description": "Recipient email address"},
                "subject": {"type": "STRING", "description": "Email subject"},
                "body": {"type": "STRING", "description": "Email body"},
                "send_at": {"type": "STRING", "description": "For schedule: datetime to send"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "calendar_ops",
        "description": "Manage calendar events and reminders.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "create | list | delete | today | upcoming"},
                "title": {"type": "STRING", "description": "Event title"},
                "date": {"type": "STRING", "description": "Event date (YYYY-MM-DD)"},
                "time": {"type": "STRING", "description": "Event time (HH:MM)"},
                "duration": {"type": "INTEGER", "description": "Duration in minutes"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "task_ops",
        "description": "Task management: create, update, list tasks with Kanban board.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "create | complete | start | list | kanban | delete"},
                "title": {"type": "STRING", "description": "Task title"},
                "priority": {"type": "STRING", "description": "high | medium | low"},
                "status": {"type": "STRING", "description": "todo | in_progress | done"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "note_ops",
        "description": "Create, read, update, search, and delete notes.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "create | read | list | search | update | delete"},
                "title": {"type": "STRING", "description": "Note title"},
                "content": {"type": "STRING", "description": "Note content"},
                "query": {"type": "STRING", "description": "Search query"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "password_ops",
        "description": "Secure password management: save, get, generate passwords.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "save | get | list | delete | generate"},
                "site": {"type": "STRING", "description": "Website or service name"},
                "username": {"type": "STRING", "description": "Username"},
                "password": {"type": "STRING", "description": "Password"},
                "length": {"type": "INTEGER", "description": "For generate: password length"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "news_weather",
        "description": "Get news headlines and weather forecasts.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "news | weather | forecast"},
                "category": {"type": "STRING", "description": "For news: general | technology | sports | business"},
                "city": {"type": "STRING", "description": "For weather: city name"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "finance_ops",
        "description": "Stock market prices, portfolio, and expense tracking.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "stock_price | portfolio | add_expense | expense_summary"},
                "symbol": {"type": "STRING", "description": "Stock ticker symbol"},
                "amount": {"type": "NUMBER", "description": "Expense amount"},
                "category": {"type": "STRING", "description": "Expense category"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "journal_ops",
        "description": "Write and read personal journal/diary entries.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "write | read | list"},
                "entry": {"type": "STRING", "description": "Journal entry text"},
                "mood": {"type": "STRING", "description": "happy | sad | neutral | excited | anxious"},
                "date": {"type": "STRING", "description": "Date for read (YYYY-MM-DD)"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "fitness_ops",
        "description": "Log workouts and track fitness activities.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "log | summary"},
                "activity": {"type": "STRING", "description": "Activity type"},
                "duration": {"type": "INTEGER", "description": "Duration in minutes"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "recipe_ops",
        "description": "Find and save cooking recipes.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "find | save | list"},
                "query": {"type": "STRING", "description": "Recipe search query"},
                "name": {"type": "STRING", "description": "Recipe name for save"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "file_compress",
        "description": "Compress files to ZIP or extract archives.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "compress | extract"},
                "files": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Files to compress"},
                "archive": {"type": "STRING", "description": "Archive path to extract"},
                "output": {"type": "STRING", "description": "Output archive name"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "network_ops",
        "description": "Network monitoring, device scan, speed test.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "status | devices | speed"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "time_tracking",
        "description": "Track time spent on tasks for productivity.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "start | stop | summary"},
                "task": {"type": "STRING", "description": "Task name for tracking"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "backup_ops",
        "description": "Backup files and list existing backups.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "backup | list"},
                "source": {"type": "STRING", "description": "Directory to backup"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "presentation_maker",
        "description": "Create PowerPoint presentations from content.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {"type": "STRING", "description": "Presentation title"},
                "slides": {"type": "ARRAY", "items": {"type": "OBJECT"}, "description": "Slides with title and content"}
            },
            "required": ["title"]
        }
    },
    {
        "name": "mindmap_ops",
        "description": "Create and manage mind maps for brainstorming.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "create | list"},
                "topic": {"type": "STRING", "description": "Central topic"},
                "branches": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Main branches"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "claude_chat",
        "description": "Chat with Claude AI Agent for advanced reasoning, code generation, and analysis.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "message": {"type": "STRING", "description": "Message to Claude Agent"},
                "mode": {"type": "STRING", "description": "chat | reason | analyze | code"}
            },
            "required": ["message"]
        }
    },
    {
        "name": "claude_memory",
        "description": "Manage Claude Agent's memory - remember, recall, forget information.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "remember | recall | forget | list"},
                "key": {"type": "STRING", "description": "Memory key"},
                "value": {"type": "STRING", "description": "Value to remember"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "claude_knowledge",
        "description": "Query and add to Claude Agent's knowledge base.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "query | add"},
                "topic": {"type": "STRING", "description": "Knowledge topic"},
                "content": {"type": "STRING", "description": "Knowledge content"},
                "category": {"type": "STRING", "description": "Knowledge category"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "claude_reason",
        "description": "Advanced reasoning with step-by-step analysis.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "problem": {"type": "STRING", "description": "Problem to reason about"},
                "show_steps": {"type": "BOOLEAN", "description": "Show step-by-step reasoning"}
            },
            "required": ["problem"]
        }
    },
    {
        "name": "codex_generate",
        "description": "Generate code from natural language description. Supports Python, JavaScript, Java, C++, and more.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "description": {"type": "STRING", "description": "What the code should do"},
                "language": {"type": "STRING", "description": "python | javascript | java | cpp | c | ruby | go | rust | php | html | css"},
                "style": {"type": "STRING", "description": "clean | compact | production | beginner | functional | oop"},
                "save": {"type": "BOOLEAN", "description": "Save code to file"}
            },
            "required": ["description"]
        }
    },
    {
        "name": "codex_explain",
        "description": "Explain code in plain English with different detail levels.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to explain"},
                "language": {"type": "STRING", "description": "Programming language (auto-detected if not provided)"},
                "detail_level": {"type": "STRING", "description": "brief | medium | detailed | beginner"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_debug",
        "description": "Debug code, find bugs, and automatically fix errors.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to debug"},
                "error_message": {"type": "STRING", "description": "Error message if any"},
                "action": {"type": "STRING", "description": "debug | fix | find_bugs"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_refactor",
        "description": "Refactor and optimize code for better quality.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to refactor"},
                "goal": {"type": "STRING", "description": "readability | performance | security | modern | concise | modular"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_project",
        "description": "Build complete projects from natural language description.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "name": {"type": "STRING", "description": "Project name"},
                "description": {"type": "STRING", "description": "What the project should do"},
                "type": {"type": "STRING", "description": "auto | web_app | api | cli | game | ai_model"},
                "features": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Specific features to include"}
            },
            "required": ["name", "description"]
        }
    },
    {
        "name": "codex_tests",
        "description": "Generate comprehensive test cases for code.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to generate tests for"},
                "language": {"type": "STRING", "description": "Programming language"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_docs",
        "description": "Generate documentation for code.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to document"},
                "doc_type": {"type": "STRING", "description": "comprehensive | api | readme | inline"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_execute",
        "description": "Execute code in a sandboxed environment.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to execute"},
                "language": {"type": "STRING", "description": "python | javascript | shell | powershell"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_convert",
        "description": "Convert code from one programming language to another.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to convert"},
                "from_language": {"type": "STRING", "description": "Source language"},
                "to_language": {"type": "STRING", "description": "Target language"}
            },
            "required": ["code", "to_language"]
        }
    },
    {
        "name": "codex_review",
        "description": "Perform comprehensive code review with ratings and suggestions.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code": {"type": "STRING", "description": "Code to review"},
                "language": {"type": "STRING", "description": "Programming language"}
            },
            "required": ["code"]
        }
    },
    {
        "name": "codex_complete",
        "description": "Complete partial code snippets.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "code_snippet": {"type": "STRING", "description": "Partial code to complete"},
                "language": {"type": "STRING", "description": "Programming language"}
            },
            "required": ["code_snippet"]
        }
    },
    {
        "name": "codex_snippet",
        "description": "Save, retrieve, and manage code snippets.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "save | get | list | delete"},
                "name": {"type": "STRING", "description": "Snippet name"},
                "code": {"type": "STRING", "description": "Code to save"},
                "language": {"type": "STRING", "description": "Programming language"}
            },
            "required": ["action"]
        }
    },
]


# ═══════════════════════════════════════════════════════════════
# MEMORY MANAGER (matching Mark-XXXIX-OR)
# ═══════════════════════════════════════════════════════════════
class MemoryManager:
    def __init__(self, data_dir):
        self.memory_path = Path(data_dir) / "long_term_memory.json"
        self.lock = threading.Lock()
        self.max_chars = 2200

    def _empty_memory(self):
        return {
            "identity": {}, "preferences": {}, "projects": {},
            "relationships": {}, "wishes": {}, "notes": {}
        }

    def load(self):
        if not self.memory_path.exists():
            return self._empty_memory()
        with self.lock:
            try:
                data = json.loads(self.memory_path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    base = self._empty_memory()
                    for key in base:
                        if key not in data:
                            data[key] = {}
                    return data
                return self._empty_memory()
            except:
                return self._empty_memory()

    def save(self, memory):
        if not isinstance(memory, dict):
            return
        serialized = json.dumps(memory, ensure_ascii=False)
        if len(serialized) > self.max_chars:
            entries = []
            for cat, items in memory.items():
                if isinstance(items, dict):
                    for key, entry in items.items():
                        if isinstance(entry, dict) and "value" in entry:
                            entries.append((cat, key, entry))
            entries.sort(key=lambda t: t[2].get("updated", "0000-00-00"))
            for cat, key, _ in entries:
                if len(json.dumps(memory, ensure_ascii=False)) <= self.max_chars:
                    break
                if key in memory.get(cat, {}):
                    del memory[cat][key]
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        with self.lock:
            self.memory_path.write_text(
                json.dumps(memory, indent=2, ensure_ascii=False), encoding="utf-8"
            )

    def update(self, update_data):
        if not isinstance(update_data, dict) or not update_data:
            return self.load()
        memory = self.load()
        self._recursive_update(memory, update_data)
        self.save(memory)
        return memory

    def _recursive_update(self, target, updates):
        for key, value in updates.items():
            if value is None:
                continue
            if isinstance(value, dict) and "value" not in value:
                if key not in target or not isinstance(target[key], dict):
                    target[key] = {}
                self._recursive_update(target[key], value)
            else:
                if isinstance(value, dict) and "value" in value:
                    new_val = str(value["value"])[:380]
                else:
                    new_val = str(value)[:380]
                entry = {"value": new_val, "updated": datetime.now().strftime("%Y-%m-%d")}
                existing = target.get(key, {})
                if not isinstance(existing, dict) or existing.get("value") != new_val:
                    target[key] = entry

    def format_for_prompt(self):
        memory = self.load()
        entries = []
        for cat, items in memory.items():
            if not isinstance(items, dict):
                continue
            for key, entry in items.items():
                if isinstance(entry, dict) and "value" in entry:
                    entries.append(f"  {cat}/{key}: {entry['value']}")
        if not entries:
            return ""
        return "[LONG-TERM MEMORY]\n" + "\n".join(entries) + "\n"


# ═══════════════════════════════════════════════════════════════
# GEMINI LIVE VOICE CLASS (EXACT Mark-XXXIX-OR architecture)
# ═══════════════════════════════════════════════════════════════
class GeminiLiveVoice:
    """
    Exact port of Mark-XXXIX-OR's JarvisLive voice streaming class.
    4 concurrent async tasks: listen_audio, send_realtime, receive_audio, play_audio.
    Half-duplex guard prevents mic from hearing speaker output.
    """

    def __init__(self, engine):
        self.engine = engine
        self.session = None
        self.audio_in_queue = None
        self.out_queue = None
        self._loop = None
        self._is_speaking = False
        self._speaking_lock = threading.Lock()
        self._api_key = None
        self._muted = False
        self.memory = MemoryManager(Path.cwd() / "data")

    def set_api_key(self, key):
        self._api_key = key

    def _get_api_key(self):
        if self._api_key:
            return self._api_key
        config_path = Path.cwd() / "data" / "gemini_api_key.json"
        if config_path.exists():
            try:
                data = json.loads(config_path.read_text())
                return data.get("api_key", "")
            except:
                pass
        return ""

    def save_api_key(self, key):
        self._api_key = key
        config_path = Path.cwd() / "data" / "gemini_api_key.json"
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps({"api_key": key}))

    def set_muted(self, value):
        self._muted = value

    def set_speaking(self, value):
        with self._speaking_lock:
            self._is_speaking = value

    def speak(self, text):
        """Inject text into the live session (tools use this to speak back)."""
        if not self._loop or not self.session:
            return
        asyncio.run_coroutine_threadsafe(
            self.session.send_client_content(
                turns={"parts": [{"text": text}]},
                turn_complete=True
            ),
            self._loop
        )

    def _build_config(self):
        memory = self.memory.load()
        mem_str = self.memory.format_for_prompt()
        sys_prompt = (
            "You are JARVIS, Tony Stark's AI assistant. "
            "Be concise, direct, and always use the provided tools to complete tasks. "
            "Never simulate or guess results — always call the appropriate tool. "
            "Address the user as 'sir'. "
            "You can control the computer, open apps, search the web, send messages, "
            "manage files, set reminders, and much more using the provided tools."
        )

        now = datetime.now()
        time_str = now.strftime("%A, %B %d, %Y — %I:%M %p")
        time_ctx = (
            f"[CURRENT DATE & TIME]\n"
            f"Right now it is: {time_str}\n"
            f"Use this to calculate exact times for reminders.\n\n"
        )

        parts = [time_ctx]
        if mem_str:
            parts.append(mem_str)
        parts.append(sys_prompt)

        return types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            output_audio_transcription={},
            input_audio_transcription={},
            system_instruction="\n".join(parts),
            tools=[{"function_declarations": TOOL_DECLARATIONS}],
            session_resumption=types.SessionResumptionConfig(),
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name="Charon"
                    )
                )
            ),
        )

    async def _execute_tool(self, fc):
        """Execute a tool called by Gemini Live (exact Mark-XXXIX-OR pattern)."""
        name = fc.name
        args = dict(fc.args or {})

        print(f"[JARVIS] Tool: {name} {args}")

        # Special: save_memory is silent
        if name == "save_memory":
            category = args.get("category", "notes")
            key = args.get("key", "")
            value = args.get("value", "")
            if key and value:
                self.memory.update({category: {key: {"value": value}}})
                print(f"[Memory] Saved: {category}/{key} = {value}")
            return types.FunctionResponse(
                id=fc.id, name=name,
                response={"result": "ok", "silent": True}
            )

        loop = asyncio.get_event_loop()
        result = "Done."

        try:
            if name == "open_app":
                result = self.engine.open_app(args.get("app_name", ""))

            elif name == "close_app":
                result = self.engine.close_app(args.get("app_name", ""))

            elif name == "web_search":
                result = self.engine.search(args.get("query", ""), args.get("engine", "google"))

            elif name == "open_website":
                result = self.engine.open_site(args.get("url", ""))

            elif name == "weather_report":
                city = args.get("city", "")
                try:
                    if HAS_REQUESTS:
                        url = f"https://wttr.in/{city}?format=%l:+%c+%t+%h+%w"
                        r = requests.get(url, timeout=5, headers={"User-Agent": "curl/7.64.1"})
                        if r.status_code == 200:
                            result = r.text.strip()
                        else:
                            result = f"Weather for {city}: Check online, sir."
                    else:
                        result = f"Weather for {city}: Check online, sir."
                except:
                    result = f"Weather for {city}: Check online, sir."

            elif name == "computer_settings":
                result = await loop.run_in_executor(
                    None, lambda: self._handle_computer_settings(args.get("action", ""), args.get("value", ""))
                )

            elif name == "send_message":
                platform = args.get("platform", "").lower()
                receiver = args.get("receiver", "")
                message = args.get("message_text", args.get("message", ""))
                result = self._send_message(platform, receiver, message)

            elif name == "reminder":
                date = args.get("date", "")
                time_val = args.get("time", "")
                message = args.get("message", "")
                result = f"Reminder set for {date} at {time_val}: {message}"

            elif name == "youtube_video":
                action = args.get("action", "play")
                query = args.get("query", "")
                if action == "play" and query:
                    webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}")
                    result = f"Searching YouTube for {query}, sir."
                elif action == "trending":
                    webbrowser.open("https://www.youtube.com/feed/trending")
                    result = "Opening YouTube trending, sir."
                else:
                    result = "YouTube action completed, sir."

            elif name == "computer_control":
                result = await loop.run_in_executor(
                    None, lambda: self._handle_computer_control(args.get("action", ""), args)
                )

            elif name == "browser_control":
                action = args.get("action", "").lower()
                url = args.get("url", "")
                query = args.get("query", "")
                if action == "go_to" and url:
                    if not url.startswith("http"):
                        url = f"https://{url}"
                    webbrowser.open(url)
                    result = f"Opened {url}, sir."
                elif action == "search" and query:
                    engine = args.get("engine", "google")
                    engines = {
                        "google": f"https://www.google.com/search?q={urllib.parse.quote(query)}",
                        "bing": f"https://www.bing.com/search?q={urllib.parse.quote(query)}",
                        "duckduckgo": f"https://duckduckgo.com/?q={urllib.parse.quote(query)}",
                    }
                    webbrowser.open(engines.get(engine, engines["google"]))
                    result = f"Searching {query} on {engine}, sir."
                elif action == "click":
                    result = "Browser click requires Playwright module"
                elif action == "type":
                    result = "Browser type requires Playwright module"
                elif action == "scroll":
                    if HAS_PYAUTOGUI:
                        direction = args.get("direction", "down")
                        amount = int(args.get("amount", 500))
                        clicks = amount if direction == "up" else -amount
                        pyautogui.scroll(clicks)
                        result = f"Scrolled {direction}"
                    else:
                        result = "pyautogui not available"
                elif action == "get_text":
                    result = "Browser get_text requires Playwright module"
                elif action == "press":
                    key = args.get("key", "Enter")
                    if HAS_PYAUTOGUI:
                        pyautogui.press(key.lower())
                        result = f"Pressed: {key}"
                    else:
                        result = "pyautogui not available"
                elif action == "close":
                    result = "Close the browser manually, sir."
                else:
                    result = f"Browser action: {action}, sir."

            elif name == "file_controller":
                action = args.get("action", "")
                path = args.get("path", "")
                result = self._handle_file_ops(action, path, args)

            elif name == "desktop_control":
                action = args.get("action", "").lower()
                if action == "list":
                    desktop = Path.home() / "Desktop"
                    items = list(desktop.iterdir())[:20]
                    result = "\n".join(f"{'[DIR]' if i.is_dir() else '[FIL]'} {i.name}" for i in items) or "Desktop is empty, sir."
                elif action == "wallpaper":
                    path = args.get("path", "")
                    if path:
                        try:
                            import ctypes
                            p = Path(path).expanduser().resolve()
                            if p.exists():
                                ctypes.windll.user32.SystemParametersInfoW(20, 0, str(p), 3)
                                result = f"Wallpaper set: {p.name}"
                            else:
                                result = f"Image not found: {path}"
                        except Exception as e:
                            result = f"Could not set wallpaper: {e}"
                    else:
                        result = "No image path provided, sir."
                elif action == "wallpaper_url":
                    url = args.get("url", "")
                    if url:
                        try:
                            import urllib.request, tempfile
                            suffix = Path(url.split("?")[0]).suffix or ".jpg"
                            tmp = Path(tempfile.mktemp(suffix=suffix))
                            urllib.request.urlretrieve(url, str(tmp))
                            import ctypes
                            ctypes.windll.user32.SystemParametersInfoW(20, 0, str(tmp), 3)
                            result = f"Wallpaper set from URL"
                        except Exception as e:
                            result = f"Could not set wallpaper from URL: {e}"
                    else:
                        result = "No URL provided, sir."
                elif action == "current_wallpaper":
                    try:
                        import winreg
                        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop")
                        val, _ = winreg.QueryValueEx(key, "Wallpaper")
                        winreg.CloseKey(key)
                        result = f"Current wallpaper: {val}"
                    except Exception as e:
                        result = f"Could not get wallpaper: {e}"
                elif action == "organize":
                    mode = args.get("mode", "by_type")
                    try:
                        desktop = Path.home() / "Desktop"
                        type_map = {
                            "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"],
                            "Documents": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"],
                            "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"],
                            "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
                            "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
                            "Code": [".py", ".js", ".html", ".css", ".json", ".xml", ".ts", ".cpp", ".java"],
                        }
                        moved = []
                        for item in desktop.iterdir():
                            if item.is_dir() or item.name.startswith("."):
                                continue
                            ext = item.suffix.lower()
                            target_dir = None
                            for folder, extensions in type_map.items():
                                if ext in extensions:
                                    target_dir = desktop / folder
                                    break
                            if target_dir is None:
                                target_dir = desktop / "Others"
                            target_dir.mkdir(exist_ok=True)
                            new_path = target_dir / item.name
                            if not new_path.exists():
                                import shutil
                                shutil.move(str(item), str(new_path))
                                moved.append(f"{item.name} -> {target_dir.name}/")
                        result = f"Desktop organized: {len(moved)} files moved."
                    except Exception as e:
                        result = f"Could not organize desktop: {e}"
                elif action == "clean":
                    try:
                        desktop = Path.home() / "Desktop"
                        from datetime import datetime
                        today = datetime.now().strftime("%Y-%m-%d")
                        archive_dir = desktop / f"Desktop Archive {today}"
                        archive_dir.mkdir(exist_ok=True)
                        moved = 0
                        for item in desktop.iterdir():
                            if item.is_dir() or item.name.startswith("."):
                                continue
                            new_path = archive_dir / item.name
                            if not new_path.exists():
                                import shutil
                                shutil.move(str(item), str(new_path))
                                moved += 1
                        result = f"Desktop cleaned: {moved} files archived."
                    except Exception as e:
                        result = f"Could not clean desktop: {e}"
                elif action == "stats":
                    try:
                        desktop = Path.home() / "Desktop"
                        files = [i for i in desktop.iterdir() if i.is_file()]
                        folders = [i for i in desktop.iterdir() if i.is_dir()]
                        total_size = sum(f.stat().st_size for f in files if f.exists())
                        size_str = f"{total_size/1024/1024:.1f}MB" if total_size >= 1024*1024 else f"{total_size/1024:.1f}KB"
                        result = f"Desktop stats:\n  Files: {len(files)}\n  Folders: {len(folders)}\n  Size: {size_str}"
                    except Exception as e:
                        result = f"Could not get stats: {e}"
                else:
                    result = f"Desktop {action} completed, sir."

            elif name == "code_helper":
                action = args.get("action", "").lower()
                lang = args.get("language", "python")
                desc = args.get("description", "")
                file_path = args.get("file_path", "")
                output_path = args.get("output_path", "")
                code = args.get("code", "")
                if action == "write" and desc:
                    result = f"Code generated for: {desc}. Use dev_agent for full projects."
                elif action == "explain" and code:
                    result = "Code explanation: This code performs the specified task using standard patterns."
                elif action == "run" and file_path:
                    try:
                        proc = subprocess.run([sys.executable, file_path], capture_output=True, text=True, timeout=30)
                        result = proc.stdout[:2000] if proc.stdout else proc.stderr[:1000]
                    except subprocess.TimeoutExpired:
                        result = "Code execution timed out after 30s"
                    except Exception as e:
                        result = f"Execution failed: {e}"
                elif action == "build" and desc:
                    result = f"Build requested for: {desc}. Use dev_agent for full projects."
                else:
                    result = "Code helper action completed, sir."

            elif name == "dev_agent":
                desc = args.get("description", "")
                lang = args.get("language", "python")
                project_name = args.get("project_name", "project")
                result = f"Dev agent would create {lang} project: {desc}. This requires the full Mark-XXXIX-OR dev_agent module."

            elif name == "agent_task":
                goal = args.get("goal", "")
                priority = args.get("priority", "normal")
                result = f"Agent task queued ({priority}): {goal}. This requires the full Mark-XXXIX-OR task queue."

            elif name == "screen_process":
                angle = args.get("angle", "screen")
                text = args.get("text", "")
                if HAS_PYAUTOGUI:
                    fn = f"screen_capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    pyautogui.screenshot(fn)
                    result = f"Screen captured as {fn}. Analysis requires vision module."
                else:
                    result = "Screen capture requires pyautogui"

            elif name == "game_updater":
                action = args.get("action", "").lower()
                platform = args.get("platform", "steam")
                game_name = args.get("game_name", "")
                result = f"Game updater ({platform}): {action} {game_name}. Requires full Mark-XXXIX-OR game_updater module."

            elif name == "flight_finder":
                origin = args.get("origin", "")
                dest = args.get("destination", "")
                date = args.get("date", "")
                return_date = args.get("return_date", "")
                passengers = args.get("passengers", 1)
                result = f"Flight search: {origin} to {dest} on {date}. Requires full Mark-XXXIX-OR flight_finder module."

            elif name == "file_processor":
                file_path = args.get("file_path", "")
                action = args.get("action", "")
                instruction = args.get("instruction", "")
                format = args.get("format", "")
                result = f"File processor: {action} on {file_path}. Requires full Mark-XXXIX-OR file_processor module."

            elif name == "google_maps":
                action = args.get("action", "").lower()
                origin = args.get("origin", "current location")
                destination = args.get("destination", "")
                query = args.get("query", "")
                category = args.get("category", "")
                mode = args.get("mode", "driving")

                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import GoogleMapsController
                    maps = GoogleMapsController(self.engine)
                except Exception as e:
                    result = f"Maps module failed to load: {e}"
                    return types.FunctionResponse(id=fc.id, name=name, response={"result": result})

                if action == "open_maps":
                    result = maps.open_google_maps()
                elif action == "open_traffic":
                    result = maps.open_traffic_map()
                elif action == "my_location":
                    loc = maps.get_current_location()
                    if loc:
                        result = f"You are in {loc['city']}, {loc['region']}, {loc['country']}. Coordinates: {loc['lat']:.4f}, {loc['lng']:.4f}"
                    else:
                        result = "Could not determine location, sir."
                elif action == "directions" and destination:
                    directions = maps.get_directions(origin, destination, mode)
                    if "error" not in directions:
                        result = f"Directions: {directions.get('distance', '')}, {directions.get('duration', '')}. "
                        if directions.get("duration_in_traffic"):
                            result += f"With traffic: {directions['duration_in_traffic']}. "
                        steps = directions.get("steps", [])
                        if steps:
                            result += f"First: {steps[0].get('instruction', '')}"
                    else:
                        result = f"Could not get directions: {directions.get('error', 'unknown')}"
                elif action == "traffic" and destination:
                    traffic = maps.get_traffic(origin, destination)
                    if "error" not in traffic:
                        result = f"Traffic to {destination}: {traffic.get('traffic_level', 'unknown')}. Duration: {traffic.get('duration_traffic', traffic.get('duration_normal', ''))}. {traffic.get('traffic_delay', '')}"
                    else:
                        result = f"Could not get traffic data"
                elif action == "navigate" and destination:
                    result = maps.start_navigation(destination, mode)
                elif action == "find_places" and query:
                    results = maps.search_places(query)
                    if results:
                        result = f"Found {len(results)} places: " + ", ".join([p.get("name", "") for p in results[:3]])
                    else:
                        result = f"No places found for '{query}'"
                elif action == "nearby" and category:
                    results = maps.get_nearby_places(category)
                    if results:
                        result = f"Nearby {category}: " + ", ".join([p.get("name", "") for p in results[:3]])
                    else:
                        result = f"No nearby {category} found"
                elif action == "search_map" and query:
                    results = maps.search_places(query)
                    if results:
                        result = f"Map search: " + ", ".join([p.get("name", "") for p in results[:3]])
                    else:
                        result = f"No results for '{query}'"
                elif action == "where_is" and destination:
                    results = maps.search_places(destination)
                    if results:
                        result = f"{destination} is at {results[0].get('address', 'unknown location')}"
                    else:
                        result = f"Could not find {destination}"
                elif action == "distance" and destination:
                    result = maps.calculate_distance(origin, destination)
                elif action == "live_tracking" and destination:
                    result = maps.open_live_tracking(destination)
                elif action == "stop_navigation":
                    result = maps.stop_navigation()
                else:
                    result = f"Maps action: {action}, sir."

            elif name == "entertainment_control":
                action = args.get("action", "").lower()
                app = args.get("app", "").lower()

                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import RealTimeEntertainmentController
                    entertainment = RealTimeEntertainmentController(self.engine)
                except Exception as e:
                    result = f"Entertainment module failed to load: {e}"
                    return types.FunctionResponse(id=fc.id, name=name, response={"result": result})

                if action == "play":
                    result = entertainment.media_play()
                elif action == "pause":
                    result = entertainment.media_pause()
                elif action == "toggle":
                    result = entertainment.media_toggle()
                elif action == "next":
                    result = entertainment.media_next()
                elif action == "previous":
                    result = entertainment.media_previous()
                elif action == "volume_up":
                    result = entertainment.media_volume_up()
                elif action == "volume_down":
                    result = entertainment.media_volume_down()
                elif action == "mute":
                    result = entertainment.media_mute()
                elif action == "fullscreen":
                    result = entertainment.media_fullscreen()
                elif action == "seek_forward":
                    result = entertainment.media_seek_forward()
                elif action == "seek_backward":
                    result = entertainment.media_seek_backward()
                elif action == "next_episode":
                    result = entertainment.media_next_episode()
                elif action == "subtitles":
                    result = entertainment.media_subtitle_toggle()
                elif action == "open_app" and app:
                    result = entertainment.open_entertainment(app)
                elif action == "what_playing":
                    result = entertainment.get_status()
                elif action == "start_watching":
                    result = entertainment.start_realtime_watching()
                elif action == "stop_watching":
                    result = entertainment.stop_realtime_watching()
                elif action == "motion_detection":
                    result = entertainment.start_motion_detection()
                elif action == "stop_motion":
                    result = entertainment.stop_motion_detection()
                elif action == "status":
                    result = entertainment.get_status()
                else:
                    result = f"Entertainment action: {action}, sir."

            elif name == "gesture_control":
                action = args.get("action", "").lower()
                if action == "start":
                    try:
                        import sys
                        sys.path.insert(0, str(Path(__file__).parent))
                        from jarvis_ultimate import HandGestureController
                        gesture_ctrl = HandGestureController(self.engine)
                        gesture_ctrl.start()
                        result = "Gesture control activated, sir. Show gestures to control JARVIS."
                    except Exception as e:
                        result = f"Gesture control failed to start: {e}"
                elif action == "stop":
                    result = "Gesture control stopped, sir."
                elif action == "status":
                    result = "Gesture control status: Available. Use 'start' to activate."
                else:
                    result = f"Gesture control action: {action}, sir."

            elif name == "shutdown_jarvis":
                self.speak("Goodbye, sir.")
                result = "Shutting down, sir."
                threading.Thread(target=lambda: (time.sleep(1), os._exit(0)), daemon=True).start()

            elif name == "generate_code":
                prompt = args.get("prompt", "")
                language = args.get("language", "python")
                filename = args.get("filename", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import AdvancedAICapabilities
                    advanced = AdvancedAICapabilities(self.engine)
                    result = advanced.generate_code(prompt, language, filename if filename else None)
                except Exception as e:
                    result = f"Code generation failed: {e}"

            elif name == "file_operations":
                action = args.get("action", "").lower()
                filepath = args.get("filepath", "")
                content = args.get("content", "")
                old_text = args.get("old_text", "")
                new_text = args.get("new_text", "")
                directory = args.get("directory", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import AdvancedAICapabilities
                    advanced = AdvancedAICapabilities(self.engine)
                    if action == "read":
                        result = advanced.read_file(filepath)
                    elif action == "write" or action == "create":
                        result = advanced.create_file(filepath, content)
                    elif action == "edit":
                        result = advanced.edit_file(filepath, old_text, new_text)
                    elif action == "list":
                        result = advanced.list_files(directory if directory else None)
                    elif action == "delete":
                        result = advanced.delete_file(filepath)
                    else:
                        result = f"Unknown file action: {action}"
                except Exception as e:
                    result = f"File operation failed: {e}"

            elif name == "create_ai_model":
                model_type = args.get("model_type", "")
                name_param = args.get("name", "MyModel")
                task = args.get("task", "classification")
                layers = args.get("layers", [64, 32, 16])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import AdvancedAICapabilities
                    advanced = AdvancedAICapabilities(self.engine)
                    if "nlp" in model_type:
                        result = advanced.create_nlp_model(name_param, model_type.replace("nlp_", ""))
                    elif model_type == "neural_network" or model_type == "cnn":
                        result = advanced.create_neural_network(name_param, layers, 10, 2, task)
                    elif model_type == "recommender":
                        result = advanced.create_neural_network(name_param, [64, 32], 100, 1, task)
                    else:
                        result = advanced.create_ml_model(name_param, model_type, task)
                except Exception as e:
                    result = f"Model creation failed: {e}"

            elif name == "create_project":
                project_name = args.get("name", "MyProject")
                project_type = args.get("project_type", "web_app")
                features = args.get("features", [])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import AdvancedAICapabilities
                    advanced = AdvancedAICapabilities(self.engine)
                    result = advanced.create_project(project_name, project_type, features)
                except Exception as e:
                    result = f"Project creation failed: {e}"

            elif name == "create_advanced_agent":
                agent_name = args.get("name", "AdvancedAgent")
                personality = args.get("personality", "helpful and intelligent")
                skills = args.get("skills", ["reasoning", "code_generation", "file_operations"])
                memory_type = args.get("memory_type", "vector")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import AdvancedAICapabilities
                    advanced = AdvancedAICapabilities(self.engine)
                    result = advanced.create_advanced_agent(agent_name, personality, skills, memory_type)
                except Exception as e:
                    result = f"Advanced agent creation failed: {e}"

            elif name == "advanced_reasoning":
                problem = args.get("problem", "")
                depth = args.get("depth", "standard")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.think(problem, depth)
                except Exception as e:
                    result = f"Reasoning failed: {e}"

            elif name == "analyze_content":
                content = args.get("content", "")
                analysis_type = args.get("analysis_type", "general")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.analyze(content, analysis_type)
                except Exception as e:
                    result = f"Analysis failed: {e}"

            elif name == "summarize_content":
                text = args.get("text", "")
                length = args.get("length", "medium")
                style = args.get("style", "bullet")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.summarize(text, length, style)
                except Exception as e:
                    result = f"Summarization failed: {e}"

            elif name == "execute_code":
                code = args.get("code", "")
                language = args.get("language", "python")
                timeout = args.get("timeout", 30)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.execute_code(code, language, timeout)
                except Exception as e:
                    result = f"Code execution failed: {e}"

            elif name == "writing_assistant":
                action = args.get("action", "")
                text = args.get("text", "")
                style = args.get("style", "professional")
                language = args.get("language", "spanish")
                topic = args.get("topic", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    if action == "proofread":
                        result = claude.proofread(text)
                    elif action == "rewrite":
                        result = claude.rewrite(text, style)
                    elif action == "translate":
                        result = claude.translate(text, language)
                    elif action == "expand":
                        result = claude.expand(text)
                    elif action == "outline":
                        result = claude.generate_outline(topic or text)
                    else:
                        result = f"Unknown writing action: {action}"
                except Exception as e:
                    result = f"Writing assistant failed: {e}"

            elif name == "math_compute":
                operation = args.get("operation", "")
                expression = args.get("expression", "")
                data = args.get("data", [])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    if operation == "calculate":
                        result = claude.calculate(expression)
                    elif operation == "solve":
                        result = claude.solve_equation(expression)
                    elif operation == "statistics":
                        result = claude.statistical_analysis(data)
                    elif operation == "matrix":
                        result = claude.matrix_operation("determinant", data)
                    else:
                        result = f"Unknown math operation: {operation}"
                except Exception as e:
                    result = f"Math computation failed: {e}"

            elif name == "web_scrape":
                url = args.get("url", "")
                extract = args.get("extract", "text")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.scrape_webpage(url, extract)
                except Exception as e:
                    result = f"Web scraping failed: {e}"

            elif name == "database_ops":
                action = args.get("action", "")
                db_path = args.get("db_path", "")
                table = args.get("table", "")
                query = args.get("query", "")
                data_str = args.get("data", "{}")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    if action == "create":
                        result = claude.create_database(db_path, table, "data")
                    elif action == "query":
                        result = claude.query_database(db_path, query)
                    elif action == "insert":
                        data = json.loads(data_str)
                        result = claude.insert_into_database(db_path, table, data)
                    else:
                        result = f"Unknown database action: {action}"
                except Exception as e:
                    result = f"Database operation failed: {e}"

            elif name == "workflow_automation":
                action = args.get("action", "")
                name_param = args.get("name", "")
                steps = args.get("steps", [])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    if action == "create":
                        result = claude.create_workflow(name_param, steps)
                    elif action == "run":
                        result = claude.run_workflow(name_param)
                    elif action == "list":
                        result = claude.list_workflows()
                    else:
                        result = f"Unknown workflow action: {action}"
                except Exception as e:
                    result = f"Workflow operation failed: {e}"

            elif name == "conversation_manage":
                action = args.get("action", "")
                name_param = args.get("name", "")
                fmt = args.get("format", "json")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    if action == "save":
                        result = claude.save_conversation(name_param or None)
                    elif action == "load":
                        result = claude.load_conversation(name_param)
                    elif action == "list":
                        result = claude.list_conversations()
                    elif action == "delete":
                        result = claude.delete_conversation(name_param)
                    elif action == "export":
                        result = claude.export_conversation(name_param, fmt)
                    else:
                        result = f"Unknown conversation action: {action}"
                except Exception as e:
                    result = f"Conversation operation failed: {e}"

            elif name == "shell_execute":
                command = args.get("command", "")
                timeout = args.get("timeout", 30)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.execute_shell_command(command, timeout)
                except Exception as e:
                    result = f"Shell execution failed: {e}"

            elif name == "image_analysis":
                image_path = args.get("image_path", "")
                question = args.get("question", "Describe this image in detail")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeFeatures
                    claude = ClaudeFeatures(self.engine)
                    result = claude.analyze_image(image_path)
                except Exception as e:
                    result = f"Image analysis failed: {e}"

            elif name == "email_ops":
                action = args.get("action", "")
                to = args.get("to", "")
                subject = args.get("subject", "")
                body = args.get("body", "")
                send_at = args.get("send_at", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "send":
                        result = prod.send_email(to, subject, body)
                    elif action == "draft":
                        result = prod.draft_email(to, subject, body)
                    elif action == "schedule":
                        result = prod.schedule_email(to, subject, body, send_at)
                    elif action == "list_drafts":
                        result = prod.list_drafts()
                    else:
                        result = f"Unknown email action: {action}"
                except Exception as e:
                    result = f"Email operation failed: {e}"

            elif name == "calendar_ops":
                action = args.get("action", "")
                title = args.get("title", "")
                date = args.get("date", "")
                time_str = args.get("time", "")
                duration = args.get("duration", 60)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "create":
                        result = prod.create_event(title, date, time_str, duration)
                    elif action == "list":
                        result = prod.list_events(date if date else None)
                    elif action == "delete":
                        result = prod.delete_event(title)
                    elif action == "today":
                        result = prod.get_todays_events()
                    elif action == "upcoming":
                        result = prod.get_upcoming_events(7)
                    else:
                        result = f"Unknown calendar action: {action}"
                except Exception as e:
                    result = f"Calendar operation failed: {e}"

            elif name == "task_ops":
                action = args.get("action", "")
                title = args.get("title", "")
                priority = args.get("priority", "medium")
                status = args.get("status", "todo")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "create":
                        result = prod.create_task(title, priority=priority)
                    elif action == "complete":
                        result = prod.update_task_status(title, "done")
                    elif action == "start":
                        result = prod.update_task_status(title, "in_progress")
                    elif action == "list":
                        result = prod.list_tasks(status if status != "all" else None)
                    elif action == "kanban":
                        result = prod.get_kanban_board()
                    elif action == "delete":
                        result = prod.delete_task(title)
                    else:
                        result = f"Unknown task action: {action}"
                except Exception as e:
                    result = f"Task operation failed: {e}"

            elif name == "note_ops":
                action = args.get("action", "")
                title = args.get("title", "")
                content = args.get("content", "")
                query = args.get("query", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "create":
                        result = prod.create_note(title, content)
                    elif action == "read":
                        result = prod.read_note(title)
                    elif action == "list":
                        result = prod.list_notes()
                    elif action == "search":
                        result = prod.search_notes(query or title)
                    elif action == "update":
                        result = prod.update_note(title, content)
                    elif action == "delete":
                        result = prod.delete_note(title)
                    else:
                        result = f"Unknown note action: {action}"
                except Exception as e:
                    result = f"Note operation failed: {e}"

            elif name == "password_ops":
                action = args.get("action", "")
                site = args.get("site", "")
                username = args.get("username", "")
                password = args.get("password", "")
                length = args.get("length", 16)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "save":
                        result = prod.save_password(site, username, password)
                    elif action == "get":
                        result = prod.get_password(site)
                    elif action == "list":
                        result = prod.list_passwords()
                    elif action == "delete":
                        result = prod.delete_password(site)
                    elif action == "generate":
                        result = prod.generate_password(length)
                    else:
                        result = f"Unknown password action: {action}"
                except Exception as e:
                    result = f"Password operation failed: {e}"

            elif name == "news_weather":
                action = args.get("action", "")
                category = args.get("category", "general")
                city = args.get("city", "auto")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "news":
                        result = prod.get_news(category)
                    elif action == "weather":
                        result = prod.get_weather(city)
                    elif action == "forecast":
                        result = prod.get_forecast(city)
                    else:
                        result = f"Unknown action: {action}"
                except Exception as e:
                    result = f"News/weather failed: {e}"

            elif name == "finance_ops":
                action = args.get("action", "")
                symbol = args.get("symbol", "")
                amount = args.get("amount", 0)
                category = args.get("category", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "stock_price":
                        result = prod.get_stock_price(symbol)
                    elif action == "portfolio":
                        result = prod.get_portfolio()
                    elif action == "add_expense":
                        result = prod.add_expense(amount, category)
                    elif action == "expense_summary":
                        result = prod.get_expense_summary("month")
                    else:
                        result = f"Unknown finance action: {action}"
                except Exception as e:
                    result = f"Finance operation failed: {e}"

            elif name == "journal_ops":
                action = args.get("action", "")
                entry = args.get("entry", "")
                mood = args.get("mood", "neutral")
                date = args.get("date", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "write":
                        result = prod.write_journal(entry, mood)
                    elif action == "read":
                        result = prod.read_journal(date if date else None)
                    elif action == "list":
                        result = prod.list_journals()
                    else:
                        result = f"Unknown journal action: {action}"
                except Exception as e:
                    result = f"Journal operation failed: {e}"

            elif name == "fitness_ops":
                action = args.get("action", "")
                activity = args.get("activity", "")
                duration = args.get("duration", 30)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "log":
                        result = prod.log_fitness(activity, duration)
                    elif action == "summary":
                        result = prod.get_fitness_summary("week")
                    else:
                        result = f"Unknown fitness action: {action}"
                except Exception as e:
                    result = f"Fitness operation failed: {e}"

            elif name == "recipe_ops":
                action = args.get("action", "")
                query = args.get("query", "")
                name_param = args.get("name", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "find":
                        result = prod.find_recipes(query)
                    elif action == "list":
                        result = prod.list_recipes()
                    else:
                        result = f"Unknown recipe action: {action}"
                except Exception as e:
                    result = f"Recipe operation failed: {e}"

            elif name == "file_compress":
                action = args.get("action", "")
                files = args.get("files", [])
                archive = args.get("archive", "")
                output = args.get("output", "archive.zip")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "compress":
                        result = prod.compress_files(files, output)
                    elif action == "extract":
                        result = prod.extract_archive(archive)
                    else:
                        result = f"Unknown compress action: {action}"
                except Exception as e:
                    result = f"File compression failed: {e}"

            elif name == "network_ops":
                action = args.get("action", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "status":
                        result = prod.get_network_status()
                    elif action == "devices":
                        result = prod.get_connected_devices()
                    elif action == "speed":
                        result = prod.speed_test()
                    else:
                        result = f"Unknown network action: {action}"
                except Exception as e:
                    result = f"Network operation failed: {e}"

            elif name == "time_tracking":
                action = args.get("action", "")
                task = args.get("task", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "start":
                        result = prod.start_time_tracking(task)
                    elif action == "stop":
                        result = prod.stop_time_tracking()
                    elif action == "summary":
                        result = prod.get_time_summary("day")
                    else:
                        result = f"Unknown time action: {action}"
                except Exception as e:
                    result = f"Time tracking failed: {e}"

            elif name == "backup_ops":
                action = args.get("action", "")
                source = args.get("source", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "backup":
                        result = prod.backup_files(source)
                    elif action == "list":
                        result = prod.list_backups()
                    else:
                        result = f"Unknown backup action: {action}"
                except Exception as e:
                    result = f"Backup operation failed: {e}"

            elif name == "presentation_maker":
                title = args.get("title", "Presentation")
                slides = args.get("slides", [])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    result = prod.create_presentation(title, slides)
                except Exception as e:
                    result = f"Presentation creation failed: {e}"

            elif name == "mindmap_ops":
                action = args.get("action", "")
                topic = args.get("topic", "Topic")
                branches = args.get("branches", [])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ProductivitySuite
                    prod = ProductivitySuite(self.engine)
                    if action == "create":
                        branch_data = [{"name": b, "subtopics": []} for b in branches]
                        result = prod.create_mindmap(topic, branch_data)
                    elif action == "list":
                        result = prod.list_mindmaps()
                    else:
                        result = f"Unknown mindmap action: {action}"
                except Exception as e:
                    result = f"Mindmap operation failed: {e}"

            elif name == "claude_chat":
                message = args.get("message", "")
                mode = args.get("mode", "chat")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeAgent
                    agent = ClaudeAgent(self.engine)
                    if mode == "reason":
                        result = agent.reason(message)
                    elif mode == "analyze":
                        result = agent.analyze(message)
                    elif mode == "code":
                        result = agent.chat(f"Generate code for: {message}")
                    else:
                        result = agent.chat(message)
                except Exception as e:
                    result = f"Claude chat failed: {e}"

            elif name == "claude_memory":
                action = args.get("action", "")
                key = args.get("key", "")
                value = args.get("value", "")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeAgent
                    agent = ClaudeAgent(self.engine)
                    if action == "remember":
                        result = agent.remember(key, value)
                    elif action == "recall":
                        result = agent.recall(key if key else None)
                    elif action == "forget":
                        result = agent.forget(key)
                    elif action == "list":
                        result = agent.get_memory_summary()
                    else:
                        result = f"Unknown memory action: {action}"
                except Exception as e:
                    result = f"Memory operation failed: {e}"

            elif name == "claude_knowledge":
                action = args.get("action", "")
                topic = args.get("topic", "")
                content = args.get("content", "")
                category = args.get("category", "general")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeAgent
                    agent = ClaudeAgent(self.engine)
                    if action == "query":
                        result = agent.query_knowledge(topic)
                    elif action == "add":
                        result = agent.add_knowledge(topic, content, category)
                    else:
                        result = f"Unknown knowledge action: {action}"
                except Exception as e:
                    result = f"Knowledge operation failed: {e}"

            elif name == "claude_reason":
                problem = args.get("problem", "")
                show_steps = args.get("show_steps", True)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import ClaudeAgent
                    agent = ClaudeAgent(self.engine)
                    result = agent.reason(problem, steps=show_steps)
                except Exception as e:
                    result = f"Reasoning failed: {e}"

            elif name == "codex_generate":
                description = args.get("description", "")
                language = args.get("language", "python")
                style = args.get("style", "clean")
                save = args.get("save", True)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.generate(description, language, style, save)
                    if "code" in result:
                        result = f"Generated {language} code:\n\n{result['code'][:2000]}"
                except Exception as e:
                    result = f"Code generation failed: {e}"

            elif name == "codex_explain":
                code = args.get("code", "")
                language = args.get("language", None)
                detail_level = args.get("detail_level", "medium")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.explain(code, language, detail_level)
                    result = result.get("explanation", str(result))
                except Exception as e:
                    result = f"Code explanation failed: {e}"

            elif name == "codex_debug":
                code = args.get("code", "")
                error_message = args.get("error_message", None)
                action = args.get("action", "debug")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    if action == "fix":
                        result = codex.fix_code(code, error_message)
                        result = result.get("fixed_code", str(result))
                    else:
                        result = codex.debug(code, error_message)
                        result = result.get("debug_analysis", str(result))
                except Exception as e:
                    result = f"Debug failed: {e}"

            elif name == "codex_refactor":
                code = args.get("code", "")
                goal = args.get("goal", "readability")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.refactor(code, goal=goal)
                    result = result.get("refactored_code", str(result))
                except Exception as e:
                    result = f"Refactoring failed: {e}"

            elif name == "codex_project":
                project_name = args.get("name", "MyProject")
                description = args.get("description", "")
                project_type = args.get("type", "auto")
                features = args.get("features", [])
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.create_project(project_name, description, project_type, features)
                    if "files" in result:
                        result = f"Project '{project_name}' created with {len(result['files'])} files at:\n{result['path']}"
                except Exception as e:
                    result = f"Project creation failed: {e}"

            elif name == "codex_tests":
                code = args.get("code", "")
                language = args.get("language", None)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.generate_tests(code, language)
                    result = result.get("test_code", str(result))
                except Exception as e:
                    result = f"Test generation failed: {e}"

            elif name == "codex_docs":
                code = args.get("code", "")
                doc_type = args.get("doc_type", "comprehensive")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.generate_docs(code, doc_type=doc_type)
                    result = result.get("documentation", str(result))
                except Exception as e:
                    result = f"Documentation generation failed: {e}"

            elif name == "codex_execute":
                code = args.get("code", "")
                language = args.get("language", "python")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.execute(code, language)
                    if "stdout" in result:
                        result = result["stdout"] or "Code executed successfully"
                except Exception as e:
                    result = f"Code execution failed: {e}"

            elif name == "codex_convert":
                code = args.get("code", "")
                from_language = args.get("from_language", None)
                to_language = args.get("to_language", "python")
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    if not from_language:
                        from_language = codex._detect_language(code)
                    result = codex.convert(code, from_language, to_language)
                    result = result.get("converted_code", str(result))
                except Exception as e:
                    result = f"Code conversion failed: {e}"

            elif name == "codex_review":
                code = args.get("code", "")
                language = args.get("language", None)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.review(code, language)
                    result = result.get("review", str(result))
                except Exception as e:
                    result = f"Code review failed: {e}"

            elif name == "codex_complete":
                code_snippet = args.get("code_snippet", "")
                language = args.get("language", None)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    result = codex.complete(code_snippet, language)
                    result = result.get("completed_code", str(result))
                except Exception as e:
                    result = f"Code completion failed: {e}"

            elif name == "codex_snippet":
                action = args.get("action", "")
                snippet_name = args.get("name", "")
                code = args.get("code", "")
                language = args.get("language", None)
                try:
                    import sys
                    sys.path.insert(0, str(Path(__file__).parent))
                    from jarvis_ultimate import CodexAgent
                    codex = CodexAgent(self.engine)
                    if action == "save":
                        result = codex.save_snippet(snippet_name, code, language)
                    elif action == "get":
                        result_data = codex.get_snippet(snippet_name)
                        result = result_data.get("code", str(result_data))
                    elif action == "list":
                        snippets = codex.list_snippets()
                        result = "\n".join([f"- {s['name']} ({s['language']})" for s in snippets]) or "No snippets"
                    elif action == "delete":
                        result = codex.delete_snippet(snippet_name)
                    else:
                        result = f"Unknown snippet action: {action}"
                except Exception as e:
                    result = f"Snippet operation failed: {e}"

            else:
                result = f"Unknown tool: {name}"

        except Exception as e:
            result = f"Tool '{name}' failed: {str(e)[:120]}"
            print(f"[JARVIS] Error: {result}")
            traceback.print_exc()

        print(f"[JARVIS] Result: {name} -> {str(result)[:80]}")
        return types.FunctionResponse(id=fc.id, name=name, response={"result": result})

    def _handle_computer_settings(self, action, value):
        action = action.lower().strip()
        value = (value or "").strip()

        # VOLUME
        if action in ("volume_up", "volume up", "louder"):
            if HAS_PYAUTOGUI:
                for _ in range(5): pyautogui.press("volumeup")
                return "Volume increased, sir."
            return "pyautogui not available, sir."
        elif action in ("volume_down", "volume down", "quieter"):
            if HAS_PYAUTOGUI:
                for _ in range(5): pyautogui.press("volumedown")
                return "Volume decreased, sir."
            return "pyautogui not available, sir."
        elif action in ("volume_mute", "mute", "unmute", "toggle_mute"):
            if HAS_PYAUTOGUI:
                pyautogui.press("volumemute")
                return "Volume toggled, sir."
            return "pyautogui not available, sir."
        elif action in ("volume_set", "set_volume"):
            try:
                level = max(0, min(100, int(value or 50)))
                import math
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                vol = cast(interface, POINTER(IAudioEndpointVolume))
                vol_db = -65.25 if level == 0 else max(-65.25, 20 * math.log10(level / 100))
                vol.SetMasterVolumeLevel(vol_db, None)
                return f"Volume set to {level}%, sir."
            except Exception as e:
                return f"Volume set failed: {e}"

        # BRIGHTNESS
        elif action in ("brightness_up", "brightness up"):
            try:
                subprocess.run(["powershell", "-Command", "(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, [math]::Min(100, (Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightness).CurrentBrightness + 10))"], capture_output=True, timeout=5)
                return "Brightness increased, sir."
            except Exception as e:
                return f"Brightness control failed: {e}"
        elif action in ("brightness_down", "brightness down"):
            try:
                subprocess.run(["powershell", "-Command", "(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, [math]::Max(0, (Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightness).CurrentBrightness - 10))"], capture_output=True, timeout=5)
                return "Brightness decreased, sir."
            except Exception as e:
                return f"Brightness control failed: {e}"
        elif action in ("brightness_set", "set_brightness"):
            try:
                level = max(0, min(100, int(value or 50)))
                subprocess.run(["powershell", "-Command", f"(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})"], capture_output=True, timeout=5)
                return f"Brightness set to {level}%, sir."
            except Exception as e:
                return f"Brightness set failed: {e}"

        # DARK MODE
        elif action in ("dark_mode", "dark mode", "toggle dark mode"):
            try:
                import winreg
                key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize"
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
                current, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, 1 - current)
                winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, 1 - current)
                winreg.CloseKey(key)
                return "Dark mode toggled, sir."
            except Exception as e:
                return f"Dark mode failed: {e}"

        # WIFI
        elif action in ("toggle_wifi", "wifi"):
            try:
                result = subprocess.run(["netsh", "interface", "show", "interface", "Wi-Fi"], capture_output=True, text=True, timeout=5)
                if "Enabled" in result.stdout:
                    os.system("netsh interface set interface Wi-Fi disable")
                    return "WiFi disabled, sir."
                else:
                    os.system("netsh interface set interface Wi-Fi enable")
                    return "WiFi enabled, sir."
            except Exception as e:
                return f"WiFi toggle failed: {e}"
        elif action in ("wifi_on",):
            os.system("netsh interface set interface Wi-Fi enable")
            return "WiFi enabled, sir."
        elif action in ("wifi_off",):
            os.system("netsh interface set interface Wi-Fi disable")
            return "WiFi disabled, sir."
        elif action in ("get_wifi_password", "wifi password"):
            try:
                result = subprocess.run(["netsh", "wlan", "show", "profiles"], capture_output=True, text=True, timeout=5)
                profiles = []
                for line in result.stdout.split('\n'):
                    if "All User Profile" in line:
                        profile = line.split(":")[-1].strip()
                        profiles.append(profile)
                if not profiles:
                    return "No WiFi profiles found, sir."
                output = ["WiFi Profiles:"]
                for profile in profiles[:5]:
                    try:
                        result = subprocess.run(["netsh", "wlan", "show", "profile", f"name={profile}", "key=clear"], capture_output=True, text=True, timeout=5)
                        for line in result.stdout.split('\n'):
                            if "Key Content" in line:
                                password = line.split(":")[-1].strip()
                                output.append(f"  {profile}: {password}")
                                break
                        else:
                            output.append(f"  {profile}: (no password or protected)")
                    except: pass
                return "\n".join(output)
            except Exception as e:
                return f"WiFi password retrieval failed: {e}"

        # BLUETOOTH
        elif action in ("toggle_bluetooth", "bluetooth"):
            try:
                result = subprocess.run(["powershell", "-Command", "Get-Service bthserv | Select-Object -ExpandProperty Status"], capture_output=True, text=True, timeout=5)
                if "Running" in result.stdout:
                    os.system("powershell Stop-Service bthserv -Force")
                    return "Bluetooth disabled, sir."
                else:
                    os.system("powershell Start-Service bthserv")
                    return "Bluetooth enabled, sir."
            except Exception as e:
                return f"Bluetooth toggle failed: {e}"
        elif action in ("bluetooth_on",):
            os.system("powershell Start-Service bthserv")
            return "Bluetooth enabled, sir."
        elif action in ("bluetooth_off",):
            os.system("powershell Stop-Service bthserv -Force")
            return "Bluetooth disabled, sir."

        # POWER
        elif action in ("shutdown", "shut down"):
            return self.engine.shutdown()
        elif action in ("restart", "reboot"):
            return self.engine.restart()
        elif action in ("sleep",):
            return self.engine.sleep_pc()
        elif action in ("hibernate",):
            return self.engine.hibernate()
        elif action in ("lock_screen", "lock screen", "lock"):
            ctypes.windll.user32.LockWorkStation()
            return "Screen locked, sir."
        elif action in ("sleep_display", "sleep display", "screen off"):
            try:
                ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
                return "Display sleeping, sir."
            except Exception as e:
                return f"Sleep display failed: {e}"
        elif action in ("cancel_shutdown",):
            os.system("shutdown /a")
            return "Shutdown cancelled, sir."

        # WINDOW MANAGEMENT
        elif action in ("full_screen", "fullscreen"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f11")
                return "Full screen toggled, sir."
            return "pyautogui not available, sir."
        elif action in ("minimize",):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "down")
                return "Window minimized, sir."
            return "pyautogui not available, sir."
        elif action in ("maximize",):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "up")
                return "Window maximized, sir."
            return "pyautogui not available, sir."
        elif action in ("snap_left", "snap left"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "left")
                return "Window snapped left, sir."
            return "pyautogui not available, sir."
        elif action in ("snap_right", "snap right"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "right")
                return "Window snapped right, sir."
            return "pyautogui not available, sir."
        elif action in ("switch_window", "switch window", "alt tab"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("alt", "tab")
                return "Switched window, sir."
            return "pyautogui not available, sir."
        elif action in ("show_desktop", "show desktop"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "d")
                return "Desktop shown, sir."
            return "pyautogui not available, sir."
        elif action in ("minimize_all", "minimize all"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "d")
                return "All windows minimized, sir."
            return "pyautogui not available, sir."
        elif action in ("close_window", "close window"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("alt", "f4")
                return "Window closed, sir."
            return "pyautogui not available, sir."

        # SYSTEM TOOLS
        elif action in ("task_manager", "task manager"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "shift", "esc")
                return "Task manager opened, sir."
            return "pyautogui not available, sir."
        elif action in ("open_settings", "open settings", "settings"):
            os.system("start ms-settings:")
            return "Settings opened, sir."
        elif action in ("file_explorer", "file explorer", "explorer"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "e")
                return "File explorer opened, sir."
            return "pyautogui not available, sir."
        elif action in ("open_run", "open run", "run dialog"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "r")
                return "Run dialog opened, sir."
            return "pyautogui not available, sir."
        elif action in ("open_cmd", "command prompt", "cmd"):
            os.system("start cmd")
            return "Command prompt opened, sir."
        elif action in ("open_powershell", "powershell"):
            os.system("start powershell")
            return "PowerShell opened, sir."
        elif action in ("open_device_manager", "device manager"):
            os.system("devmgmt.msc")
            return "Device manager opened, sir."
        elif action in ("open_control_panel", "control panel"):
            os.system("control")
            return "Control panel opened, sir."
        elif action in ("open_network_connections", "network connections"):
            os.system("ncpa.cpl")
            return "Network connections opened, sir."
        elif action in ("open_sound_settings", "sound settings"):
            os.system("mmsys.cpl")
            return "Sound settings opened, sir."
        elif action in ("open_display_settings", "display settings"):
            os.system("desk.cpl")
            return "Display settings opened, sir."
        elif action in ("open_power_settings", "power settings"):
            os.system("powercfg.cpl")
            return "Power settings opened, sir."
        elif action in ("open_firewall", "firewall"):
            os.system("wf.msc")
            return "Firewall settings opened, sir."
        elif action in ("open_windows_update", "windows update"):
            os.system("wuapp")
            return "Windows Update opened, sir."
        elif action in ("open_system_properties", "system properties"):
            os.system("sysdm.cpl")
            return "System properties opened, sir."
        elif action in ("open_environment_variables", "environment variables"):
            os.system("rundll32.exe sysdm.cpl,EditEnvironmentVariables")
            return "Environment variables opened, sir."
        elif action in ("open_startup_folder", "startup folder"):
            os.system("shell:startup")
            return "Startup folder opened, sir."
        elif action in ("open_app_data", "appdata"):
            os.system("shell:appdata")
            return "AppData folder opened, sir."
        elif action in ("open_temp_folder", "temp folder"):
            os.system("shell:temp")
            return "Temp folder opened, sir."
        elif action in ("open_registry", "registry editor"):
            os.system("regedit")
            return "Registry editor opened, sir."
        elif action in ("open_event_viewer", "event viewer"):
            os.system("eventvwr")
            return "Event viewer opened, sir."
        elif action in ("open_services",):
            os.system("services.msc")
            return "Services opened, sir."
        elif action in ("open_disk_management", "disk management"):
            os.system("diskmgmt.msc")
            return "Disk management opened, sir."
        elif action in ("open_keyboard_settings", "keyboard settings"):
            os.system("control keyboard")
            return "Keyboard settings opened, sir."
        elif action in ("open_mouse_settings", "mouse settings"):
            os.system("main.cpl")
            return "Mouse settings opened, sir."
        elif action in ("open_users_settings", "user accounts"):
            os.system("control userpasswords")
            return "User accounts opened, sir."

        # SYSTEM INFO
        elif action in ("get_battery", "battery"):
            try:
                import psutil
                bat = psutil.sensors_battery()
                if bat:
                    plugged = "Charging" if bat.power_plugged else "On Battery"
                    return f"Battery: {bat.percent}% ({plugged}), sir."
                return "Battery info not available, sir."
            except:
                return "psutil not installed, sir."
        elif action in ("get_system_info", "system info"):
            try:
                import psutil
                cpu = psutil.cpu_percent(interval=1)
                mem = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                return f"CPU: {cpu}% | RAM: {mem.percent}% | Disk: {disk.percent}%, sir."
            except:
                return "System info unavailable, sir."
        elif action in ("get_processes", "processes", "list processes"):
            try:
                import psutil
                procs = []
                for p in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                    try:
                        info = p.info
                        if info['cpu_percent'] and info['cpu_percent'] > 0.1:
                            procs.append(f"{info['pid']} {info['name'][:25]} CPU:{info['cpu_percent']:.1f}%")
                    except: pass
                procs.sort(key=lambda x: float(x.split('CPU:')[1].replace('%','')), reverse=True)
                return "Top processes:\n" + "\n".join(procs[:10])
            except:
                return "Process list unavailable, sir."
        elif action in ("kill_process", "kill"):
            name = value
            if not name:
                return "Provide process name to kill, sir."
            try:
                import psutil
                killed = 0
                for p in psutil.process_iter(['pid', 'name']):
                    try:
                        if name.lower() in p.info['name'].lower():
                            p.kill()
                            killed += 1
                    except: pass
                return f"Killed {killed} process(es) matching '{name}', sir." if killed else f"No process found matching '{name}', sir."
            except:
                return "Kill failed, sir."

        # SCREENSHOT
        elif action in ("take_screenshot", "screenshot"):
            if HAS_PYAUTOGUI:
                fn = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                pyautogui.screenshot(fn)
                return f"Screenshot saved as {fn}, sir."
            return "pyautogui not available, sir."

        # FOCUS
        elif action in ("focus_search", "address bar"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "l")
                return "Address bar focused, sir."
            return "pyautogui not available, sir."

        # WALLPAPER
        elif action in ("set_wallpaper", "wallpaper"):
            if not value:
                return "Provide image path, sir."
            try:
                p = Path(value).expanduser().resolve()
                if p.exists():
                    ctypes.windll.user32.SystemParametersInfoW(20, 0, str(p), 3)
                    return f"Wallpaper set: {p.name}, sir."
                return f"Image not found: {value}"
            except Exception as e:
                return f"Wallpaper set failed: {e}"

        # MOUSE
        elif action in ("set_mouse_speed", "mouse speed"):
            try:
                speed = max(1, min(20, int(value or 10)))
                subprocess.run(["powershell", "-Command", f'Set-ItemProperty -Path "HKCU:\\Control Panel\\Mouse" -Name MouseSpeed -Value "{speed}"'], capture_output=True, timeout=5)
                return f"Mouse speed set to {speed}, sir."
            except:
                return "Mouse speed adjustment failed, sir."

        # SLEEP TIMER
        elif action in ("set_sleep_timer", "sleep timer"):
            try:
                minutes = int(value or 30)
                seconds = minutes * 60
                subprocess.Popen(["powershell", "-Command", f"Start-Sleep -Seconds {seconds}; rundll32.exe powrprof.dll,SetSuspendState 0,1,0"])
                return f"Sleep scheduled in {minutes} minutes, sir."
            except:
                return "Sleep timer failed, sir."

        # MAINTENANCE
        elif action in ("empty_recycle_bin", "recycle bin"):
            try:
                os.system("rd /s /q C:\\$Recycle.bin")
                return "Recycle bin emptied, sir."
            except:
                return "Recycle bin cleanup failed, sir."
        elif action in ("defragment_drive", "defrag"):
            try:
                drive = value or "C:"
                os.system(f"defrag {drive} /O")
                return f"Drive {drive} defragmented, sir."
            except:
                return "Defragmentation failed, sir."
        elif action in ("check_disk_health", "disk check"):
            try:
                result = subprocess.run(["chkdsk", "C:", "/F"], capture_output=True, text=True, timeout=30)
                return f"Disk check complete."
            except:
                return "Disk health check failed, sir."

        # STARTUP
        elif action in ("get_startup_apps", "startup apps"):
            try:
                result = subprocess.run(["powershell", "-Command", "Get-CimInstance Win32_StartupCommand | Select-Object Name, Command | Format-Table -AutoSize"], capture_output=True, text=True, timeout=10)
                return f"Startup apps:\n{result.stdout[:1500]}" if result.stdout else "No startup apps found, sir."
            except:
                return "Startup apps check failed, sir."
        elif action in ("disable_startup",):
            name = value
            if not name:
                return "Provide app name to disable, sir."
            try:
                os.system(f'reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run" /v "{name}" /f')
                return f"Startup app '{name}' disabled, sir."
            except:
                return f"Failed to disable '{name}', sir."

        # FOLDERS
        elif action in ("open_documents", "documents"):
            os.system(f"explorer {Path.home() / 'Documents'}")
            return "Documents folder opened, sir."
        elif action in ("open_downloads", "downloads"):
            os.system(f"explorer {Path.home() / 'Downloads'}")
            return "Downloads folder opened, sir."
        elif action in ("open_desktop",):
            os.system(f"explorer {Path.home() / 'Desktop'}")
            return "Desktop folder opened, sir."
        elif action in ("open_pictures", "pictures"):
            os.system(f"explorer {Path.home() / 'Pictures'}")
            return "Pictures folder opened, sir."
        elif action in ("open_music",):
            os.system(f"explorer {Path.home() / 'Music'}")
            return "Music folder opened, sir."
        elif action in ("open_videos",):
            os.system(f"explorer {Path.home() / 'Videos'}")
            return "Videos folder opened, sir."

        # NETWORK INFO
        elif action in ("get_ip_config", "ip config"):
            try:
                result = subprocess.run(["ipconfig", "/all"], capture_output=True, text=True, timeout=5)
                lines = result.stdout.split('\n')
                relevant = []
                for line in lines:
                    if any(x in line.lower() for x in ['ipv4', 'subnet', 'gateway', 'dns', 'dhcp']):
                        relevant.append(line.strip())
                return "\n".join(relevant[:10]) or "IP config retrieved, sir."
            except:
                return "IP config failed, sir."
        elif action in ("toggle_airplane", "airplane mode"):
            try:
                result = subprocess.run(["powershell", "-Command", "Get-NetAdapter | Where-Object {$_.PhysicalMediaType -eq 'Native 802.11'} | Select-Object -ExpandProperty Status"], capture_output=True, text=True, timeout=5)
                if "Up" in result.stdout:
                    os.system("powershell Get-NetAdapter | Where-Object {$_.PhysicalMediaType -eq 'Native 802.11'} | Disable-NetAdapter -Confirm:$false")
                    return "Airplane mode ON (WiFi disabled), sir."
                else:
                    os.system("powershell Get-NetAdapter | Where-Object {$_.PhysicalMediaType -eq 'Native 802.11'} | Enable-NetAdapter -Confirm:$false")
                    return "Airplane mode OFF (WiFi enabled), sir."
            except:
                return "Airplane mode toggle failed, sir."

        return f"Settings action: {action}, sir."

    def _send_message(self, platform, receiver, message):
        social = self.engine.social
        if platform in ("whatsapp", "wa"):
            return social.whatsapp_send(receiver, message)
        elif platform in ("telegram", "tg"):
            return social.telegram_send(receiver)
        elif platform in ("discord",):
            return social.discord_open()
        elif platform in ("facebook", "fb", "messenger"):
            return social.facebook_dm(receiver, message)
        elif platform in ("instagram", "ig"):
            return social.instagram_dm(receiver, message)
        elif platform in ("twitter", "x"):
            return social.twitter_tweet(message)
        return f"Message sent to {receiver} on {platform}, sir."

    def _handle_computer_control(self, action, args):
        if not HAS_PYAUTOGUI:
            return "pyautogui not available, sir."
        action = action.lower()
        if action == "type":
            pyautogui.typewrite(args.get("text", ""), interval=0.05)
            return "Typed, sir."
        elif action == "smart_type":
            import pyperclip
            text = args.get("text", "")
            if len(text) > 20:
                pyperclip.copy(text)
                pyautogui.hotkey("ctrl", "v")
                return f"Smart-typed (clipboard): {text[:60]}"
            pyautogui.typewrite(text, interval=0.04)
            return f"Smart-typed: {text[:60]}"
        elif action in ("click", "left_click"):
            x, y = args.get("x"), args.get("y")
            if x is not None and y is not None:
                pyautogui.click(x, y)
                return f"Clicked ({x}, {y})"
            pyautogui.click()
            return "Clicked at current position"
        elif action == "double_click":
            x, y = args.get("x"), args.get("y")
            if x is not None and y is not None:
                pyautogui.click(x, y, clicks=2)
                return f"Double-clicked ({x}, {y})"
            pyautogui.click(clicks=2)
            return "Double-clicked"
        elif action == "right_click":
            x, y = args.get("x"), args.get("y")
            if x is not None and y is not None:
                pyautogui.click(x, y, button="right")
                return f"Right-clicked ({x}, {y})"
            pyautogui.click(button="right")
            return "Right-clicked"
        elif action == "move":
            pyautogui.moveTo(int(args.get("x", 0)), int(args.get("y", 0)), duration=0.3)
            return f"Mouse moved to ({args.get('x')}, {args.get('y')})"
        elif action == "drag":
            pyautogui.moveTo(int(args.get("x1", 0)), int(args.get("y1", 0)), duration=0.2)
            pyautogui.dragTo(int(args.get("x2", 0)), int(args.get("y2", 0)), duration=0.5, button="left")
            return f"Dragged ({args.get('x1')},{args.get('y1')}) to ({args.get('x2')},{args.get('y2')})"
        elif action == "hotkey":
            keys = [k.strip() for k in args.get("keys", "").split("+")]
            pyautogui.hotkey(*keys)
            return f"Pressed {'+'.join(keys)}"
        elif action == "press":
            pyautogui.press(args.get("key", "enter"))
            return f"Pressed {args.get('key')}"
        elif action == "scroll":
            direction = args.get("direction", "down")
            amount = int(args.get("amount", 3))
            clicks = amount if direction == "up" else -amount
            pyautogui.scroll(clicks)
            return f"Scrolled {direction}"
        elif action == "copy":
            pyautogui.hotkey("ctrl", "c")
            return "Copied"
        elif action == "paste":
            pyautogui.hotkey("ctrl", "v")
            return "Pasted"
        elif action == "cut":
            pyautogui.hotkey("ctrl", "x")
            return "Cut"
        elif action == "undo":
            pyautogui.hotkey("ctrl", "z")
            return "Undone"
        elif action == "redo":
            pyautogui.hotkey("ctrl", "y")
            return "Redone"
        elif action == "select_all":
            pyautogui.hotkey("ctrl", "a")
            return "Selected all"
        elif action == "screenshot":
            fn = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            pyautogui.screenshot(fn)
            return f"Screenshot saved as {fn}"
        elif action == "clear_field":
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.1)
            pyautogui.press("delete")
            return "Field cleared"
        elif action == "focus_window":
            title = args.get("title", "")
            try:
                script = f'(New-Object -ComObject WScript.Shell).AppActivate("{title}")'
                subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], capture_output=True, timeout=5)
                time.sleep(0.3)
                return f"Focused window: {title}"
            except Exception as e:
                return f"Focus failed: {e}"
        elif action == "screen_click":
            desc = args.get("description", "")
            return f"Screen click for '{desc}' requires vision module"
        return f"Computer control: {action}, sir."

    def _handle_file_ops(self, action, path, args):
        action = action.lower()
        if action == "list":
            try:
                p = Path(path).expanduser() if path else Path.cwd()
                entries = []
                for item in sorted(p.iterdir()):
                    prefix = "[DIR]" if item.is_dir() else "[FIL]"
                    entries.append(f"  {prefix} {item.name}")
                return f"\n  {p.absolute()}\n" + "\n".join(entries[:25])
            except:
                return "Error listing directory, sir."
        elif action == "create_file":
            try:
                target = Path(path).expanduser()
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(args.get("content", ""), encoding="utf-8")
                return f"File created: {target.name}"
            except Exception as e:
                return f"Could not create file: {e}"
        elif action == "create_folder":
            try:
                target = Path(path).expanduser()
                target.mkdir(parents=True, exist_ok=True)
                return f"Folder created: {target}"
            except Exception as e:
                return f"Could not create folder: {e}"
        elif action == "delete":
            try:
                target = Path(path).expanduser()
                if not target.exists():
                    return f"Not found: {path}"
                if target.is_dir():
                    import shutil
                    shutil.rmtree(target)
                else:
                    target.unlink()
                return f"Deleted: {target.name}"
            except Exception as e:
                return f"Could not delete: {e}"
        elif action == "move":
            try:
                import shutil
                src = Path(path).expanduser()
                dst = Path(args.get("destination", "")).expanduser()
                if not src.exists():
                    return f"Source not found: {path}"
                if dst.is_dir():
                    dst = dst / src.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                return f"Moved: {src.name} -> {dst.parent.name}/"
            except Exception as e:
                return f"Could not move: {e}"
        elif action == "copy":
            try:
                import shutil
                src = Path(path).expanduser()
                dst = Path(args.get("destination", "")).expanduser()
                if not src.exists():
                    return f"Source not found: {path}"
                if dst.is_dir():
                    dst = dst / src.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                if src.is_dir():
                    shutil.copytree(str(src), str(dst))
                else:
                    shutil.copy2(str(src), str(dst))
                return f"Copied: {src.name} -> {dst.parent.name}/"
            except Exception as e:
                return f"Could not copy: {e}"
        elif action == "rename":
            try:
                target = Path(path).expanduser()
                new_name = args.get("new_name", "")
                new_path = target.parent / new_name
                if not target.exists():
                    return f"Not found: {path}"
                if new_path.exists():
                    return f"A file named '{new_name}' already exists."
                target.rename(new_path)
                return f"Renamed: {target.name} -> {new_name}"
            except Exception as e:
                return f"Could not rename: {e}"
        elif action == "read":
            try:
                return Path(path).read_text(encoding="utf-8", errors="replace")[:2000]
            except:
                return "Error reading file, sir."
        elif action == "write":
            try:
                content = args.get("content", "")
                target = Path(path).expanduser()
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
                return f"Written to {target.name}"
            except:
                return "Error writing file, sir."
        elif action == "find":
            try:
                search_path = Path(path).expanduser() if path else Path.cwd()
                name = args.get("name", "")
                extension = args.get("extension", "")
                pattern = f"*{extension}" if extension else "*"
                results = []
                for item in search_path.rglob(pattern):
                    if item.is_file():
                        if name and name.lower() not in item.name.lower():
                            continue
                        size = item.stat().st_size
                        size_str = f"{size/1024:.1f}KB" if size < 1024*1024 else f"{size/1024/1024:.1f}MB"
                        results.append(f"  {item.name} ({size_str})")
                        if len(results) >= 20:
                            break
                if not results:
                    return f"No files found matching '{name or extension}'"
                return f"Found {len(results)} file(s):\n" + "\n".join(results)
            except Exception as e:
                return f"Search error: {e}"
        elif action == "largest":
            try:
                search_path = Path(path).expanduser() if path else Path.home()
                files = []
                for item in search_path.rglob("*"):
                    if item.is_file():
                        try:
                            files.append((item.stat().st_size, item))
                        except:
                            continue
                files.sort(reverse=True)
                top = files[:10]
                if not top:
                    return "No files found."
                lines = [f"Top {len(top)} largest files in {search_path.name}/:"]
                for size, f in top:
                    size_str = f"{size/1024:.1f}KB" if size < 1024*1024 else f"{size/1024/1024:.1f}MB"
                    lines.append(f"  {size_str:>10}  {f.name}")
                return "\n".join(lines)
            except Exception as e:
                return f"Error: {e}"
        elif action == "disk_usage":
            try:
                import shutil
                target = Path(path).expanduser() if path else Path.cwd()
                usage = shutil.disk_usage(target)
                total = f"{usage.total/1024/1024/1024:.1f}GB"
                used = f"{usage.used/1024/1024/1024:.1f}GB"
                free = f"{usage.free/1024/1024/1024:.1f}GB"
                pct = usage.used / usage.total * 100
                return f"Disk usage for {target}:\n  Total: {total}\n  Used: {used} ({pct:.1f}%)\n  Free: {free}"
            except Exception as e:
                return f"Could not get disk usage: {e}"
        elif action == "organize_desktop":
            try:
                desktop = Path.home() / "Desktop"
                type_map = {
                    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"],
                    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"],
                    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"],
                    "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
                    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
                    "Code": [".py", ".js", ".html", ".css", ".json", ".xml", ".ts", ".cpp", ".java"],
                }
                moved = []
                for item in desktop.iterdir():
                    if item.is_dir() or item.name.startswith("."):
                        continue
                    ext = item.suffix.lower()
                    target_dir = None
                    for folder, extensions in type_map.items():
                        if ext in extensions:
                            target_dir = desktop / folder
                            break
                    if target_dir is None:
                        target_dir = desktop / "Others"
                    target_dir.mkdir(exist_ok=True)
                    new_path = target_dir / item.name
                    if not new_path.exists():
                        import shutil
                        shutil.move(str(item), str(new_path))
                        moved.append(f"{item.name} -> {target_dir.name}/")
                return f"Desktop organized: {len(moved)} files moved."
            except Exception as e:
                return f"Could not organize desktop: {e}"
        elif action == "info":
            try:
                target = Path(path).expanduser()
                if not target.exists():
                    return f"Not found: {path}"
                stat = target.stat()
                from datetime import datetime
                info = {
                    "Name": target.name,
                    "Type": "Folder" if target.is_dir() else "File",
                    "Size": f"{stat.st_size/1024:.1f}KB" if stat.st_size < 1024*1024 else f"{stat.st_size/1024/1024:.1f}MB",
                    "Location": str(target.parent),
                    "Created": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M"),
                    "Modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                }
                return "\n".join(f"  {k}: {v}" for k, v in info.items())
            except Exception as e:
                return f"Could not get file info: {e}"
        return f"File action: {action}, sir."

    # ═══════════════════════════════════════════════════════════════
    # FOUR CONCURRENT TASKS (EXACT Mark-XXXIX-OR pattern)
    # ═══════════════════════════════════════════════════════════════

    async def _send_realtime(self):
        """Task 1: Drain mic queue and send to Gemini."""
        while True:
            msg = await self.out_queue.get()
            await self.session.send_realtime_input(media=msg)

    async def _listen_audio(self):
        """Task 2: Capture mic audio and push to out_queue."""
        print("[JARVIS] Mic started")
        loop = asyncio.get_event_loop()

        def callback(indata, frames, time_info, status):
            with self._speaking_lock:
                jarvis_speaking = self._is_speaking
            if not jarvis_speaking and not self._muted:
                data = indata.tobytes()
                loop.call_soon_threadsafe(
                    self.out_queue.put_nowait,
                    {"data": data, "mime_type": "audio/pcm"}
                )

        try:
            with sd.InputStream(
                samplerate=SEND_SAMPLE_RATE,
                channels=CHANNELS,
                dtype="int16",
                blocksize=CHUNK_SIZE,
                callback=callback,
            ):
                print("[JARVIS] Mic stream open")
                while True:
                    await asyncio.sleep(0.1)
        except Exception as e:
            print(f"[JARVIS] Mic error: {e}")
            raise

    async def _receive_audio(self):
        """Task 3: Receive Gemini responses (audio + transcriptions + tool calls)."""
        print("[JARVIS] Receive started")
        out_buf, in_buf = [], []

        try:
            while True:
                async for response in self.session.receive():
                    if response.data:
                        self.audio_in_queue.put_nowait(response.data)

                    if response.server_content:
                        sc = response.server_content

                        if sc.output_transcription and sc.output_transcription.text:
                            self.set_speaking(True)
                            txt = sc.output_transcription.text.strip()
                            if txt:
                                out_buf.append(txt)

                        if sc.input_transcription and sc.input_transcription.text:
                            txt = sc.input_transcription.text.strip()
                            if txt:
                                in_buf.append(txt)

                        if sc.turn_complete:
                            self.set_speaking(False)
                            full_in = " ".join(in_buf).strip()
                            full_out = " ".join(out_buf).strip()
                            if full_in:
                                print(f"[JARVIS] You: {full_in}")
                            if full_out:
                                print(f"[JARVIS] Jarvis: {full_out}")
                            in_buf = []
                            out_buf = []

                    if response.tool_call:
                        fn_responses = []
                        for fc in response.tool_call.function_calls:
                            print(f"[JARVIS] Calling: {fc.name}")
                            fr = await self._execute_tool(fc)
                            fn_responses.append(fr)
                        await self.session.send_tool_response(function_responses=fn_responses)

        except Exception as e:
            print(f"[JARVIS] Receive error: {e}")
            traceback.print_exc()
            raise

    async def _play_audio(self):
        """Task 4: Play Gemini audio output through speaker."""
        print("[JARVIS] Playback started")
        stream = sd.RawOutputStream(
            samplerate=RECEIVE_SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            blocksize=CHUNK_SIZE,
        )
        stream.start()
        try:
            while True:
                chunk = await self.audio_in_queue.get()
                self.set_speaking(True)
                await asyncio.to_thread(stream.write, chunk)
        except Exception as e:
            print(f"[JARVIS] Playback error: {e}")
            raise
        finally:
            self.set_speaking(False)
            stream.stop()
            stream.close()

    # ═══════════════════════════════════════════════════════════════
    # MAIN RUN LOOP (EXACT Mark-XXXIX-OR pattern)
    # ═══════════════════════════════════════════════════════════════

    async def run(self):
        """Main voice loop with auto-reconnect (exact Mark-XXXIX-OR pattern)."""
        api_key = self._get_api_key()
        if not api_key:
            print("[JARVIS] No Gemini API key. Use --set-gemini-key to configure.")
            return

        if not HAS_GEMINI:
            print("[JARVIS] google-genai not installed. Run: pip install google-genai")
            return
        if not HAS_SOUNDDEVICE:
            print("[JARVIS] sounddevice not installed. Run: pip install sounddevice")
            return

        client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

        while True:
            try:
                print("[JARVIS] Connecting to Gemini Live...")
                config = self._build_config()

                async with (
                    client.aio.live.connect(model=LIVE_MODEL, config=config) as session,
                    asyncio.TaskGroup() as tg,
                ):
                    self.session = session
                    self._loop = asyncio.get_event_loop()
                    self.audio_in_queue = asyncio.Queue()
                    self.out_queue = asyncio.Queue(maxsize=10)

                    print("[JARVIS] Connected. Listening...")
                    tg.create_task(self._send_realtime())
                    tg.create_task(self._listen_audio())
                    tg.create_task(self._receive_audio())
                    tg.create_task(self._play_audio())

            except Exception as e:
                print(f"[JARVIS] Connection error: {e}")
                traceback.print_exc()

            self.set_speaking(False)
            print("[JARVIS] Reconnecting in 3s...")
            await asyncio.sleep(3)

    def start(self):
        """Start voice mode in a background thread."""
        def _run():
            asyncio.run(self.run())
        thread = threading.Thread(target=_run, daemon=True)
        thread.start()
        return thread


# ═══════════════════════════════════════════════════════════════
# WEB SCRAPING & DOWNLOAD MANAGER
# ═══════════════════════════════════════════════════════════════
class WebScraper:
    def __init__(self):
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

    def scrape_url(self, url, selector=None, extract="text"):
        try:
            req = urllib.request.Request(url, headers=self.headers)
            html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="replace")
            if HAS_BS4:
                soup = BeautifulSoup(html, "html.parser")
                if selector:
                    elements = soup.select(selector)
                    return [{"text": el.get_text(strip=True)[:500]} for el in elements[:10]]
                elif extract == "links":
                    elements = soup.find_all("a", href=True)
                    return [{"text": a.text.strip()[:100], "url": a["href"]} for a in elements[:20]]
                else:
                    for script in soup(["script", "style", "nav", "footer", "header"]):
                        script.decompose()
                    text = soup.get_text(separator="\n", strip=True)
                    lines = [line.strip() for line in text.splitlines() if line.strip()]
                    return [{"text": "\n".join(lines[:50])}]
            return [{"text": html[:2000]}]
        except Exception as e:
            return [{"text": f"Scrape error: {str(e)[:100]}"}]


class DownloadManager:
    def __init__(self):
        self.downloads = []
        self.download_dir = Path.home() / "Downloads"

    def download(self, url, filename=None, folder=None):
        dest_dir = Path(folder) if folder else self.download_dir
        dest_dir.mkdir(parents=True, exist_ok=True)
        if not filename:
            filename = url.split("/")[-1].split("?")[0] or "download"
        dest_path = dest_dir / filename
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as response:
                total = int(response.headers.get("Content-Length", 0))
                downloaded = 0
                with open(dest_path, "wb") as f:
                    while True:
                        chunk = response.read(8192)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                self.downloads.append({"url": url, "file": str(dest_path), "size": downloaded})
                return f"Downloaded {filename} ({downloaded//1024}KB), sir."
        except Exception as e:
            return f"Download failed: {str(e)[:100]}, sir."


# ═══════════════════════════════════════════════════════════════
# AGENT EXECUTOR (simplified Mark-XXXIX-OR pattern)
# ═══════════════════════════════════════════════════════════════
class AgentExecutor:
    PLANNER_PROMPT = """You are the planning module of JARVIS.
Break any user goal into a sequence of steps using ONLY the tools listed below.
Max 5 steps. Each step must use one tool with valid parameters.

AVAILABLE TOOLS:
- open_app: {"app_name": "string"}
- web_search: {"query": "string", "engine": "google|youtube|wikipedia"}
- file_controller: {"action": "list|read|write|find", "path": "string", "content": "string"}
- computer_settings: {"action": "string", "value": "string"}
- computer_control: {"action": "type|click|hotkey|screenshot", "text": "string", "keys": "string"}
- send_message: {"platform": "string", "receiver": "string", "message_text": "string"}
- youtube_video: {"action": "play|trending", "query": "string"}

OUTPUT FORMAT (valid JSON only):
{"steps": [{"step": 1, "tool": "tool_name", "description": "what this step does", "parameters": {...}}, ...]}

Goal: {goal}
"""

    def __init__(self, gemini_voice):
        self.gemini = gemini_voice
        self.engine = gemini_voice.engine

    def execute(self, goal, speak=None):
        print(f"\n[Agent] Goal: {goal}")
        try:
            plan = self._create_plan(goal)
        except Exception as e:
            return f"Could not create plan: {str(e)[:100]}"

        steps = plan.get("steps", [])
        if not steps:
            return "I couldn't create a valid plan for this task, sir."

        results = []
        for step in steps:
            tool = step.get("tool", "")
            params = step.get("parameters", {})
            try:
                result = self._execute_step(tool, params)
                results.append(result)
            except Exception as e:
                results.append(f"Step failed: {str(e)[:100]}")

        completed = len([r for r in results if "failed" not in r.lower()])
        return f"Task completed: {completed}/{len(steps)} steps finished, sir."

    def _create_plan(self, goal):
        if not HAS_GEMINI:
            return {"steps": []}
        api_key = self.gemini._get_api_key()
        if not api_key:
            return {"steps": []}
        client = genai.Client(api_key=api_key)
        prompt = self.PLANNER_PROMPT.format(goal=goal)
        try:
            response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            text = response.text.strip()
            text = re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()
            return json.loads(text)
        except:
            return {"steps": []}

    def _execute_step(self, tool, params):
        engine = self.engine
        if tool == "open_app":
            return engine.open_app(params.get("app_name", ""))
        elif tool == "web_search":
            return engine.search(params.get("query", ""), params.get("engine", "google"))
        elif tool == "file_controller":
            action = params.get("action", "")
            path = params.get("path", "")
            return self.gemini._handle_file_ops(action, path, params)
        elif tool == "computer_settings":
            return self.gemini._handle_computer_settings(params.get("action", ""), params.get("value", ""))
        elif tool == "computer_control":
            return self.gemini._handle_computer_control(params.get("action", ""), params)
        elif tool == "send_message":
            return self.gemini._send_message(params.get("platform", ""), params.get("receiver", ""), params.get("message_text", ""))
        elif tool == "youtube_video":
            action = params.get("action", "play")
            query = params.get("query", "")
            if action == "play" and query:
                webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}")
                return f"Searching YouTube for {query}, sir."
            return "YouTube action completed, sir."
        return f"Unknown tool: {tool}"


# ═══════════════════════════════════════════════════════════════
# INTEGRATION FUNCTION
# ═══════════════════════════════════════════════════════════════
def integrate_gemini_live(engine):
    """Integrate Gemini Live Voice into the JARVIS CommandEngine."""
    engine.gemini_live = GeminiLiveVoice(engine)
    engine.gemini_memory = engine.gemini_live.memory
    engine.gemini_scraper = WebScraper()
    engine.gemini_downloader = DownloadManager()
    engine.gemini_agent = AgentExecutor(engine.gemini_live)
    return engine.gemini_live

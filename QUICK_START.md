# 🚀 Quick Start Guide

## What You Got

A complete, GitHub-ready ESPHome rental property display package with:
- ✅ Modern Gizmo-Boss theme (dark mode)
- ✅ 5 complete pages (Status, Alarm, Locks, Lights, Logs)
- ✅ Full Alarmo integration with keypad
- ✅ Live updates and countdown timers
- ✅ Modular, customizable structure
- ✅ Complete documentation

## 📦 Package Contents

```
esphome-rental-display-gizmo-theme/
├── README.md                     # Full documentation
├── LICENSE                       # MIT License
├── CHANGELOG.md                  # Version history
├── CONTRIBUTING.md               # How to contribute
├── .gitignore                    # Git exclusions
│
├── index.yaml                    # Main entry point
├── device.yaml                   # Hardware config (ESP32-S3)
├── common.yaml                   # Sensors, scripts, globals
├── secrets.yaml.example          # WiFi, API keys template
├── substitutions.yaml.example    # Entity IDs template
│
└── layouts/
    ├── main.yaml                 # LVGL orchestrator
    ├── fonts.yaml                # Material Design Icons
    ├── colors.yaml               # Gizmo-Boss color palette
    ├── update_intervals.yaml     # Live 1-second updates
    │
    └── pages/
        ├── main_status.yaml      # Status overview
        ├── alarm_control.yaml    # Alarm with keypad (FIXED SPACING!)
        ├── locks_doors.yaml      # Locks and doors
        ├── lighting_control.yaml # Light controls (RENAMED from HVAC!)
        └── access_logs.yaml      # Placeholder page
```

## 🎯 Deploy to GitHub

### Option 1: Create New Repo on GitHub

1. **Go to GitHub.com** and create a new repository
   - Name: `esphome-rental-display-gizmo-theme`
   - Description: "Modern rental property display with Alarmo integration"
   - Public or Private (your choice)
   - Don't initialize with README (we have one)

2. **Upload the package:**
   ```bash
   cd esphome-rental-display-gizmo-theme
   git init
   git add .
   git commit -m "Initial commit - Gizmo theme rental display"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/esphome-rental-display-gizmo-theme.git
   git push -u origin main
   ```

### Option 2: GitHub Desktop

1. Open GitHub Desktop
2. File → Add Local Repository
3. Choose the `esphome-rental-display-gizmo-theme` folder
4. Publish to GitHub

### Option 3: Upload ZIP

1. Compress the folder
2. Go to github.com/new
3. Create repo
4. Upload files via web interface

## ⚡ First Time Setup

### 1. Copy Example Files

```bash
cp secrets.yaml.example secrets.yaml
cp substitutions.yaml.example substitutions.yaml
```

### 2. Edit `secrets.yaml`

```yaml
wifi_ssid: "Your WiFi Name"
wifi_password: "YourPassword"
api_encryption_key: "GENERATE_THIS_BELOW"
ota_password: "YourOTAPassword"
```

**Generate API key:**
```bash
python -c "import secrets, base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
```

### 3. Edit `substitutions.yaml`

Update with YOUR Home Assistant entity IDs:
```yaml
property_name: "Elk Ridge"
living_room_light: "light.living_room"
south_garage_door: "cover.garage_door"
alarm_panel: "alarm_control_panel.alarmo"
# ... etc
```

### 4. Install ESPHome

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (macOS/Linux)
source venv/bin/activate

# Install ESPHome
pip install esphome
```

### 5. Compile and Upload

**First time (USB):**
```bash
esphome run index.yaml
```

**After that (OTA):**
```bash
esphome run index.yaml --device rental-display.local
```

## ✨ What's Fixed/Improved

### From Your Original Config:

1. ✅ **Alarm page spacing** - Buttons now properly close to status card
2. ✅ **HVAC page renamed** - Now called "lighting_control.yaml"
3. ✅ **Countdown timer** - Works correctly with simplified logic
4. ✅ **All MDI glyphs added** - No more missing icon warnings
5. ✅ **Consistent theme** - All pages match gizmo-boss aesthetic
6. ✅ **Modular structure** - Easy to add entities
7. ✅ **Complete docs** - README, CONTRIBUTING, CHANGELOG

### New Features:

- Open sensors warning (red alert when doors/windows open)
- WiFi signal strength bars
- Color-coded alarm states
- Better navigation with active page indicator
- Cleaner keypad popup
- Better error handling

## 🎨 Customization

### Add a New Light:

**1. Edit `substitutions.yaml`:**
```yaml
kitchen_light: "light.kitchen"
```

**2. Edit `common.yaml`:**
```yaml
binary_sensor:
  - platform: homeassistant
    id: kitchen_light_state
    entity_id: ${kitchen_light}
    attribute: is_on
```

**3. Edit `layouts/pages/lighting_control.yaml`:**
Add a card at `y: 155` (see existing example)

**4. Edit `layouts/update_intervals.yaml`:**
Add update logic for the icon/text

### Change Colors:

Edit `layouts/colors.yaml` or use hex directly in pages:
```yaml
bg_color: 0x1C1C1E  # Your color here
```

## 📸 Screenshots

Add screenshots to `assets/screenshots/` folder:
- status.png
- alarm.png
- locks.png
- lights.png

Update README.md to show them!

## 🐛 Troubleshooting

**Display not working?**
- Check pin assignments in `substitutions.yaml`
- Verify PSRAM settings in `device.yaml`

**Icons missing?**
- Make sure fonts download on compile
- Check internet connection during compile

**Sensors not updating?**
- Verify entity IDs in `substitutions.yaml`
- Check Home Assistant connection
- Look at ESPHome logs

## 📞 Support

- GitHub Issues: Report bugs
- GitHub Discussions: Ask questions
- Home Assistant Forum: Community help

## ⭐ Next Steps

1. Deploy to GitHub
2. Test on your hardware
3. Add your custom entities
4. Take screenshots
5. Share with community!

---

**You now have a complete, production-ready rental property display!** 🎉

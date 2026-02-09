# ESPHome Rental Property Display - Gizmo Theme

A modern, touch-enabled property management display built with ESPHome and LVGL for ESP32-S3 touchscreen devices. Perfect for rental property monitoring with alarm control, door locks, lighting, and access logs.

![Theme Preview](assets/preview.png)

## ✨ Features

### 🎨 Modern Gizmo-Boss Theme
- Dark mode UI inspired by iOS design language
- Smooth rounded corners (12-16px radius)
- Clean color palette:
  - Primary Background: `#1C1C1E`
  - Card Background: `#2C2C2E`
  - Accent Blue: `#0A84FF`
  - Accent Green: `#30D158`
  - Accent Red: `#FF453A`

### 🏠 Property Management Pages
1. **Status Overview** - Quick view of temperature, doors, garage, lights, and alarm
2. **Alarm Control** - Full Alarmo integration with 6 arm modes + keypad
3. **Locks & Doors** - Monitor all entry points and locks
4. **Lighting Control** - Toggle and monitor all lights
5. **Access Logs** - Coming soon

### 🔐 Security Features
- **Alarmo Integration** - Arm Away, Home, Night, Vacation, Custom Bypass
- **Live Countdown Timer** - Shows arming delay countdown
- **Open Sensors Warning** - Red alert when doors/windows are open
- **PIN Code Entry** - Secure keypad popup for arming/disarming

### 💡 Smart Features
- Real-time entity state updates (1-second refresh)
- Touch-optimized UI with large buttons
- Material Design Icons (Pictogrammers)
- WiFi signal strength indicator
- Garage door toggle
- Light controls with brightness display

## 🛠️ Hardware Requirements

### Recommended Display
- **JC3248W535C** ESP32-S3 3.5" IPS Touch Display
  - Resolution: 320×480 pixels
  - MCU: ESP32-S3 (Dual-core 240MHz)
  - PSRAM: 8MB
  - Flash: 16MB
  - Touch: AXS15231 Capacitive
  - [Buy on AliExpress](https://a.aliexpress.com/_EIyWvhw)

### Also Compatible With
- Any ESP32-S3 display with LVGL support
- 480×800 displays (adjust coordinates)
- 320×480 displays

## 📦 Installation

### Prerequisites
- **Python 3.11** (Python 3.14 not yet supported by ESPHome)
- **Home Assistant** with ESPHome integration
- **Alarmo** integration (optional, for alarm features)

### Quick Start

1. **Clone this repository**
```bash
git clone https://github.com/YOUR_USERNAME/esphome-rental-display-gizmo-theme.git
cd esphome-rental-display-gizmo-theme
```

2. **Create virtual environment**
```bash
# Windows
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3.11 -m venv venv
source venv/bin/activate
```

3. **Install ESPHome**
```bash
pip install esphome
```

4. **Configure your settings**
```bash
cp secrets.yaml.example secrets.yaml
cp substitutions.yaml.example substitutions.yaml
```

Edit `secrets.yaml`:
```yaml
wifi_ssid: "Your WiFi SSID"
wifi_password: "Your WiFi Password"
api_encryption_key: "YOUR_32_BYTE_BASE64_KEY"
ota_password: "YOUR_OTA_PASSWORD"
```

Edit `substitutions.yaml`:
```yaml
property_name: "Elk Ridge"
living_room_light: "light.living_room"
south_garage_door: "cover.garage_door"
alarm_panel: "alarm_control_panel.alarmo"
# ... add your entity IDs
```

5. **Generate API Encryption Key**
```bash
python -c "import secrets, base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
```

6. **Compile and Upload**

**First time (via USB):**
```bash
esphome run index.yaml
```

**Over-the-Air (OTA) updates:**
```bash
esphome run index.yaml --device your-device.local
```

**Via ESPHome Dashboard:**
```bash
esphome dashboard .
# Open http://localhost:6052
```

## 📁 Project Structure

```
esphome-rental-display-gizmo-theme/
├── index.yaml                    # Main entry point
├── device.yaml                   # Hardware configuration
├── common.yaml                   # Sensors, scripts, globals
├── substitutions.yaml            # Entity IDs (customize this!)
├── secrets.yaml                  # WiFi, API keys (not in git)
│
├── layouts/
│   ├── main.yaml                 # LVGL orchestrator
│   ├── fonts.yaml                # Font definitions
│   ├── colors.yaml               # Color palette
│   ├── update_intervals.yaml     # Live updates (1s refresh)
│   │
│   └── pages/
│       ├── main_status.yaml      # Status overview page
│       ├── alarm_control.yaml    # Alarm control + keypad
│       ├── locks_doors.yaml      # Locks and doors
│       ├── lighting_control.yaml # Light controls
│       └── access_logs.yaml      # Access logs (placeholder)
│
├── assets/
│   └── fonts/
│       └── materialdesignicons-webfont.ttf
│
├── README.md
├── LICENSE
└── .gitignore
```

## 🎨 Customization

### Adding New Entities

**1. Add to `substitutions.yaml`:**
```yaml
kitchen_light: "light.kitchen"
```

**2. Add sensor to `common.yaml`:**
```yaml
binary_sensor:
  - platform: homeassistant
    id: kitchen_light_state
    entity_id: ${kitchen_light}
    attribute: is_on
    internal: true
```

**3. Add UI widget to page YAML:**
```yaml
- obj:
    x: 20
    y: 155
    width: 740
    height: 120
    bg_color: 0x2C2C2E
    radius: 12
    clickable: true
    on_click:
      - homeassistant.service:
          service: light.toggle
          data:
            entity_id: ${kitchen_light}
```

**4. Add update interval:**
```yaml
- lvgl.label.update:
    id: kitchen_light_icon
    text_color: !lambda |-
      return id(kitchen_light_state).state ? 0xFFD700 : 0x8E8E93;
```

### Using Different Icons

Browse icons at: https://pictogrammers.com/library/mdi/

**Formula:** Codepoint `F0335` → LVGL code `\U000F0335`

Add to `layouts/fonts.yaml`:
```yaml
glyphs:
  - "\U000F0335" # lightbulb
  - "\U000F033E" # lock
  - "\U000F0341" # shield-lock
```

### Changing Colors

Edit `layouts/colors.yaml`:
```yaml
color:
  - id: bg_primary
    hex: "1C1C1E"  # Change this!
  - id: accent_blue
    hex: "0A84FF"  # And this!
```

Or use hex directly in pages:
```yaml
bg_color: 0x1C1C1E  # Your custom color
```

## 🔧 Troubleshooting

### Display Not Working
- Verify PSRAM is in octal mode at 80MHz
- Check SPI pins match your hardware

### Touch Not Responding
- Confirm I2C address `0x3B` for AXS15231
- Check SDA/SCL wiring

### Icons Not Showing
- Ensure glyphs are added to font definition
- Check font file is downloaded
- Verify unicode codes are correct

### Countdown Not Updating
- Confirm `alarm_delay_time` sensor exists
- Check Alarmo has delay configured
- Verify 1s update interval is running

### WiFi Connection Issues
- Verify 2.4GHz network (5GHz not supported)
- Check `secrets.yaml` credentials

## 📸 Screenshots

### Main Status Page
![Status Page](assets/screenshots/status.png)

### Alarm Control with Keypad
![Alarm Page](assets/screenshots/alarm.png)

### Locks & Doors
![Locks Page](assets/screenshots/locks.png)

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [ESPHome](https://esphome.io/) - The foundation for this project
- [LVGL](https://lvgl.io/) - Powerful graphics library
- [Pictogrammers](https://pictogrammers.com/) - Material Design Icons
- [Home Assistant](https://www.home-assistant.io/) - Smart home platform
- [gizmo-boss](https://github.com/gizmo-boss/esphome-lvgl-dashboard) - Theme inspiration

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/YOUR_USERNAME/esphome-rental-display-gizmo-theme/issues)
- **Discussions:** [GitHub Discussions](https://github.com/YOUR_USERNAME/esphome-rental-display-gizmo-theme/discussions)
- **Home Assistant Community:** [ESPHome Forum](https://community.home-assistant.io/c/esphome/)

## ⭐ Star History

If you find this project useful, please consider giving it a star! ⭐

## 🚀 Roadmap

- [ ] Access logs implementation
- [ ] Climate control page
- [ ] Energy monitoring
- [ ] Multi-property support
- [ ] Guest mode / kiosk mode
- [ ] Screen brightness automation
- [ ] Auto screen-off timer
- [ ] Notification system

---

**Made with ❤️ for rental property management**

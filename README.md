# NeoKBOverlay

A keyboard overlay application that displays keys being pressed on screen. Supports both X11 and Wayland desktop environments.

## Features

- **Visual keyboard overlay** - See which keys you're pressing in real-time
- **Multiple profiles** - Pre-built layouts (Full Keyboard, WASD, Arrow Keys)
- **Custom editor** - Create your own overlay layouts with drag-and-drop
- **System tray integration** - Control the app from the tray
- **Toggle hotkey** - Show/hide overlay with `Ctrl+Alt+O`
- **Wayland & X11 support** - Works on both desktop environments

## Installation

### Flatpak (Recommended)

```bash
# Install Flatpak if you haven't already
sudo apt install flatpak

# Add the Flathub repository (if not already added)
flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo

# Install NeoKBOverlay
flatpak install flathub com.neokb.overlay

# Run the application
flatpak run com.neokb.overlay
```

### From Source

#### Prerequisites

You need Python 3.11+ and the following dependencies:

```bash
# Ubuntu/Debian
sudo apt install python3-pip python3-pyqt6 evdev

# Or install via pip
pip install -r requirements.txt
```

#### Required Permissions

For keyboard capture to work, you need access to input devices:

```bash
# Option 1: Add your user to the input group
sudo usermod -aG input $USER

# Then log out and back in for changes to take effect

# Option 2: Run with sudo (not recommended for regular use)
sudo python3 -m neokboverlay
```

**Note:** On Wayland, keyboard capture requires the app to have appropriate permissions. Flatpak handles this automatically.

#### Running

```bash
# Clone the repository
git clone https://github.com/NeoDreamer77/NeoKBOverlay.git
cd NeoKBOverlay

# Install dependencies
pip install -r requirements.txt

# Run the application
python3 -m neokboverlay
```

## Usage

### Controls

- **Ctrl+Alt+O** - Toggle overlay visibility
- **Right-click on overlay** - Close/hide (from system tray)
- **Left-click and drag** - Move the overlay window

### System Tray

The app runs in the system tray. Right-click for options:
- Show/Hide Overlay
- Settings
- Editor
- Quit

### Settings

- **Profile** - Choose which key layout to display
- **Opacity** - Adjust overlay transparency
- **Hotkey** - Customize the toggle shortcut
- **Startup** - Configure auto-start options

### Editor

Create custom key layouts:
1. Click "Editor" from the system tray
2. Select or create a new profile
3. Add keys from the sidebar to the grid
4. Save your layout

## Profiles

Three default profiles are included:

- **Full Keyboard** - Shows all standard keys (default)
- **WASD** - Gaming-focused layout
- **Arrow Keys** - Minimal arrow key display

## Troubleshooting

### "No keyboard device found"

- Ensure your user is in the `input` group
- Log out and log back in after adding to the group
- Run `evdev` to list available devices: `python3 -c "import evdev; print([d.path for d in [evdev.InputDevice(p) for p in evdev.list_devices()]])"`

### Overlay not appearing

- Check system tray for the app icon
- Try pressing `Ctrl+Alt+O` to toggle visibility
- Ensure no other application is blocking the overlay

### Wayland issues

- Flatpak is recommended for Wayland as it handles permissions automatically
- If running from source, ensure proper device permissions

## Building

### Flatpak Build

```bash
# Install flatpak-builder if needed
sudo apt install flatpak-builder

# Build the Flatpak
flatpak-builder --user --install build flatpak/com.neokb.overlay.yml
```

## License

MIT License

## Contributing

Contributions are welcome! Please open an issue or submit a pull request on GitHub.
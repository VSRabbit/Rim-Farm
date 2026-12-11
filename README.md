# Rim Farm

[English](README.md) | [简体中文](README_zh.md)

## Project Overview
**Rim Farm** is an innovative hydroponic farming project, integrating intelligent control technology, designed to allow people to grow vegetables and fruits in almost any environment.

### Project Background
As globalization progresses, the vulnerability of food supply chains has become increasingly apparent. Sudden events such as natural disasters, pandemics, or political conflicts can disrupt traditional agricultural production, leading to food shortages. At the same time, rapid urbanization has distanced many people from traditional agriculture, making it harder to access fresh, safe, and healthy food. **Rim Farm** ensures that vegetables and fruits can be grown reliably even in extreme conditions.

### Key Features

- **Green & Low-carbon**: Uses renewable energy sources like solar and wind power
- **Smart Control**: Features advanced automation and sensor systems
- **Cost-effective**: Uses affordable and easily available materials
- **Adaptable**: Works in various environments (indoor/outdoor)
- **Community-focused**: Enables collective farming projects

### Future Outlook
The **Rim Farm** project will continue to evolve, focusing on reducing costs, improving technology, and achieving full automation. Through ongoing innovation, we aim to address global food crises and promote sustainable agriculture.

### Join Us
If you are interested in **Rim Farm**, we welcome your participation in development, testing, and feedback.

---
> *"Let's plant the future together."*

### Configuration

1. Copy `config/config_example.json` to `config/config.json` and fill in your settings.
2. Optionally set the environment variable `RIM_FARM_EMAIL_PASSWORD` to keep the email password out of the config file (it takes precedence over the config value).
3. Install Python dependencies with `pip install -r requirements.txt`; the camera module requires the system tool `libcamera-jpeg` (part of the Raspberry Pi OS camera stack).
4. Run `python src/main.py` — the config file is resolved relative to the project root, so it can be started from any directory.

### Deployment

For stable long-term operation, register Rim Farm as a systemd service and enable the Raspberry Pi hardware watchdog. Two layers of protection:

| Mechanism | Protects against | Configured in |
|---|---|---|
| systemd service (`deploy/rim-farm.service`) | Process crash/exit → auto-restart | This repo |
| Hardware watchdog (`/dev/watchdog`) | Full system hang → auto-reboot | System config |

#### 1. Install the systemd service

1. Adjust `User`, `WorkingDirectory` and `ExecStart` in `deploy/rim-farm.service` to match your setup (the default user on older Raspberry Pi OS is `pi`; `WorkingDirectory` must point to the project root because `config/config.json`, `logs/` and `cam/` resolve relative to it).
2. Install and enable:

   ```bash
   sudo cp deploy/rim-farm.service /etc/systemd/system/rim-farm.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now rim-farm.service
   ```

3. Verify:

   ```bash
   systemctl status rim-farm.service   # should be active (running)
   journalctl -u rim-farm.service -f   # follow application logs
   ```

4. Test auto-restart: `sudo systemctl kill rim-farm.service` — the service should be back within ~10 seconds.

> Notes:
> - The app currently only handles Ctrl+C (SIGINT). systemd stop/restart sends SIGTERM, which terminates the process immediately without GPIO cleanup; the impact is minor since the pump state resyncs within 30 seconds after restart.
> - Do not use `WatchdogSec=` in this unit: the app sends no sd_notify heartbeats, so systemd would restart it every cycle. Process-level keep-alive is handled by `Restart=always`.
> - To pass the email password via environment variable, add `Environment=RIM_FARM_EMAIL_PASSWORD=...` or `EnvironmentFile=` under `[Service]` (mind file permissions).

#### 2. Enable the hardware watchdog (systemd-managed)

Every Raspberry Pi has a built-in hardware watchdog (bcm2835-wdt driver, device `/dev/watchdog`). Whoever holds the device open must "pet" it regularly; if petting stops (system hang), the hardware resets the board — equivalent to a power cycle. The hardware timeout ceiling is about 15 seconds.

Step 1 — enable the device. Add to `/boot/firmware/config.txt` (Bookworm and newer) or `/boot/config.txt` (older releases):

```
dtparam=watchdog=on
```

Reboot, then verify:

```bash
ls -l /dev/watchdog
sudo wdctl                 # should show "Broadcom BCM2835 Watchdog timer"
dmesg | grep -i watchdog   # troubleshooting if the device is missing
```

Step 2 — let systemd pet it. Edit `/etc/systemd/system.conf`:

```ini
[Manager]
RuntimeWatchdogSec=10
RebootWatchdogSec=2min
```

`RuntimeWatchdogSec=10` is the timeout: systemd (PID 1) opens `/dev/watchdog` and pets it regularly (about every 5 seconds); if the kernel or PID 1 hangs, the board resets within about 10 seconds. `RebootWatchdogSec=2min` keeps the watchdog armed during reboots/shutdowns (called `ShutdownWatchdogSec` on older systemd). Values must not exceed the ~15-second hardware ceiling.

Apply and verify:

```bash
sudo systemctl daemon-reexec
sudo wdctl | head -4       # timeout should now show 10 seconds
dmesg | grep -i watchdog
```

#### 3. Testing

Service level (safe):

```bash
sudo systemctl kill rim-farm.service   # verify Restart=always brings it back
sudo systemctl stop rim-farm.service   # process exits immediately (see notes above)
```

Watchdog level (triggers a real reset — run carefully):

```bash
sync
echo 1 | sudo tee /proc/sys/kernel/sysrq
echo c | sudo tee /proc/sysrq-trigger  # crash the kernel immediately
```

The Pi should reset within the watchdog timeout and boot normally. If it stays frozen, the watchdog is not armed — recheck with `sudo wdctl`. Run `sync` first and pick a quiet moment; a crash is risky for writable filesystems.

#### 4. Caveats

- A watchdog reset is, for the SD card, a power cut; frequent resets risk filesystem corruption. For unattended appliances consider a read-only root or write-reduction (e.g. log2ram).
- The watchdog can hide failures: if the Pi reboots repeatedly it looks healthy at a glance. Check `uptime` regularly and inspect `journalctl -b -1 -e` for the end of the previous boot.
- The watchdog cannot help with power loss or brownouts — use an adequately rated PSU.

### Progress Tracking

| Feature           | Development Status |
|-------------------|--------------------|
| Pump control      | ✅ Completed       |
| Camera recording  | ✅ Completed       |
| Email subscription| ✅ Completed       |

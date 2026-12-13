# Rim Farm

[English](README.md) | [简体中文](README_zh.md)

### 设施搭建教程
PVC S 形管道水培设施的图文搭建指南（备料 → 搭建 → 育苗 → 定植 → 管理 → 收获）：

- [简体中文](docs/hydroponics-tutorial-zh.md) | [English](docs/hydroponics-tutorial.md)

### 生长延时
一天中的延时影像（12:00 时刻，白平衡处理）：

![12:00 生长延时](docs/gifs/timelapse_1200.gif)

## 项目简介
**Rim Farm** 是一个创新的水培农业项目，结合了智能控制技术，旨在让人们可以在几乎任何环境下进行蔬菜和水果种植。

### 主要功能

- **定时水泵/气泵控制**：按照配置的时间段自动浇水、换气，无需人工值守
- **定时摄像**：在配置的时间点自动拍摄植物照片并保存到本地，记录完整的生长过程
- **邮件订阅**：订阅者向发件邮箱发送主题包含 `check` 的邮件，系统会自动回复最新的植物照片

### 项目背景
  
在全球化日益发展的今天，食品供应链的脆弱性暴露得愈发明显。突发状况如自然灾害、*情或政治冲突都可能导致传统农业生产的停滞，从而引发严重的食物短缺问题。与此同时，城市化进程加速，许多人逐渐与自然农业失去联系，难以获得新鲜、安全、健康的食材。**Rim Farm** 实现了即使在极端条件下也能稳定生产蔬菜和水果。

### 核心特点

- **低碳环保**：可采用太阳能、风能等可再生能源
- **智能控制**：配备先进的自动化和传感系统
- **经济实惠**：使用经济且易获得的材料
- **适应性强**：适用于各种环境（室内/室外）
- **社区导向**：支持集体农业项目

### 未来展望
**Rim Farm** 项目将不断优化，进一步降低成本、提升技术，并逐步实现全面的智能化和自动化。通过持续创新，我们致力于应对全球食物危机并推动可持续农业发展。

### 加入我们
如果你对 **Rim Farm** 感兴趣，欢迎参与项目的开发、测试与反馈。

---
> *"让我们一起种植未来。"*

### 邮件订阅

Rim Farm 支持通过邮件远程获取植物的最新照片：

**工作流程**

1. 在配置文件 `email.subscribers` 列表中加入你的邮箱地址；
2. 从该邮箱向发件邮箱（`sender_email`）发送一封邮件，主题中包含 `check` 一词（不区分大小写）；
3. 系统每 1 分钟检查一次收件箱，自动识别符合条件的未读邮件并回复最新照片；
4. 每封回复邮件最多附带 6 张最新照片，单张限 5MB、总计限 20MB（超出的自动跳过）。

**邮箱配置（默认使用 QQ 邮箱）**

默认选用 QQ 邮箱是因为申请授权码简单：

1. 登录 QQ 邮箱网页版 → 设置 → 账户，开启 IMAP/SMTP 服务；
2. 生成**授权码**（一串 token，不是 QQ 密码）；
3. 在 `config/config.json` 中填写 `sender_email`，`sender_password` 填授权码。
   也可以不把授权码写进配置文件，改用环境变量 `RIM_FARM_EMAIL_PASSWORD` 提供（环境变量优先于配置文件）。

如需使用其他邮件服务商（Gmail、Outlook 等），只需修改 `src/email_module.py` 中的 IMAP/SMTP 服务器地址（当前为 `imap.qq.com:993` / `smtp.qq.com:465`），其余代码无需改动。

> 安全提示：授权码请妥善保管；`config/config.json` 已被 `.gitignore` 排除，请勿提交到仓库。

### 配置说明

1. 将 `config/config_example.json` 复制为 `config/config.json` 并填写配置。
2. 可选：设置环境变量 `RIM_FARM_EMAIL_PASSWORD` 提供邮箱授权码（token，非账户密码），避免明文写在配置文件里（环境变量优先于配置文件）。
3. 使用 `pip install -r requirements.txt` 安装 Python 依赖；摄像模块依赖系统工具 `libcamera-jpeg`（树莓派 OS 摄像头套件自带）。
4. 运行 `python src/main.py` —— 配置文件按项目根目录解析，可在任意目录启动。
5. `cam/` 中的照片超过 30 天会被自动清理，避免占满 SD 卡（保留天数可通过 `CameraModule.PHOTO_RETENTION_DAYS` 调整）。

### 部署

为保证服务长期稳定运行，可将 Rim Farm 注册为 systemd 服务，并启用树莓派硬件看门狗。两层保护各司其职：

| 机制 | 应对的故障 | 配置位置 |
|---|---|---|
| systemd 服务（`deploy/rim-farm.service`） | 进程崩溃/退出 → 自动拉起 | 本仓库 |
| 硬件看门狗（`/dev/watchdog`） | 整个系统死机 → 自动复位树莓派 | 系统配置 |

#### 1. 安装 systemd 服务

1. 按实际环境修改 `deploy/rim-farm.service` 中的 `User`、`WorkingDirectory`、`ExecStart`
   （默认用户为 `pi` 时可不改；`WorkingDirectory` 必须指向项目根目录，
   因为 `config/config.json`、`logs/`、`cam/` 都按项目根目录解析）。
2. 安装并启用：

   ```bash
   sudo cp deploy/rim-farm.service /etc/systemd/system/rim-farm.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now rim-farm.service
   ```

3. 验证：

   ```bash
   systemctl status rim-farm.service   # 应为 active (running)
   journalctl -u rim-farm.service -f   # 跟踪应用日志
   ```

4. 测试自动重启：`sudo systemctl kill rim-farm.service`，约 10 秒内服务应被重新拉起。

> 说明：
> - 当前程序只响应 Ctrl+C（SIGINT）。systemd 的 stop/restart 发送的是 SIGTERM，进程会被直接终止，
>   来不及执行 GPIO 清理和邮件连接关闭。影响很小：服务重启后水泵状态会在 30 秒内按配置重新同步。
>   如果希望 stop/restart 时也优雅清理，可在 `main.py` 中注册 SIGTERM 处理函数（设置一个
>   `threading.Event`，主循环改为 `while not stop_event.wait(1)`，退出前执行清理）。
> - 不要在本服务单元中使用 `WatchdogSec=`：程序不发送 sd_notify 心跳，systemd 会在每个周期误判服务无响应而反复重启它。进程级保活由 `Restart=always` 负责即可。
> - 如需用环境变量提供邮箱授权码，可在 `[Service]` 段加 `Environment=RIM_FARM_EMAIL_PASSWORD=...` 或 `EnvironmentFile=`（注意文件权限）。

#### 2. 启用硬件看门狗（systemd 喂狗）

树莓派 SoC 内置硬件看门狗（bcm2835-wdt 驱动，设备节点 `/dev/watchdog`）。
谁打开这个设备谁就负责"喂狗"；喂狗停止（系统卡死）时硬件自动复位，等效于断电重启。
**硬件超时上限约 15 秒**，配置值不要超过它。

第一步——启用看门狗设备。在 `/boot/firmware/config.txt`（Bookworm 及更新系统）或 `/boot/config.txt`（更早系统）中加入：

```
dtparam=watchdog=on
```

重启后确认设备存在：

```bash
ls -l /dev/watchdog
sudo wdctl                    # 应显示 Broadcom BCM2835 Watchdog timer
dmesg | grep -i watchdog      # 若设备缺失，用此命令排查
```

第二步——由 systemd 喂狗。systemd 是 PID 1，由它喂狗最简单可靠。编辑 `/etc/systemd/system.conf`：

```ini
[Manager]
RuntimeWatchdogSec=10
RebootWatchdogSec=2min
```

- `RuntimeWatchdogSec=10` 是**超时时间**：systemd 打开 `/dev/watchdog` 并定期喂狗（约每 5 秒一次）；内核或 PID 1 卡死时约 10 秒后硬件复位。
- `RebootWatchdogSec=2min`：重启/关机过程中保持看门狗武装，卡在半途的重启也会被强制完成（旧版 systemd 中叫 `ShutdownWatchdogSec`）。

应用并验证：

```bash
sudo systemctl daemon-reexec
sudo wdctl | head -4          # 超时显示 10 秒即生效
dmesg | grep -i watchdog
```

#### 3. 测试

**服务级**（安全）：

```bash
sudo systemctl kill rim-farm.service   # 验证 Restart=always 拉起
sudo systemctl stop rim-farm.service   # 进程会直接退出（见上文说明）
```

**看门狗级**（会触发真实复位，谨慎执行）：

```bash
sync
echo 1 | sudo tee /proc/sys/kernel/sysrq
echo c | sudo tee /proc/sysrq-trigger   # 立即触发内核崩溃
```

树莓派应在看门狗超时内自动复位并正常启动。若一直卡住说明看门狗未生效，用 `sudo wdctl` 复查。
执行前先 `sync` 并选择合适时间——崩溃对可写文件系统有风险。

#### 4. 注意事项

- 看门狗会"隐藏"故障：如果树莓派反复重启，表面一切正常，实际根因还在。定期用 `uptime` 检查运行时长，用 `journalctl -b -1 -e` 查看上次启动结束前的日志。
- 看门狗无法应对断电或供电不足（brownout），请使用规格足够的电源——供电不稳正是很多"死机"的根源。

### 进度追踪

| 功能      | 开发状态  |
|---------|-------|
| 水泵气泵控制 | ✅已完成  |
| 摄像保存   | ✅已完成  |
| 邮件订阅   | ✅已完成 |

# 🧰 Keyence DL-EN1 GT2 Data Acquisition

Python script that connects to a Keyence DL-EN1 with GT2 amplifier over TCP/IP, polls measurement data, and logs readings to a dated CSV file while also writing rotating logs.

## 📁 Project Layout
- `Code/Keyence_DL_EN1_GT2_Data_Acquisition.py` - main polling script.
- `Code/lib_TCPIP_Socket.py` - TCP/IP client helper used for persistent connections.
- `Code/lib_ContextLogger.py` - context-aware logger with rotation/retention.
- `Keyence DL-EN1_User_Manual.pdf` - device reference manual.
- `Data/` - created on first run; CSV output lives here.
- `Logs/` - created on first run; log files live here.

## ✅ Requirements
- Python 3.9+.
- `requirements.txt` is empty (standard library only).

## 🚀 Quick Start
1) Open a terminal in the repo root.
2) Update the configuration at the top of `Code/Keyence_DL_EN1_GT2_Data_Acquisition.py` to match your device IP/port.
3) Run:
   ```bash
   python Code/Keyence_DL_EN1_GT2_Data_Acquisition.py
   ```
   - Polls the probe every 1 second.
   - Writes `Data/Keyence_GT2_Measurement_YYYYMMDD.csv`.
   - Writes logs under `Logs/`.

## ⚙️ Configuration
Edit the config section near the top of `Code/Keyence_DL_EN1_GT2_Data_Acquisition.py`:
- `measurement_ip`, `measurement_port` - DL-EN1 connection settings.
- `folder_name` - output folder (defaults to `Data`).
- `file_prefix` - CSV/log filename prefix.
- `log_level` - console and file logging level.
- `gt2_command` - DL-EN1/GT2 command map (SR/FR commands).

## 🧾 CSV Output
CSV header:
```
Date,Time,Command,Instance ID,Data Number,Data
```

Example row:
```
12/03/2026,14:22:01,SR,01,038,12345
```

## ℹ️ Notes
- Keep the device reachable on the configured IP/port before starting the script.
- The script reads the GT2 decimal place once on startup, then scales raw data to mm for logging.
- Licensed under the MIT License (`LICENSE`).

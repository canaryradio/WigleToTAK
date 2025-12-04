# WigleToTAK — Quick Start Guide (v5)

<img width="279" alt="Screenshot 2024-03-11 at 12 13 25 AM" src="https://github.com/SignalMedic/WigleToTAK/assets/127666889/1b59d52b-244d-4371-b383-60b5aee7e913">

<br>Basic demonstration of Wigle To TAK https://www.youtube.com/watch?v=msWT8neQEdY<br>

<br>Cemaxecuter has done a much more comprehensive, but easy to follow, video illustrating setup and use of Wigle To TAK https://www.youtube.com/watch?v=FBVEbkGHQsE&t=29s<br>

## Requirements
- Python 3.8+ (tested with Python 3.x)
- Linux or similar POSIX environment recommended (havent tested with windows)
- Network access to target TAK server or multicast group if sending packets externally
Dependencies are listed in `requirements.txt`.
---
## Installation (recommended: virtual environment)
1. Create and activate a virtual environment (recommended):
```bash
python3 -m venv .venv
source .venv/bin/activate
```
2. Install Python dependencies:
```bash
pip install -r requirements.txt
```
3. Verify files are present (project root): `WigletoTAK.py`, `templates/` (contains `WigleToTAKv4.html`), `requirements.txt`.
---
## Running the application
Start the FastAPI server (development):
```bash
python WigletoTAK.py
```
By default the service will listen on `0.0.0.0:8000`. Open your browser to:
```
http://<HOST_IP>:8000/
```
If port 8000 is in use, edit the bottom of `WigletoTAK.py` and change the `uvicorn.run(..., port=8000)` call to another port.
---
## UI Notes
- Frontend is served from `templates/WigleToTAKv4.html`.
- Use `List Files` to populate the file dropdown from a directory path.
- Drag & drop a `.wiglecsv` file into the drop zone to select it for quick broadcast.
- Analysis Mode:
  - `Real-time`: reads file from end and processes new entries (good for streaming)
  - `Post-collection`: reads file in chunks and broadcasts (recommended for large files)
---
## Troubleshooting
- Port already in use: change the `port` argument at the bottom of `WigletoTAK.py` where `uvicorn.run()` is called.

- `ModuleNotFoundError` or missing packages: ensure virtualenv is activated and run `pip install -r requirements.txt`.

- `File does not exist` when starting broadcast: verify the `directory` and `filename` exist and the process has read permissions.

- If large numbers of packets are dropped during `postcollection` processing, consider running on a machine with better network bandwidth or increasing chunk sleep/delays in the broadcast functions.
---
## Development notes & future improvements

- The current implementation keeps whitelist/blacklist in memory. Add persistence (SQLite/Postgres) to retain lists across restarts.
- Add configuration export/import (JSON/YAML) for easier deployments.
- Consider adding authentication to the web UI for production deployment.
---
## Contact / Contributing

If you find issues or want to propose changes, please open an issue in the repository. Contributions are welcome.

---
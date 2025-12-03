# Quick Start - Updated WigleToTAK Install

## Installation Instructions

1. **Install Repository:**
   ``
    #github install


2. **Install dependancies:**
   ```bash
   pip install -r requirements.txt
   ```




2. **Run the application:**
   ```bash
   python WigletoTAK.py
   ```
##Troubleshooting

### Port Already in Use
```bash
# Change port by editing WigletoTAK.py line (bottom):
# uvicorn.run(app, host='0.0.0.0', port=8000)  # Change 8000 to another port
```

### Module Not Found
```bash
# Ensure virtual environment is activated and requirements installed
pip install -r requirements.txt
```
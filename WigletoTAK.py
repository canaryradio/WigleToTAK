import socket
import datetime
import struct
import logging
import time
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import threading
from itertools import islice
from pathlib import Path

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global state
broadcasting = False
broadcast_thread = None
tak_server_ip = '0.0.0.0'
tak_server_port = '6666'
tak_multicast_state = True
default_color_argb = "-65281"  # Default purple
whitelisted_ssids = set()
whitelisted_macs = set()
blacklisted_ssids = {}
blacklisted_macs = {}
analysis_mode = 'realtime'  # Default mode
alert_on_blacklist = False  # Alert when blacklist device found

# Pydantic models
class TAKSettings(BaseModel):
    tak_server_ip: str
    tak_server_port: str

class MulticastState(BaseModel):
    takMulticast: bool

class AnalysisMode(BaseModel):
    mode: str

class DefaultColor(BaseModel):
    color_argb: str

class WhitelistItem(BaseModel):
    ssid: str = None
    mac: str = None

class BlacklistItem(BaseModel):
    ssid: str = None
    mac: str = None
    argb_value: str = None

class BroadcastRequest(BaseModel):
    directory: str
    filename: str

class AlertSettings(BaseModel):
    alert_on_blacklist: bool

# Serve static files
templates_dir = Path(__file__).parent / "templates"
if templates_dir.exists():
    @app.get("/")
    async def index():
        return FileResponse(templates_dir / "WigleToTAKv4.html")

@app.post("/update_tak_settings")
async def update_tak_settings(settings: TAKSettings):
    global tak_server_ip, tak_server_port
    try:
        tak_server_ip = settings.tak_server_ip
        tak_server_port = settings.tak_server_port
        logger.info(f"TAK Server IP and Port updated successfully. New IP: {tak_server_ip}, New Port: {tak_server_port}")
        return {"message": "TAK settings updated successfully!"}
    except Exception as e:
        logger.error(f"Error updating TAK settings: {e}")
        raise HTTPException(status_code=400, detail="Missing TAK Server IP or Port")

@app.post("/update_multicast_state")
async def update_multicast_state(state: MulticastState):
    global tak_multicast_state
    try:
        tak_multicast_state = state.takMulticast
        logger.info(f"TAK Multicast state updated successfully: {tak_multicast_state}")
        return {"message": "TAK Multicast state updated successfully!"}
    except Exception as e:
        logger.error(f"Error updating multicast state: {e}")
        raise HTTPException(status_code=400, detail="Missing TAK Multicast state")

@app.post("/update_analysis_mode")
async def update_analysis_mode(mode: AnalysisMode):
    global analysis_mode
    try:
        if mode.mode in ['realtime', 'postcollection']:
            analysis_mode = mode.mode
            logger.info(f"Analysis mode updated successfully: {analysis_mode}")
            return {"message": "Analysis mode updated successfully!"}
        else:
            raise HTTPException(status_code=400, detail="Invalid analysis mode")
    except Exception as e:
        logger.error(f"Error updating analysis mode: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/update_default_color")
async def update_default_color(color: DefaultColor):
    global default_color_argb
    try:
        default_color_argb = color.color_argb
        logger.info(f"Default color updated successfully: {default_color_argb}")
        return {"message": "Default color updated successfully!"}
    except Exception as e:
        logger.error(f"Error updating default color: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/update_alert_settings")
async def update_alert_settings(settings: AlertSettings):
    global alert_on_blacklist
    try:
        alert_on_blacklist = settings.alert_on_blacklist
        logger.info(f"Alert on blacklist setting updated: {alert_on_blacklist}")
        return {"message": "Alert settings updated successfully!"}
    except Exception as e:
        logger.error(f"Error updating alert settings: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/get_tak_settings")
async def get_tak_settings():
    return {
        "tak_server_ip": tak_server_ip,
        "tak_server_port": tak_server_port
    }

@app.get("/get_multicast_state")
async def get_multicast_state():
    return {"takMulticast": tak_multicast_state}

@app.get("/get_analysis_mode")
async def get_analysis_mode():
    return {"mode": analysis_mode}

@app.get("/get_default_color")
async def get_default_color():
    return {"color_argb": default_color_argb}

@app.get("/get_alert_settings")
async def get_alert_settings():
    return {"alert_on_blacklist": alert_on_blacklist}

@app.get("/list_wigle_files")
async def list_wigle_files(directory: str):
    if not directory:
        raise HTTPException(status_code=400, detail="Directory parameter is missing")
    try:
        files = [f for f in os.listdir(directory) if f.endswith('.wiglecsv')]
        sorted_files = sorted(files, reverse=True)
        return {"files": sorted_files}
    except Exception as e:
        logger.error(f"Error listing files in directory: {e}")
        raise HTTPException(status_code=500, detail="Error listing files in directory")

@app.post("/stop_broadcast")
async def stop_broadcast():
    global broadcasting, broadcast_thread
    try:
        broadcasting = False
        if broadcast_thread and broadcast_thread.is_alive():
            broadcast_thread.join(timeout=5)
        return {"message": "Broadcast stopped successfully"}
    except Exception as e:
        logger.error(f"Error stopping broadcast: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/start_broadcast")
async def start_broadcast(request_data: BroadcastRequest):
    global broadcasting, broadcast_thread
    try:
        directory = request_data.directory
        filename = request_data.filename
        
        if not directory or not filename:
            raise HTTPException(status_code=400, detail="Directory or filename parameter is missing")
        
        full_path = os.path.join(directory, filename)
        if not os.path.exists(full_path):
            raise HTTPException(status_code=404, detail="File does not exist")
        
        logger.info(f'Starting broadcast for file: {filename}')
        logger.info(f'File path: {full_path}')
        broadcasting = True
        broadcast_thread = threading.Thread(target=broadcast_file, args=(full_path,), daemon=False)
        broadcast_thread.start()
        return {"message": f"Broadcast started for file: {filename}"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting broadcast: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/add_to_whitelist")
async def add_to_whitelist(item: WhitelistItem):
    try:
        if item.ssid:
            whitelisted_ssids.add(item.ssid)
            return {"message": f"SSID {item.ssid} added to whitelist"}
        elif item.mac:
            whitelisted_macs.add(item.mac)
            return {"message": f"MAC address {item.mac} added to whitelist"}
        else:
            raise HTTPException(status_code=400, detail="Missing SSID or MAC address")
    except Exception as e:
        logger.error(f"Error adding to whitelist: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/remove_from_whitelist")
async def remove_from_whitelist(item: WhitelistItem):
    try:
        if item.ssid:
            if item.ssid in whitelisted_ssids:
                whitelisted_ssids.remove(item.ssid)
                return {"message": f"SSID {item.ssid} removed from whitelist"}
            else:
                raise HTTPException(status_code=404, detail=f"SSID {item.ssid} not found in whitelist")
        elif item.mac:
            if item.mac in whitelisted_macs:
                whitelisted_macs.remove(item.mac)
                return {"message": f"MAC address {item.mac} removed from whitelist"}
            else:
                raise HTTPException(status_code=404, detail=f"MAC address {item.mac} not found in whitelist")
        else:
            raise HTTPException(status_code=400, detail="Missing SSID or MAC address")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing from whitelist: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/add_to_blacklist")
async def add_to_blacklist(item: BlacklistItem):
    try:
        if item.ssid and item.argb_value:
            blacklisted_ssids[item.ssid] = item.argb_value
            return {"message": f"SSID {item.ssid} with ARGB value {item.argb_value} added to blacklist"}
        elif item.mac and item.argb_value:
            blacklisted_macs[item.mac] = item.argb_value
            return {"message": f"MAC address {item.mac} with ARGB value {item.argb_value} added to blacklist"}
        else:
            raise HTTPException(status_code=400, detail="Missing SSID/MAC or ARGB value")
    except Exception as e:
        logger.error(f"Error adding to blacklist: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/remove_from_blacklist")
async def remove_from_blacklist(item: BlacklistItem):
    try:
        if item.ssid:
            if item.ssid in blacklisted_ssids:
                del blacklisted_ssids[item.ssid]
                return {"message": f"SSID {item.ssid} removed from blacklist"}
            else:
                raise HTTPException(status_code=404, detail=f"SSID {item.ssid} not found in blacklist")
        elif item.mac:
            if item.mac in blacklisted_macs:
                del blacklisted_macs[item.mac]
                return {"message": f"MAC address {item.mac} removed from blacklist"}
            else:
                raise HTTPException(status_code=404, detail=f"MAC address {item.mac} not found in blacklist")
        else:
            raise HTTPException(status_code=400, detail="Missing SSID or MAC address")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing from blacklist: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/get_whitelist")
async def get_whitelist():
    return {"ssids": list(whitelisted_ssids), "macs": list(whitelisted_macs)}

@app.get("/get_blacklist")
async def get_blacklist():
    return {"ssids": blacklisted_ssids, "macs": blacklisted_macs}

def read_file(filename, start_position):
    with open(filename, 'r') as file:
        file.seek(start_position)
        for line in file:
            yield line.strip().split(',')

def broadcast_file(full_path, multicast_group='239.2.3.1', port=6969):
    if analysis_mode == 'realtime':
        broadcast_file_realtime(full_path, multicast_group, port)
    else:
        broadcast_file_postcollection(full_path, multicast_group, port)

def broadcast_file_realtime(full_path, multicast_group='239.2.3.1', port=6969):
    logger.info(f'Broadcasting in real-time mode for file: {full_path}')
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(0.2)
    ttl = struct.pack('b', 1)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, ttl)

    last_position = 0
    processed_macs = set()
    while broadcasting:
        logger.debug(f"Broadcasting CoT XML packets from file: {full_path}, last position: {last_position}")
        for fields in read_file(full_path, last_position):
            if len(fields) >= 10:
                mac, ssid, authmode, firstseen, channel, rssi, currentlatitude, currentlongitude, altitudemeters, accuracymeters, device_type = fields[:11]
                # Check both MAC and SSID against whitelists
                if mac not in processed_macs and \
                   not (whitelisted_macs and mac in whitelisted_macs) and \
                   not (whitelisted_ssids and ssid in whitelisted_ssids):
                    cot_xml_payload = create_cot_xml_payload_point(mac, ssid, firstseen, channel, rssi, currentlatitude, currentlongitude, altitudemeters, accuracymeters, authmode, device_type)
                    logger.debug(f"Sending CoT XML packet: {cot_xml_payload}")
                    # Send the CoT XML packet
                    if tak_multicast_state:
                        # Send to multicast if multicast is enabled
                        sock.sendto(cot_xml_payload.encode(), (multicast_group, port))
                    
                    if tak_server_ip and tak_server_port:
                        # Send to user-defined IP and Port if available
                        sock.sendto(cot_xml_payload.encode(), (tak_server_ip, int(tak_server_port)))

                    # Alert if blacklisted
                    if alert_on_blacklist and (mac in blacklisted_macs or ssid in blacklisted_ssids):
                        logger.warning(f"ALERT: Blacklisted device found - MAC: {mac}, SSID: {ssid}")

                    processed_macs.add(mac)  # Add MAC address to processed set
        # Update the last position
        last_position = os.path.getsize(full_path)
        time.sleep(0.1)
        
    sock.close()

def broadcast_file_postcollection(full_path, multicast_group='239.2.3.1', port=6969, chunk_size=100):
    logger.info(f'Broadcasting in post-collection mode for file: {full_path}')
    setup_socket_and_broadcast(full_path, multicast_group, port, chunk_size)

def setup_socket_and_broadcast(full_path, multicast_group, port, chunk_size):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(0.2)
    ttl = struct.pack('b', 1)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, ttl)

    with open(full_path, 'r') as file:
        processed_entries = set()
        while broadcasting:
            lines = list(islice(file, chunk_size))
            if not lines:
                break

            for line in lines:
                fields = line.strip().split(',')
                if len(fields) >= 10:
                    mac, ssid, authmode, firstseen, channel, rssi, currentlatitude, currentlongitude, altitudemeters, accuracymeters, device_type = fields[:11]
                    # Check both MAC and SSID against whitelists
                    if (mac not in processed_entries and ssid not in processed_entries) and \
                       not (whitelisted_ssids and ssid in whitelisted_ssids) and \
                       not (whitelisted_macs and mac in whitelisted_macs):
                        cot_xml_payload = create_cot_xml_payload_point(mac, ssid, firstseen, channel, rssi, currentlatitude, currentlongitude, altitudemeters, accuracymeters, authmode, device_type)
                        if tak_multicast_state:
                            sock.sendto(cot_xml_payload.encode(), (multicast_group, port))
                        if tak_server_ip and tak_server_port:
                            sock.sendto(cot_xml_payload.encode(), (tak_server_ip, int(tak_server_port)))

                        # Alert if blacklisted
                        if alert_on_blacklist and (mac in blacklisted_macs or ssid in blacklisted_ssids):
                            logger.warning(f"ALERT: Blacklisted device found - MAC: {mac}, SSID: {ssid}")

                        processed_entries.add(mac)
                        processed_entries.add(ssid)
            time.sleep(0.1)
    sock.close()

def create_cot_xml_payload_point(mac, ssid, firstseen, channel, rssi, currentlatitude, currentlongitude, altitudemeters, accuracymeters, authmode, device_type):
    remarks = f"Channel: {channel}, RSSI: {rssi}, AltitudeMeters: {altitudemeters}, AccuracyMeters: {accuracymeters}, Authentication: {authmode}, Device: {device_type}, MAC: {mac}"
    # Get color from blacklist, or use default
    color_argb = blacklisted_ssids.get(ssid, blacklisted_macs.get(mac, default_color_argb))
    return f'''<?xml version="1.0"?>
    <event version="2.0" uid="{mac}-{firstseen}" type="b-m-p-s-m"
    time="{datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.995Z')}"
    start="{datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.995Z')}"
    stale="{(datetime.datetime.utcnow() + datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%S.995Z')}"
    how="m-g">
        <point lat="{currentlatitude}" lon="{currentlongitude}" hae="999999" ce="35.0" le="999999" />
        <detail>
            <contact endpoint="" phone="" callsign="{ssid}" />
            <precisionlocation geopointsrc="gps" altsrc="gps" />
            <remarks>{remarks}</remarks>
            <color argb="{color_argb}"/>
        </detail>
    </event>'''

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)

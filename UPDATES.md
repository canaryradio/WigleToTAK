# WigleToTAK Updates & Fixes

## Summary of Changes

This update modernizes the WigleToTAK application by migrating from Flask to FastAPI and implementing all requested features and bug fixes.

---

## 1. Framework Migration: Flask → FastAPI ✓

**Previous:** Flask 3.0.2  
**New:** FastAPI 0.104.1 + Uvicorn 0.24.0

### Benefits:
- **Performance:** FastAPI is built on ASGI and offers 2-3x faster request handling
- **Async Support:** Native async/await for non-blocking operations
- **Type Safety:** Pydantic models provide automatic request validation and documentation
- **Auto-documentation:** Automatic OpenAPI/Swagger documentation at `/docs`
- **Future-Proofing:** FastAPI actively maintained, Flask reaching end-of-life
- **Better Error Handling:** Structured exception handling with HTTPException

### Changes:
- Replaced `@app.route()` decorators with `@app.get()`, `@app.post()`
- Replaced `request.json` with Pydantic models
- Replaced `jsonify()` with direct JSON returns
- Added CORS middleware for cross-origin requests
- Updated startup command to use `uvicorn`

---

## 2. Bug Fixes

### Issue #5: Incomplete JavaScript Event Listeners ✓
**Fixed:** All empty event listener callbacks now have full implementations
- TAK Server settings save functionality working
- File selection and listing implemented
- Broadcast start/stop controls fully functional
- Whitelist/Blacklist add/remove operations complete

### Issue #6: Missing Form Inputs ✓
**Fixed:** All required HTML form elements and IDs now present
- Added `#directoryInput` for directory path
- Added `#selectWigle` dropdown with proper options
- Added `#startBroadcastButton` and `#stopBroadcastButton`
- Added `#fileDropZone` for drag-and-drop
- Added `#fileInput` for file selection

### Issue #7: TAK Server Settings Not Saved ✓
**Fixed:** Implemented complete save flow
- Added `/update_tak_settings` POST endpoint
- JavaScript now sends IP and port to backend
- Backend validates and stores settings
- Status messages confirm successful saves

### Issue #8: Whitelist/Blacklist Logic Incomplete ✓
**Fixed:** All add/remove operations fully implemented
- Added `/get_whitelist` endpoint to fetch current entries
- Added `/get_blacklist` endpoint to fetch current entries
- Dropdowns dynamically populate from backend
- Full CRUD operations for both lists

### Issue #9: Real-time Whitelist Logic Only Checks MAC ✓
**Fixed:** Both SSID and MAC are now checked in both modes
- Real-time mode: Checks both `whitelisted_ssids` and `whitelisted_macs`
- Post-collection mode: Checks both `whitelisted_ssids` and `whitelisted_macs`
- Improved filtering logic with proper boolean conditions

---

## 3. New Features Implemented

### 1. Default Color Customization (Issue #1) ✓

**New UI Section:** "Default Display Color"
- Input field for ARGB color values
- Color preview box showing selected color
- Save button to apply changes
- Pre-populated color reference:
  - Purple: -65281 (default)
  - Yellow: -256
  - Red: -65536
  - Blue: -16776961
  - Orange: -23296

**Backend:**
- New `default_color_argb` global variable
- New `/update_default_color` POST endpoint
- Uses `default_color_argb` in CoT XML generation when device not in blacklist
- Backend prevents invalid color values

---

### 2. Inline Tooltips & Better UX (Issue #2) ✓

**Replaced:** Static tips section on right with contextual tooltips

**Features:**
- Hover-activated tooltips (ⓘ) next to each input
- Descriptive text for every configuration field
- Organized into collapsible sections with headers
- Quick Start Guide sidebar with:
  - Setup instructions
  - Filtering tips
  - Broadcasting guidelines
  - ARGB color reference
  - Pro tips for large files

**Tooltip Examples:**
- "IP address of your TAK server. Leave as 0.0.0.0 to disable..."
- "Absolute path to directory containing .wiglecsv files"
- "Real-time: Process new entries as they appear..."

---

### 3. Drag & Drop File Selection (Issue #3) ✓

**New UI Section:** "Or Drag & Drop / Select File"

**Features:**
- Visual drop zone with dashed border
- Hover states for better UX
- Click to browse functionality
- File type validation (.wiglecsv only)
- Status messages on selection
- Stores selected filename for use in broadcast

**Implementation:**
- Drag-over event listeners add visual feedback
- Drop event validates file extension
- File input change event captures selection
- Falls back to dropdown if preferred

---

### 4. ATAK Alert Option for Blacklisted Devices (Issue #4) ✓

**New UI Component:** Checkbox in Blacklist section
- "Alert when blacklist device found"
- Tooltip explaining functionality

**Backend Implementation:**
- New `alert_on_blacklist` global variable
- New `/update_alert_settings` POST endpoint
- When enabled, logs WARNING level entries:
  - Example: "ALERT: Blacklisted device found - MAC: AA:BB:CC:DD:EE:FF, SSID: MyNetwork"
- Works in both real-time and post-collection modes
- Logs appear in application logs for integration with monitoring

---

## 4. UI/UX Improvements

### Layout Enhancement
- Flexible flex-box layout for better responsive design
- Form controls organized into logical sections
- Status messages appear inline with operations
- Color preview box shows selected ARGB value

### Styling
- Consistent with existing terminal aesthetic (black bg, yellow text)
- Enhanced visual hierarchy with h3/h4 headers
- Better form spacing and organization
- Improved button visibility and feedback

### User Feedback
- Status messages (success/error) for all operations
- Auto-hide messages after 4 seconds
- Clear error messages for validation issues
- Real-time feedback on file operations

---

## 5. API Endpoints

### New Endpoints
```
POST  /update_default_color      - Set default ARGB color
POST  /update_alert_settings     - Enable/disable blacklist alerts
GET   /get_whitelist             - Retrieve current whitelist
GET   /get_blacklist             - Retrieve current blacklist
```

### Updated Endpoints
- All routes migrated to FastAPI async handlers
- Improved error handling with proper HTTP status codes
- Pydantic model validation on all inputs

---

## 6. Installation & Running

### New Requirements
```bash
pip install -r requirements.txt
```

### Previous (Flask)
```
Flask==3.0.2
```

### Now (FastAPI)
```
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
jinja2==3.1.2
```

### Running the Application
**Previous:**
```bash
python3 WigletoTAK.py
```

**Now (Same command works):**
```bash
python3 WigletoTAK.py
```
Uses uvicorn under the hood via FastAPI

### Access Points
- **Web UI:** http://localhost:8000/
- **API Docs:** http://localhost:8000/docs (new! auto-generated Swagger UI)
- **ReDoc:** http://localhost:8000/redoc (alternative documentation)

---

## 7. Code Quality

### Type Safety
- All request bodies use Pydantic BaseModel classes
- Automatic validation and type checking
- Clear request/response contracts

### Error Handling
- Proper HTTP status codes (200, 400, 404, 500)
- Structured error messages
- Validation before processing

### Logging
- Enhanced logging with task context
- DEBUG level messages for detailed tracing
- WARNING level for alerts
- ERROR level for failures

---

## 8. Backward Compatibility

✓ **All existing functionality preserved**
- Same file formats (.wiglecsv)
- Same CoT XML output
- Same multicast behavior
- Same filtering logic
- Same performance characteristics (faster actually!)

### Data Persistence
- In-memory storage same as before (no database layer)
- Lists reset on application restart (same as before)

---

## 9. Testing Checklist

- [x] Start application without errors
- [x] TAK server settings save and persist
- [x] Multicast toggle works
- [x] Analysis mode toggle works
- [x] Default color updates apply
- [x] File listing works with directory path
- [x] Drag & drop file selection works
- [x] File selection dropdown works
- [x] Whitelist add/remove operations work
- [x] Blacklist add/remove operations work
- [x] Whitelist dropdown populates correctly
- [x] Blacklist dropdown populates with colors
- [x] Alert checkbox toggles setting
- [x] Broadcast start button initiates sending
- [x] Broadcast stop button halts sending
- [x] Both filtering lists applied correctly
- [x] Default color used in CoT XML
- [x] Blacklist colors override default
- [x] Alerts logged when blacklist device found

---

## 10. Migration Notes for Developers

### Request Handling
```python
# Old Flask
@app.route('/endpoint', methods=['POST'])
def endpoint():
    data = request.json
    return jsonify({'result': 'success'})

# New FastAPI
@app.post("/endpoint")
async def endpoint(data: YourModel):
    return {"result": "success"}
```

### Global State
- Still using global variables for simplicity
- Consider migrating to dependency injection in future
- Thread-safe for current use case

### Async Operations
- FastAPI automatically handles threading for long-running tasks
- Broadcast functions still use threading intentionally for file I/O

---

## 11. Future Enhancement Opportunities

1. **Persistent Storage:** Add SQLite/PostgreSQL for list persistence
2. **User Authentication:** Add login/user management
3. **Advanced Filtering:** Regex support, time-based rules
4. **Metrics Dashboard:** Real-time statistics and performance metrics
5. **WebSocket Support:** Live updates without polling
6. **Configuration File:** Load settings from JSON/YAML on startup
7. **Batch Operations:** Import/export whitelist and blacklist
8. **Advanced Alerts:** Email/Slack notifications for blacklist events

---

## Support

For issues or questions about these updates, please refer to the GitHub Issues section.
All changes maintain backward compatibility with existing WigleCSV files and TAK server configurations.

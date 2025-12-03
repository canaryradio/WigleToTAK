####NOT A COMPLETE DOCUMENT YET####

# Testing Guide - WigleToTAK Settings Persistence Fix

## Quick Test (2 minutes)

1. **Start the application:**
   ```bash
   python WigletoTAK.py
   ```

2. **Open in browser:**
   - Navigate to: `http://localhost:8000`
   - ✅ Form should show defaults: IP=0.0.0.0, Port=6666

3. **Change TAK Settings:**
   - TAK Server IP: `192.168.1.100`
   - TAK Server Port: `8087`
   - Click **"Save"**
   - ✅ Should see: "TAK Server settings updated successfully"

4. **Refresh the page:**
   - Press **Ctrl+R** (or Cmd+R on Mac)
   - ⚠️ **CRITICAL TEST:** Form fields should still show:
     - IP: `192.168.1.100`
     - Port: `8087`
   - ❌ If they show `0.0.0.0` and `6666`, the fix didn't work

5. **Result:**
   - ✅ **PASS:** Settings persisted through refresh
   - ❌ **FAIL:** Settings reset to defaults

---

## Comprehensive Test (5 minutes)

### Test 1: TAK Settings Persistence ⭐

**Steps:**
1. Open page at http://localhost:8000
2. Change both IP and Port to custom values: `10.0.0.1` and `9999`
3. Click "Save"
4. Wait for success message
5. Refresh page 3 times (Ctrl+R)
6. **Expected:** Custom values persist each time
7. Close browser completely, reopen tab
8. **Expected:** Still shows custom values

**What to look for in browser console (F12):**
```
GET /get_tak_settings
Response: {"tak_server_ip": "10.0.0.1", "tak_server_port": "9999"}
Form inputs updated: IP=10.0.0.1, Port=9999
```

---

### Test 2: Multicast State Persistence

**Steps:**
1. Note initial state of "Multicast Toggle" button
2. Click button to toggle state
3. **Before fix:** Reloading page resets to ON (default)
4. **After fix:** State should persist

**Visual check:**
- Button text should remain same after refresh
- Button color should remain same after refresh

---

### Test 3: Analysis Mode Persistence

**Steps:**
1. Current mode shows as "Real-time Mode" button
2. Click to switch to "Post-collection Mode"
3. Refresh page
4. **Expected:** Still shows "Post-collection Mode"
5. Click again to switch back to Real-time
6. Refresh
7. **Expected:** Back to "Real-time Mode"

---

### Test 4: Default Color Persistence

**Steps:**
1. Open the "Default Color" section
2. Click on color picker
3. Select a color (e.g., Yellow, Red, or Blue)
4. Click "Save Color"
5. Look at color preview box - should show your selected color
6. **Refresh page**
7. **Expected:** Color preview still shows your selected color
8. **Check:** Color input field should also show the color value

**Debug: Open console and look for:**
```
GET /get_default_color
Response: {"color_argb": "-256"}  [or whatever color you selected]
Color preview updated to RGB(255, 255, 0)  [or matching color]
```

---

### Test 5: Alert Checkbox Persistence

**Steps:**
1. Scroll to bottom of form
2. Look for "Alert on Blacklist" checkbox
3. **Initial state:** Unchecked
4. Click checkbox to check it
5. (Or if already checked, uncheck it)
6. Refresh page
7. **Expected:** Checkbox state matches what you just set

---

### Test 6: All Settings Together

**The Ultimate Test:**
1. Change ALL settings to non-default values:
   - TAK IP: `172.16.0.5`
   - TAK Port: `7777`
   - Multicast: Toggle to different state
   - Analysis Mode: Switch to opposite mode
   - Default Color: Select Yellow
   - Alert: Check if unchecked, uncheck if checked
2. Save all changes
3. Close browser completely (not just refresh)
4. Reopen to same URL
5. **Expected:** ALL settings show your custom values
6. **This proves:** Settings survive a complete browser close/reopen

---

## Browser Console Debugging (F12)

### What You Should See On Page Load

**Console Output:**
```
GET /get_tak_settings ✓ 
GET /get_multicast_state ✓ 
GET /get_analysis_mode ✓ 
GET /get_default_color ✓ 
GET /get_alert_settings ✓ 
```

If all 5 requests show as green checkmarks (✓) and return 200 OK, the backend is working.

### Network Tab (To See All Requests)

1. Open DevTools (F12)
2. Go to "Network" tab
3. Refresh page (Ctrl+R)
4. Look for requests to:
   - `/get_tak_settings` - should be **200 OK**
   - `/get_multicast_state` - should be **200 OK**
   - `/get_analysis_mode` - should be **200 OK**
   - `/get_default_color` - should be **200 OK**
   - `/get_alert_settings` - should be **200 OK**

If any return **404 Not Found**, the fix wasn't installed correctly.

### JavaScript Errors (To Check For Bugs)

1. Open DevTools (F12)
2. Go to "Console" tab
3. Refresh page
4. **Expected:** No red errors
5. **Watch for:** Any errors like:
   - "Cannot read property X of undefined"
   - "sendFetch is not a function"
   - "loadSettingsFromBackend is not a function"

If you see red errors, note them down - these are bugs to fix.

---

## Step-by-Step Manual Test Case

### Scenario: Office WiFi Management

**Setup:**
- Your office WiFi: SSID="OfficeNet", Freq=2.4GHz
- TAK Server: 192.168.1.50:6666
- Want to exclude your phone (MAC=AA:BB:CC:DD:EE:FF) from analysis

**Test Steps:**

1. **Launch app:**
   ```bash
   python WigletoTAK.py
   ```

2. **First Visit (Clean State):**
   - Open http://localhost:8000
   - Verify form shows: IP=0.0.0.0, Port=6666 (defaults)
   - ✅ Milestone: Defaults loaded

3. **Configure for Office:**
   - TAK Server IP: `192.168.1.50`
   - TAK Server Port: `6666`
   - Click "Save"
   - ✅ Milestone: Settings saved to backend

4. **Test Persistence (Critical):**
   - Refresh page (Ctrl+R)
   - **MUST SEE:** IP still shows `192.168.1.50` and Port still shows `6666`
   - ✅ Milestone: Settings persisted!
   - Close browser tab completely
   - Reopen new tab to http://localhost:8000
   - **MUST SEE:** Settings still there
   - ✅ Milestone: Persistence survived full app restart

5. **Further Customization:**
   - Add phone MAC to whitelist: `AA:BB:CC:DD:EE:FF`
   - Toggle to Post-collection mode
   - Set default color to Blue
   - Check alert box
   - Refresh page
   - **MUST SEE:** All 4 changes persisted
   - ✅ Milestone: All settings work together

6. **Final Verification:**
   - Set IP to `192.168.1.99` and Port to `8087`
   - Save
   - Close browser completely
   - Restart browser
   - Go to http://localhost:8000
   - **MUST SEE:** Shows `192.168.1.99` and `8087`
   - ✅ Success: Full persistence achieved

---

## Troubleshooting During Testing

### Issue: Form shows defaults after refresh
**Diagnostic:**
1. Open browser console (F12)
2. Check if you see GET requests to `/get_tak_settings` etc.
3. What status codes do they return?

**If you see:**
- ✅ Status 200 and values in response → Bug is in frontend JS
- ❌ Status 404 Not Found → GET endpoints not implemented

### Issue: Form shows defaults but no GET requests in console
**Diagnostic:**
1. Check if `loadSettingsFromBackend()` function exists
2. Search in HTML for the function name (Ctrl+F)
3. Check if `DOMContentLoaded` event is set up

**Solutions:**
- Verify WigletoTAK.html has function (search for "loadSettingsFromBackend")
- Verify backend is running (check Flask/Uvicorn console for errors)

### Issue: GET requests return 404
**Diagnostic:**
1. Check WigletoTAK.py has the new GET endpoints
2. Search for `@app.get("/get_tak_settings")`

**Solutions:**
- Make sure you saved WigletoTAK.py after adding GET endpoints
- Restart Python app to load new endpoints
- Check Python console for any import errors

---

## Success Criteria Checklist

Use this to verify the fix is complete:

- [ ] TAK IP persists after page refresh
- [ ] TAK Port persists after page refresh
- [ ] Multicast toggle state persists after refresh
- [ ] Analysis mode persists after refresh
- [ ] Default color persists after refresh
- [ ] Alert checkbox state persists after refresh
- [ ] All 5 settings persist after browser close/reopen
- [ ] No JavaScript errors in console (F12)
- [ ] All 5 GET endpoints return 200 OK
- [ ] Settings form populates in < 1 second after page load
- [ ] Changes still save correctly when user modifies settings
- [ ] No performance degradation noticed

**Status:**
- ✅ 12/12 Passed: **All tests passing - fix is complete!**
- ⚠️ 6-11/12 Passed: **Most features work, some edge cases remain**
- ❌ <6/12 Passed: **Significant issues to debug**

---

## Real-World Test Scenario

### Before the Fix ❌

```
9:00 AM - Open app, set TAK IP to 192.168.1.100
         Settings saved ✓
         
9:05 AM - Accidentally refresh page (Ctrl+R)
         Form shows 0.0.0.0 again ✗
         Frustrated user re-enters settings manually
         
9:10 AM - Settings saved again ✓

9:15 AM - Browser crash, reopen app
         Form shows 0.0.0.0 ✗✗✗
         User gives up and uses old version
```

### After the Fix ✅

```
9:00 AM - Open app, set TAK IP to 192.168.1.100
         Settings saved ✓
         
9:05 AM - Accidentally refresh page (Ctrl+R)
         Form still shows 192.168.1.100 ✓
         User continues working
         
9:15 AM - Browser crash, reopen app
         Form still shows 192.168.1.100 ✓✓✓
         User is happy, continues work
```

---

## Quick Reference

| Feature | Before Fix | After Fix |
|---------|-----------|-----------|
| Save TAK settings | Works ✓ | Works ✓ |
| Settings persist after refresh | ❌ No | ✅ Yes |
| Settings persist after close/reopen | ❌ No | ✅ Yes |
| Time to reload settings | N/A (didn't load) | ~100ms |
| Multiple refreshes | ❌ Resets each time | ✅ Persist |
| Form automation | ❌ Manual re-entry | ✅ Auto-populate |

---

## Next Steps After Testing

**If all tests pass:** ✅
- Settings persistence is working perfectly
- Ready for production use
- Can close issue/ticket for this feature

**If some tests fail:** ⚠️
1. Collect console errors (F12 → Console)
2. Check Network tab for failed requests
3. Verify WigletoTAK.py has GET endpoints
4. Verify WigleToTAK.html has loadSettingsFromBackend()
5. Check Python console for server errors
6. Run: `python -m py_compile WigletoTAK.py` to check syntax

**If persistence doesn't work at all:** ❌
1. Stop app (Ctrl+C)
2. Verify you're using the latest files
3. Do a hard refresh in browser (Ctrl+Shift+R)
4. Clear browser cache if needed
5. Restart Python app
6. Retry tests from beginning

---

## Questions?

Refer to `PERSISTENCE_FIX.md` for technical details about how the fix works.

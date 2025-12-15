# Bugfix v2.0.1 - Audio Backup Data Type Error

## Issue

**Error Message:**
```
Processing error: 'bytes' object has no attribute 'astype'
```

**Cause:**
The audio backup system was expecting numpy arrays but receiving raw bytes from the audio capture system.

**Impact:**
- Audio backup feature would crash during recording
- Transcription would fail with this error repeatedly

---

## Root Cause

The audio flow has different data types at different stages:

1. **Audio Capture** → outputs `bytes` (raw int16 PCM data)
2. **Buffer Manager** → converts to `float32` numpy array
3. **Transcription Engine** → expects `float32` numpy array

The audio backup was trying to save at step 1 (bytes), but the code assumed it would receive numpy arrays.

---

## Fix

**File Modified:** `SessionNoteTaker/audio_backup.py`

**Changed `save_chunk()` method** to handle both data types:

```python
def save_chunk(self, audio_data, sample_rate=16000):
    # Handle both bytes and numpy arrays
    if isinstance(audio_data, bytes):
        # Already int16 bytes from audio capture
        audio_bytes = audio_data
        duration = len(audio_data) / (2 * sample_rate)
    elif isinstance(audio_data, np.ndarray):
        # Convert float32 numpy to int16 bytes
        if audio_data.dtype == np.float32:
            audio_int16 = (audio_data * 32767).astype(np.int16)
        else:
            audio_int16 = audio_data.astype(np.int16)
        audio_bytes = audio_int16.tobytes()
        duration = len(audio_data) / sample_rate
    else:
        print(f"Warning: Unknown audio data type: {type(audio_data)}")
        return

    # Save as WAV file (rest of method)
    ...
```

---

## Testing

**Test Script:** `test_audio_types.py`

Run to verify fix:
```bash
cd SessionNoteTaker
python test_audio_types.py
```

Expected output:
```
Test 1: Saving audio as bytes
✓ Bytes saved successfully

Test 2: Saving audio as float32 numpy array
✓ Float32 array saved successfully

Test 3: Saving audio as int16 numpy array
✓ Int16 array saved successfully

Test 4: Recovering audio
✓ Recovered 3 chunks
```

---

## Resolution

✅ Audio backup now works correctly
✅ Handles both bytes and numpy arrays
✅ No more 'astype' errors during recording
✅ Transcription proceeds normally

---

## Migration

**If you have v2.0 installed:**

Just update `audio_backup.py` - no other changes needed.

**If you're getting this error:**

1. Update to v2.0.1 (this fix)
2. Restart SessionNoteTaker
3. Try recording again

---

## Version Info

**Version:** 2.0.1
**Release Date:** December 2025
**Type:** Bugfix
**Severity:** High (blocks audio backup feature)
**Status:** ✅ Fixed

---

**Sorry for the inconvenience!** This should be working now. 🎲

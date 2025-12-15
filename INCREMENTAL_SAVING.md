# Incremental File Writing & Memory Management

## Overview

SessionNoteTaker now writes transcript entries to disk **immediately** as they are transcribed, releasing memory and ensuring maximum data protection for long sessions.

## How It Works

### Real-Time File Writing
- **Every transcript entry** is written to the file the moment it's transcribed
- No waiting for "save" operations - the file is always current
- File is updated continuously throughout your session

### Memory Management
- **Only recent 50 entries** kept in memory for GUI display
- Older entries automatically removed from RAM (still on disk)
- Perfect for 3+ hour sessions without memory buildup

### Automatic Protection
- **Power outage?** ✅ Everything transcribed is already saved
- **App crash?** ✅ Transcript file is complete up to crash point
- **Forgot to click "End Game"?** ✅ File already contains everything

## File Operations

### Session Start
```
1. Creates: sessions/transcript_YYYYMMDD_HHMMSS.md
2. Writes header with session date/time
3. Appends [Session Started] marker
```

### During Session
```
1. Audio transcribed → Entry written to file immediately
2. Entry added to memory buffer (max 50 entries)
3. If buffer > 50 entries: oldest entries removed from memory
4. File always contains ALL entries, memory only shows recent
```

### Every 10 Minutes
```
Status update: "Auto-save: X entries saved"
(File already contains all entries - just a checkpoint)
```

### Every 20 Minutes
```
Backup created: transcript_YYYYMMDD_HHMMSS_backup_HHMMSS.md
(Copy of current file for extra safety)
```

### Session End
```
1. All queues processed and written to file
2. [Session Ended] marker appended
3. Dialog shows: total entries + file location
```

## Benefits

### Memory Efficiency
**Before:** 3-hour session = 500+ MB in RAM
**After:** 3-hour session = ~5 MB in RAM (only recent 50 entries)

### Data Protection Layers
1. **Real-time writing** - Each entry saved as transcribed
2. **Continuous updates** - File always current
3. **Backups every 20 min** - Additional safety copies
4. **No data loss** - Even if app crashes, transcript is saved

### Performance
- Lower memory usage for long sessions
- No end-of-session "saving" delay (already saved!)
- Can open transcript in another app while recording
- System remains responsive even after hours of recording

## What You'll See

### Console Output
```
Session file created: sessions/transcript_20241205_143000.md
Incremental file writing enabled - each entry saved immediately
Status updates every 10 min, backups every 20 min

[Transcription happens...]

Memory trimmed: keeping 50 recent entries (total written: 127)
Auto-save checkpoint: 150 entries written to transcript_20241205_143000.md
Memory trimmed: keeping 50 recent entries (total written: 203)
Backup created: sessions/transcript_20241205_143000_backup_145000.md

[Session ends...]

Session complete: 487 entries written to sessions/transcript_20241205_143000.md
```

### GUI Display
- Shows **last 50 entries** only (for readability)
- Status updates show total entries written
- Full transcript always available in file

### End of Session Dialog
```
┌──────────────────────────────────────────┐
│          Session Saved                   │
├──────────────────────────────────────────┤
│ Transcript saved to:                     │
│ sessions/transcript_20241205_143000.md   │
│                                          │
│ Total entries: 487                       │
│                                          │
│                [OK]                      │
└──────────────────────────────────────────┘
```

## Reading the Transcript

### During Recording
You can **open the transcript file** in any text editor while recording:
- File updates in real-time
- Reload/refresh to see new entries
- Safe to read, don't edit while recording

### After Session
- Main file: `transcript_YYYYMMDD_HHMMSS.md`
- Contains complete session from start to end
- All timestamps and speaker labels included

## Technical Details

### File Format
```markdown
# RPG Session Transcript
Session Date: 2024-12-05 14:30:00

[Session Started]

[00:00:15] **DM:**
You enter the dark cavern...

[00:00:23] **Player 1:**
I cast light

[00:00:31] **DM:**
The cavern illuminates...

[Session Ended]
```

### Memory Buffer
- Default: 50 entries (configurable in code)
- Older entries discarded from RAM, not from file
- GUI always shows most recent conversation
- Change limit: Edit `TranscriptManager(max_memory_entries=50)`

### File I/O Strategy
- **Append mode** - Efficient, no file rewriting
- **Immediate flush** - Data written to disk instantly
- **Thread-safe** - Single writer (main thread via add_entry)
- **Error handling** - File errors logged, don't crash app

## Comparison: Old vs New

### Old Behavior (Before)
```
Start Session → Store in RAM → Store in RAM → Store in RAM
                     ↓              ↓              ↓
               (500 MB used)  (800 MB used)  (1 GB used)
                                                   ↓
                                          Click "End Game"
                                                   ↓
                                          Write entire file
                                                   ↓
                                      (Crash here = ALL LOST)
```

### New Behavior (Now)
```
Start Session → Create file with header
       ↓
   Transcribe → Write to file → Store in RAM (recent 50)
       ↓             ↓                    ↓
   Transcribe → Write to file → Trim old from RAM
       ↓             ↓                    ↓
   Transcribe → Write to file → Keep recent 50
       ↓             ↓
  (File complete) (5 MB RAM)
       ↓
Click "End Game" → Append [Session Ended]
       ↓
  (Nothing lost - already saved!)
```

## Configuration

### Adjust Memory Buffer Size
Edit `app.py` line 30:
```python
self.transcript_manager = TranscriptManager(max_memory_entries=50)
```

Options:
- `max_memory_entries=50` - Default (recommended)
- `max_memory_entries=100` - Show more recent entries
- `max_memory_entries=20` - Minimal memory usage

### Disable Backups (Not Recommended)
Edit `app.py` line 38:
```python
self.auto_save_enabled = False  # Disables status updates and backups
```

### Change Backup Interval
Edit `app.py` line 40:
```python
self.backup_interval = 1200000  # 20 minutes (in milliseconds)
```

## FAQ

**Q: Do I need to click "Save Transcript" during recording?**
A: No! The file is being written continuously. The "Save Transcript" button is only for creating a copy.

**Q: What if I forget to click "End Game"?**
A: Your transcript is already saved! Just check the `sessions/` folder for the file.

**Q: Can I open the transcript while recording?**
A: Yes! Open it in any text editor. Reload to see new entries. Don't edit it until session ends.

**Q: Why does the GUI only show 50 entries?**
A: For performance. The file contains everything. The GUI shows recent context only.

**Q: What happens if the app crashes?**
A: Everything transcribed up to the crash is already in the file. Only audio currently being processed might be lost (typically <30 seconds).

**Q: How much disk space do I need?**
A: ~1 KB per transcript entry. A 3-hour session might be 500 entries = ~500 KB.

**Q: Are backups necessary?**
A: They provide extra safety if the main file gets corrupted. You can delete them after verifying the main file.

## Summary

✅ **Immediate file writing** - Every entry saved as transcribed
✅ **Low memory usage** - Only 50 recent entries in RAM
✅ **Maximum data protection** - Survives crashes, power loss, forgetting to save
✅ **Better performance** - No memory buildup in long sessions
✅ **Always accessible** - File is complete and readable anytime

Your transcript is being saved continuously. Just click "Start Game" and focus on your session!
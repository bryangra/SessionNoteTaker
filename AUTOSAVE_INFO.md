# Auto-Save Feature

## Overview

SessionNoteTaker now automatically saves your transcript as you record, protecting you from data loss even if you forget to click "End Game" or experience a power outage.

## How It Works

### Auto-Save (Every 10 Minutes)
- Automatically saves the transcript to the same file
- Updates the file with new content as you speak
- File location: `sessions/transcript_YYYYMMDD_HHMMSS.md`
- Status bar shows "Auto-saved transcript" when it happens

### Backups (Every 20 Minutes)
- Creates a separate backup file with timestamp
- Protects against corruption or accidental changes
- File location: `sessions/transcript_YYYYMMDD_HHMMSS_backup_HHMMSS.md`
- Console shows "Backup created: [filename]"

### Final Save (On End Game)
- Automatically saves one last time when you click "End Game"
- Shows confirmation dialog with filename
- No need to manually save - it's already done!

## File Naming

**Main Transcript:**
```
sessions/transcript_20241113_143000.md
```
- Based on session start time
- Updated every 10 minutes
- This is your primary file

**Backup Files:**
```
sessions/transcript_20241113_143000_backup_150000.md
sessions/transcript_20241113_143000_backup_151000.md
sessions/transcript_20241113_143000_backup_152000.md
```
- Same base name as main file
- Includes backup creation time
- Created every 20 minutes
- Safe to delete old backups if needed

## Benefits

### Never Lose Data
- Power outage? ✅ Transcript saved
- App crash? ✅ Transcript saved
- Forgot to click "End Game"? ✅ Transcript saved
- Computer freeze? ✅ Transcript saved

### Peace of Mind
- No manual saving required
- Focus on your game
- Data is protected automatically

### Recovery Options
- Main file corrupted? Use backup
- Need to restore earlier version? Check backups
- Multiple save points throughout session

## What You'll See

### During Session
```
Console Output:
Auto-save enabled: saves every 10 min, backups every 20 min
Auto-saved: sessions/transcript_20241113_143000.md
Auto-saved: sessions/transcript_20241113_143000.md
Backup created: sessions/transcript_20241113_143000_backup_145000.md
Auto-saved: sessions/transcript_20241113_143000.md
...
```

### Status Bar
```
Status changes every 10 minutes:
Recording... Speak naturally!
  ↓ (10 minutes)
Auto-saved transcript
  ↓ (few seconds)
Recording... Speak naturally!
```

### End of Session
```
Dialog Box:
┌────────────────────────────────────┐
│        Session Saved               │
├────────────────────────────────────┤
│ Transcript saved to:               │
│ transcript_20241113_143000.md      │
│                                    │
│              [OK]                  │
└────────────────────────────────────┘
```

## Timing Details

| Event | Interval | What Happens |
|-------|----------|--------------|
| Start Game | 0:00 | Session begins |
| First Auto-Save | 10:00 | Main file created |
| Second Auto-Save | 20:00 | Main file updated |
| First Backup | 20:00 | Backup #1 created |
| Third Auto-Save | 30:00 | Main file updated |
| Fourth Auto-Save | 40:00 | Main file updated |
| Second Backup | 40:00 | Backup #2 created |
| ... | ... | Continues every 10/20 min |
| End Game | Any time | Final save |

## File Management Tips

### Main Transcript
- Keep this file - it's your primary record
- Always up-to-date with latest content
- Named with session start time

### Backup Files
- Safe to delete after session ends successfully
- Keep 1-2 most recent if concerned about data
- Useful if main file gets corrupted

### Recommended Cleanup
After a successful session:
1. Verify main transcript opens correctly
2. Delete backup files (or move to archive folder)
3. This keeps your `sessions/` folder clean

## Disabling Auto-Save

If you want to disable auto-save (not recommended):

Edit `app.py` line 38:
```python
self.auto_save_enabled = False  # Change to False
```

## Changing Intervals

Edit `app.py` lines 39-40:
```python
self.auto_save_interval = 600000   # 10 minutes (in milliseconds)
self.backup_interval = 1200000     # 20 minutes (in milliseconds)
```

**Examples:**
- 5 minutes = 300000
- 15 minutes = 900000
- 30 minutes = 1800000

## Troubleshooting

**Q: I don't see auto-save messages**
A: Check the console/terminal window where you ran the app

**Q: No backup files are created**
A: Backups only create after 20 minutes of recording

**Q: File says "Permission denied"**
A: Make sure `sessions/` folder is writable

**Q: Multiple backup files - which one to use?**
A: Use the main transcript file. Backups are just safety copies.

**Q: Can I manually save during recording?**
A: Yes! Click "Save Transcript" button anytime

## Summary

🎯 **You're protected!**
- Transcript saves every 10 minutes
- Backups every 20 minutes
- Final save on "End Game"
- Never lose data again

Just start your game and focus on playing. The app handles all the saving automatically!
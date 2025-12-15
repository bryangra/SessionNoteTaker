# SessionNoteTaker - Quick Start Guide

## Installation (5 minutes)

### Step 1: Install Dependencies
Double-click `install_windows.bat` and wait for it to complete.

### Step 2: Run the Application
Double-click `run.bat`

That's it! The GUI will appear.

## First Time Use

1. **The GUI will open** - It's dark themed with a clean interface

2. **Add Speakers** (Optional but recommended):
   - Type "DM" in the text box
   - Click "Add"
   - Type "Player 1" and click "Add"
   - Repeat for all players

3. **Click "Start Game"**:
   - The button will turn gray and "End Game" will activate
   - Status will show "Recording... Speak naturally!"
   - First time will download AI model (~100MB) - be patient!

4. **Start Speaking**:
   - Talk normally into your microphone
   - After 10 seconds, transcription will start appearing
   - Keep talking - it processes continuously

5. **Click "End Game"** when finished:
   - A dialog will ask if you want to save
   - Click "Yes" to save transcript
   - File saved to `sessions/` folder

## Tips for Best Results

### Audio Quality
- Use a decent microphone (USB mic recommended)
- Minimize background noise
- Speak clearly at normal volume
- Position mic 6-12 inches from speakers

### Performance
- Close resource-heavy applications
- First transcription takes longer (model loading)
- Subsequent uses are much faster
- Transcription appears every 10 seconds

### Troubleshooting

**"No module named 'sounddevice'"**
- You didn't activate the virtual environment
- Use `run.bat` instead of running directly

**"Could not open microphone"**
- Check Windows microphone permissions
- Settings → Privacy → Microphone → Allow apps
- Make sure nothing else is using the mic

**"Transcription is slow"**
- Normal for first run (downloading model)
- Close other programs
- Check Task Manager - Python should use CPU
- Consider using "tiny" model for faster results

**"GUI doesn't appear"**
- Check if Python window is behind other windows
- Look for Python in taskbar
- Check for error messages in command window

## File Locations

- **Transcripts**: `sessions/transcript_YYYYMMDD_HHMMSS.md`
- **Audio recordings**: `sessions/session_YYYYMMDD_HHMMSS.wav` (if saved)

## What to Expect

### First Run
- Takes 1-2 minutes to download AI model
- Model is ~100MB
- Only downloads once, cached for future use

### During Session
- Transcription appears every ~10 seconds
- Each line shows timestamp and speaker
- Auto-scrolls as new text appears
- Can't edit during recording (save and edit after)

### After Session
- Transcript saved as Markdown
- Easy to read and share
- Can open in any text editor
- Can import into Notion, Obsidian, etc.

## Example Session Flow

```
1. Double-click run.bat
2. Wait for GUI (5 seconds)
3. Add speakers: DM, Alice, Bob, Carol
4. Click "Start Game"
5. Wait for "Loading AI model..." (first time only)
6. Start playing!
7. Watch transcription appear live
8. Click "End Game" after 2-3 hours
9. Save transcript
10. Find it in sessions/ folder
```

## Advanced Usage

### Change Transcription Speed
Edit `app.py` line 155:
```python
buffer_duration=10,  # Lower = faster, Higher = more accurate
```

### Change AI Model
Edit `app.py` line 161:
```python
model_size="base",  # Options: tiny, base, small, medium
```

- `tiny` - Fastest, less accurate
- `base` - Recommended balance
- `small` - Slower, more accurate
- `medium` - Slowest, best accuracy

### Multiple Languages
Edit `transcription_engine.py` line 61:
```python
language="en",  # Change to "es", "fr", "de", etc.
```

## Getting Help

1. Check [README.md](README.md) for detailed docs
2. Look at troubleshooting section
3. Verify Python version: `python --version` (need 3.8+)
4. Check virtual environment is working: `which python`

## Pro Tips

1. **Test before game day** - Run a quick test session first
2. **Good mic = good results** - Worth investing in USB mic
3. **Save periodically** - Click "Save Transcript" every hour
4. **Close Discord/Spotify** - Free up CPU for transcription
5. **Mute notifications** - Avoid interruptions during session

---

**Ready?** Double-click `run.bat` and start your first session!
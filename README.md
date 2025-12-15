# SessionNoteTaker - Real-time RPG Transcriber

A completely local, real-time transcription tool for RPG game sessions. Captures audio from your system microphone, transcribes speech as it happens, and identifies speakers - all running on your computer with a simple GUI interface.

![SessionNoteTaker Screenshot](screenshot.png)

## Features

- **Real-time Transcription**: Live speech-to-text as your game progresses
- **Speaker Identification**: Tracks who's speaking throughout the session
- **100% Local**: All processing happens on your computer, no cloud services
- **Simple GUI**: Easy-to-use interface with Start/End Game buttons
- **Auto-Save**: Save transcripts as Markdown files
- **Lightweight**: Uses optimized Faster-Whisper for efficient transcription

## Quick Start

### Prerequisites

- **Python 3.8 or higher**
- **Working microphone**
- **2GB+ RAM** (4GB recommended)
- **Windows, macOS, or Linux**

### Installation

#### Option 1: Automated Installation (Windows)

Simply run the installation script:

```bash
install_windows.bat
```

#### Option 2: Manual Installation

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### Running the Application

**Windows (Easy):**
```bash
run.bat
```

**Or manually:**
```bash
# Windows (with venv activated):
venv\Scripts\python app.py

# macOS/Linux (with venv activated):
python app.py
```

## Usage Guide

### Starting a Session

1. **Launch the application**
   ```bash
   python app.py
   ```

2. **Add Speakers** (Optional)
   - Enter each player's name in the "Add Speaker" field
   - Click "Add" for each player
   - Example: "DM", "Player 1", "Player 2", etc.
   - If no speakers added, defaults to "DM"

3. **Click "Start Game"**
   - Application begins recording from your microphone
   - Transcription appears in real-time
   - Speak naturally - the system will transcribe automatically

4. **Play Your Game**
   - The transcript updates live as people speak
   - Each speaker's name appears with their dialogue
   - Timestamps show when each line was spoken

5. **Click "End Game"** when finished
   - Recording stops
   - Prompted to save transcript

### Interface

```
┌─────────────────────────────────────────┐
│         SessionNoteTaker                │
│   Real-time RPG Session Transcription   │
├─────────────────────────────────────────┤
│ Speakers                                │
│ Add Speaker: [_________] [Add]          │
│ ┌─────────────────────────────────────┐ │
│ │ DM                                   │ │
│ │ Player 1                             │ │
│ └─────────────────────────────────────┘ │
├─────────────────────────────────────────┤
│    [Start Game]     [End Game]          │
│                                         │
│    Status: Recording...                 │
├─────────────────────────────────────────┤
│ Live Transcript                         │
│ ┌─────────────────────────────────────┐ │
│ │ [12:30:45] DM: Welcome adventurers! │ │
│ │ You find yourselves at the entrance │ │
│ │ to a dark cave.                      │ │
│ │                                      │ │
│ │ [12:31:02] Player 1: I check for    │ │
│ │ traps at the entrance.               │ │
│ └─────────────────────────────────────┘ │
├─────────────────────────────────────────┤
│  [Save Transcript]  [Clear]             │
└─────────────────────────────────────────┘
```

### Saving Transcripts

- Click **"Save Transcript"** at any time
- Transcripts saved to `sessions/` folder
- Format: `transcript_YYYYMMDD_HHMMSS.md`
- Markdown format for easy reading and sharing

### Example Transcript

```markdown
# RPG Session Transcript
Session Date: 2024-11-13 14:30:00

[00:00] DM:
Welcome to tonight's session! Last time, you were exploring the ancient ruins.

[00:15] Player 1:
I want to investigate the mysterious door we found.

[00:22] DM:
Roll for investigation.

[00:28] Player 1:
I rolled a 17!

[00:32] DM:
You notice strange symbols carved into the doorframe. They appear to be magical runes.
```

## Configuration

### Choosing Whisper Model Size

Edit `transcription_engine.py` line 102 to change model size:

```python
self.transcription_engine = TranscriptionEngine(
    model_size="base",  # Options: tiny, base, small, medium, large
    device="cpu",       # Options: cpu, cuda (for GPU)
    compute_type="int8" # Options: int8, float16, float32
)
```

**Model Comparison:**

| Model  | Speed      | Accuracy | RAM Usage | Best For              |
|--------|------------|----------|-----------|-----------------------|
| tiny   | Fastest    | Good     | ~1GB      | Testing, low-end PCs  |
| base   | Fast       | Better   | ~1GB      | **Recommended**       |
| small  | Medium     | Good     | ~2GB      | Better accuracy       |
| medium | Slow       | Great    | ~5GB      | High accuracy needed  |
| large  | Very Slow  | Best     | ~10GB     | Maximum accuracy      |

**Recommendation**: Start with `base` for real-time performance.

### Audio Settings

Edit `app.py` line 155 to adjust audio buffer:

```python
self.buffer_manager = AudioBufferManager(
    buffer_duration=10,  # Seconds of audio per transcription
    overlap_duration=2   # Overlap between buffers
)
```

- **Lower buffer_duration** (5-10s): Faster transcription, may miss context
- **Higher buffer_duration** (15-30s): Better context, slower updates

## Troubleshooting

### Common Issues

**1. "No module named 'pyaudio'"**

PyAudio installation varies by platform:
- Windows: `pipwin install pyaudio`
- macOS: `brew install portaudio && pip install pyaudio`
- Linux: `sudo apt-get install python3-pyaudio`

**2. "Failed to initialize: Could not open microphone"**

- Check microphone permissions in system settings
- Ensure no other application is using the microphone
- Try selecting a different audio device
- Restart the application

**3. "Model loading is slow"**

First-time model loading downloads files (~100MB for base model):
- Be patient during first run
- Models are cached after first download
- Future launches will be much faster

**4. "Transcription is delayed/laggy"**

- Use a smaller model (tiny instead of base)
- Increase buffer_duration (less frequent transcription)
- Close other resource-intensive applications
- Consider using GPU if available (change device="cuda")

**5. "Speaker identification is inaccurate"**

Current implementation uses simple speaker rotation:
- Speakers are identified in order as they speak
- For better accuracy, consider adding pyannote.audio:
  ```bash
  pip install pyannote.audio
  ```
  Then integrate speaker diarization (requires modification)

**6. "Poor transcription quality"**

- Use a better quality microphone
- Reduce background noise
- Speak clearly and at moderate pace
- Position microphone closer to speakers
- Use a larger model (small or medium)

### Performance Tips

**For Best Real-time Performance:**
1. Use `tiny` or `base` model
2. Set buffer_duration to 8-10 seconds
3. Close unnecessary applications
4. Use a good quality microphone

**For Best Accuracy:**
1. Use `small` or `medium` model
2. Set buffer_duration to 15-20 seconds
3. Ensure clear audio input
4. Use headset microphones for each player

**For Long Sessions (4+ hours):**
1. Use `base` model (good balance)
2. Monitor RAM usage
3. Save transcript periodically
4. Consider breaking into multiple sessions

## System Requirements

### Minimum
- Python 3.8+
- 2GB RAM
- Dual-core processor
- Built-in microphone

### Recommended
- Python 3.10+
- 4GB RAM
- Quad-core processor
- External USB microphone

### For Best Performance
- Python 3.11+
- 8GB+ RAM
- Modern multi-core processor
- NVIDIA GPU with CUDA (optional)
- Professional microphone

## Technical Details

### Architecture

```
┌─────────────────┐
│   GUI (Tkinter) │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼──────────┐
│ Audio │ │ Transcription│
│Capture│ │    Engine    │
└───┬───┘ └──┬───────────┘
    │        │
┌───▼────────▼────┐
│  Session Manager │
└──────────────────┘
```

### Components

1. **audio_capture.py**: Captures live audio from microphone
2. **transcription_engine.py**: Transcribes audio using Faster-Whisper
3. **app.py**: GUI and application logic

### Data Flow

1. Microphone captures audio → AudioCapture
2. Audio buffered in 10-second chunks → AudioBufferManager
3. Chunks sent to Faster-Whisper → TranscriptionEngine
4. Text returned with timestamps → TranscriptManager
5. Speaker assigned → SpeakerIdentifier
6. Display updated → GUI

## Advanced Features

### Adding Speaker Diarization

For automatic speaker detection (instead of manual speaker assignment):

1. Install pyannote.audio:
   ```bash
   pip install pyannote.audio
   ```

2. Get HuggingFace token: https://huggingface.co/settings/tokens

3. Modify `transcription_engine.py` to use pyannote pipeline

### GPU Acceleration

If you have an NVIDIA GPU with CUDA:

1. Install CUDA toolkit: https://developer.nvidia.com/cuda-downloads

2. Install PyTorch with CUDA:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. Change device in `app.py`:
   ```python
   device="cuda"  # instead of "cpu"
   ```

## Project Structure

```
SessionNoteTaker/
├── app.py                      # Main GUI application
├── audio_capture.py            # Audio recording system
├── transcription_engine.py     # Speech-to-text engine
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .gitignore                 # Git exclusions
└── sessions/                  # Saved transcripts (auto-created)
```

## FAQ

**Q: Does this work offline?**
A: Yes! Everything runs locally on your computer. No internet required after installation.

**Q: Can I use this for other purposes besides RPGs?**
A: Absolutely! Works for meetings, lectures, interviews, or any spoken content.

**Q: How accurate is the transcription?**
A: Very good for clear speech in English. Accuracy depends on:
- Audio quality
- Speaker clarity
- Background noise
- Model size used

**Q: Can it handle multiple languages?**
A: Whisper supports 99+ languages. Change language in `transcription_engine.py`:
```python
language="en"  # Change to "es", "fr", "de", etc.
```

**Q: Does it work with virtual tabletop audio (Roll20, Foundry VTT)?**
A: Yes! If you can route that audio to your microphone input using tools like:
- Windows: VB-Audio Virtual Cable
- macOS: Loopback or BlackHole
- Linux: PulseAudio or PipeWire routing

**Q: Can I edit the transcript while recording?**
A: The live transcript display is read-only during recording. After ending the session, open the saved file in any text editor.

**Q: How much disk space do I need?**
A: Transcripts are small (~10-50KB per hour). Audio models require ~100MB-3GB depending on size.

## Contributing

Found a bug or want to add a feature? Contributions welcome!

## License

This project is provided for personal use.

## Acknowledgments

- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - Optimized Whisper inference
- [OpenAI Whisper](https://github.com/openai/whisper) - Base speech recognition model
- [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) - Audio I/O

---

**Happy Gaming!** May your sessions be epic and your transcripts be accurate.

## Support

For issues:
1. Check the Troubleshooting section
2. Verify all dependencies are installed
3. Test your microphone in other applications
4. Check Python version: `python --version`

## Changelog

### Version 1.0.0 (2024-11-13)
- Initial release
- Real-time transcription
- Speaker management
- Simple GUI interface
- Local processing
- Markdown export

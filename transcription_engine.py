"""
Real-time transcription engine using Faster-Whisper
Faster-Whisper is optimized for real-time transcription
"""

import threading
import queue
from datetime import datetime
from faster_whisper import WhisperModel
import numpy as np


class TranscriptionEngine:
    """Real-time transcription engine using Faster-Whisper"""

    def __init__(self, model_size="base", device="cpu", compute_type="int8"):
        """
        Initialize transcription engine

        Args:
            model_size: Model size (tiny, base, small, medium, large)
            device: Device to run on (cpu, cuda)
            compute_type: Computation type (int8, float16, float32)
        """
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

        print(f"Loading Faster-Whisper model '{model_size}' on {device}...")
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )
        print("Model loaded successfully")

        self.is_running = False
        self.transcription_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.worker_thread = None

    def start(self):
        """Start the transcription engine"""
        if self.is_running:
            return

        self.is_running = True
        self.worker_thread = threading.Thread(target=self._transcription_worker, daemon=True)
        self.worker_thread.start()
        print("Transcription engine started")

    def stop(self):
        """Stop the transcription engine"""
        self.is_running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=2)
        print("Transcription engine stopped")

    def transcribe_audio(self, audio_array, timestamp=None):
        """
        Queue audio for transcription

        Args:
            audio_array: Numpy array of audio data (float32)
            timestamp: Timestamp for this audio segment
        """
        if timestamp is None:
            timestamp = datetime.now()

        self.transcription_queue.put((audio_array, timestamp))

    def _transcription_worker(self):
        """Worker thread for processing transcriptions"""
        while self.is_running:
            try:
                # Get audio from queue (with timeout to allow stopping)
                audio_data, timestamp = self.transcription_queue.get(timeout=0.5)

                # Transcribe
                result = self._transcribe(audio_data)

                if result and result['text'].strip():
                    result['timestamp'] = timestamp
                    self.result_queue.put(result)

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Transcription error: {e}")

    def _transcribe(self, audio_array):
        """
        Transcribe audio array

        Args:
            audio_array: Numpy array of audio data

        Returns:
            Dictionary with transcription result
        """
        try:
            # Transcribe with word-level timestamps
            segments, info = self.model.transcribe(
                audio_array,
                language="en",
                task="transcribe",
                vad_filter=True,  # Voice Activity Detection
                word_timestamps=False
            )

            # Collect segments
            text_parts = []
            all_segments = []

            for segment in segments:
                text_parts.append(segment.text)
                all_segments.append({
                    'start': segment.start,
                    'end': segment.end,
                    'text': segment.text.strip()
                })

            full_text = " ".join(text_parts).strip()

            if full_text:
                return {
                    'text': full_text,
                    'language': info.language,
                    'segments': all_segments
                }

        except Exception as e:
            print(f"Error transcribing audio: {e}")

        return None

    def get_transcription(self, timeout=0.1):
        """
        Get next transcription result

        Args:
            timeout: Timeout in seconds

        Returns:
            Transcription result or None
        """
        try:
            return self.result_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def get_queue_sizes(self):
        """
        Get the current sizes of transcription queues

        Returns:
            Tuple of (transcription_queue_size, result_queue_size)
        """
        return (self.transcription_queue.qsize(), self.result_queue.qsize())

    def has_pending_work(self):
        """
        Check if there's any pending work in the queues

        Returns:
            True if there's work pending, False otherwise
        """
        return not self.transcription_queue.empty() or not self.result_queue.empty()

    def clear_queues(self):
        """Clear all queues"""
        while not self.transcription_queue.empty():
            try:
                self.transcription_queue.get_nowait()
            except queue.Empty:
                break

        while not self.result_queue.empty():
            try:
                self.result_queue.get_nowait()
            except queue.Empty:
                break


class TranscriptManager:
    """Manages the live transcript with incremental file writing"""

    def __init__(self, max_memory_entries=50):
        """
        Initialize transcript manager

        Args:
            max_memory_entries: Maximum number of entries to keep in memory (default 50)
        """
        self.transcript_entries = []  # Recent entries for GUI display
        self.session_start_time = None
        self.max_memory_entries = max_memory_entries
        self.total_entry_count = 0  # Total entries written to file
        self.current_filepath = None

    def start_session(self):
        """Start a new session and initialize the transcript file"""
        from pathlib import Path

        self.session_start_time = datetime.now()
        self.transcript_entries = []
        self.total_entry_count = 0

        # Create sessions directory - saved to SessionSage/transcripts for integration
        sessions_dir = Path("../SessionSage/transcripts")
        sessions_dir.mkdir(parents=True, exist_ok=True)

        # Get filename
        filename = self.get_current_filename()
        self.current_filepath = sessions_dir / filename

        # Write initial header
        header = f"# RPG Session Transcript\n"
        header += f"Session Date: {self.session_start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
        header += f"\n"

        with open(self.current_filepath, 'w', encoding='utf-8') as f:
            f.write(header)

        print(f"Session file created: {self.current_filepath}")

    def add_entry(self, text, timestamp=None):
        """
        Add entry to transcript (writes to file immediately and manages memory)

        Args:
            text: Transcribed text
            timestamp: Entry timestamp
        """
        if timestamp is None:
            timestamp = datetime.now()

        # Calculate time since session start
        if self.session_start_time:
            elapsed = (timestamp - self.session_start_time).total_seconds()
        else:
            elapsed = 0

        entry = {
            'timestamp': timestamp,
            'elapsed': elapsed,
            'text': text
        }

        # Write to file immediately
        self._append_entry_to_file(entry)

        # Add to memory (for GUI display)
        self.transcript_entries.append(entry)
        self.total_entry_count += 1

        # Trim memory if needed (keep only recent entries)
        if len(self.transcript_entries) > self.max_memory_entries:
            # Remove oldest entries, keep most recent
            removed_count = len(self.transcript_entries) - self.max_memory_entries
            self.transcript_entries = self.transcript_entries[removed_count:]
            print(f"Memory trimmed: keeping {len(self.transcript_entries)} recent entries (total written: {self.total_entry_count})")

    def _append_entry_to_file(self, entry):
        """
        Append a single entry to the transcript file

        Args:
            entry: Dictionary with transcript entry data
        """
        if not self.current_filepath:
            return

        try:
            elapsed_str = self._format_elapsed(entry['elapsed'])

            # Format: [HH:MM:SS] text
            line = f"[{elapsed_str}] {entry['text']}\n"

            # Append to file
            with open(self.current_filepath, 'a', encoding='utf-8') as f:
                f.write(line)

        except Exception as e:
            print(f"Error writing entry to file: {e}")

    def get_transcript(self):
        """Get all transcript entries"""
        return self.transcript_entries

    def _format_elapsed(self, seconds):
        """Format elapsed time as HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"

    def save_transcript(self, filename=None, is_backup=False):
        """
        Save/copy transcript to file (for backups)
        Note: Main file is already being written incrementally

        Args:
            filename: Output filename
            is_backup: Whether this is a backup save

        Returns:
            Path to saved file
        """
        from pathlib import Path
        import shutil

        if is_backup and self.current_filepath:
            # For backups, copy the current file
            sessions_dir = Path("../SessionSage/transcripts")
            timestamp = self.session_start_time.strftime("%Y%m%d_%H%M%S")
            backup_time = datetime.now().strftime("%H%M%S")
            backup_filename = f"transcript_{timestamp}_backup_{backup_time}.md"
            backup_filepath = sessions_dir / backup_filename

            try:
                shutil.copy2(self.current_filepath, backup_filepath)
                print(f"Backup created: {backup_filepath}")
                return backup_filepath
            except Exception as e:
                print(f"Error creating backup: {e}")
                return None
        else:
            # Main file is already saved incrementally, just return the path
            if self.current_filepath:
                print(f"Transcript file: {self.current_filepath}")
                return self.current_filepath
            return None

    def append_session_marker(self, marker_text):
        """
        Append a session marker to the file (e.g., [Session Started], [Session Ended])

        Args:
            marker_text: Text to append
        """
        if not self.current_filepath:
            return

        try:
            with open(self.current_filepath, 'a', encoding='utf-8') as f:
                f.write(f"\n{marker_text}\n")
        except Exception as e:
            print(f"Error writing session marker: {e}")

    def get_current_filename(self):
        """Get the current session filename"""
        if self.session_start_time:
            timestamp = self.session_start_time.strftime("%Y%m%d_%H%M%S")
            return f"transcript_{timestamp}.md"
        return None

    def copy_to_summarizer(self):
        """
        Copy the completed transcript to SessionSummarizer for processing.
        This is called after the session ends to trigger summarization.

        Returns:
            Path to copied file or None if copy failed
        """
        if not self.current_filepath or not self.current_filepath.exists():
            print("No transcript file to copy")
            return None

        try:
            from pathlib import Path
            import shutil

            # Copy to SessionSummarizer input folder
            summarizer_input = Path("../SessionSummarizer/input")
            summarizer_input.mkdir(parents=True, exist_ok=True)

            dest_file = summarizer_input / self.current_filepath.name
            shutil.copy2(self.current_filepath, dest_file)

            print(f"Transcript copied to SessionSummarizer: {dest_file}")
            return dest_file

        except Exception as e:
            print(f"Error copying transcript to SessionSummarizer: {e}")
            return None

    def clear(self):
        """Clear the transcript"""
        self.transcript_entries = []
        self.session_start_time = None

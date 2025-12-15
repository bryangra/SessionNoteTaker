"""
SessionNoteTaker - Real-time RPG Session Transcriber
Simple GUI application for live transcription
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
import threading
from datetime import datetime

from audio_capture import AudioCapture, AudioBufferManager
from transcription_engine import TranscriptionEngine, TranscriptManager
from background_transcriber import BackgroundTranscriber
from audio_backup import AudioBackup


class SessionNoteTakerApp:
    """Main application GUI"""

    def __init__(self, root):
        """Initialize the application"""
        self.root = root
        self.root.title("SessionNoteTaker - Live RPG Transcriber")
        self.root.geometry("900x700")
        self.root.configure(bg='#1e293b')

        # Components
        self.audio_capture = None
        self.transcription_engine = None
        self.transcript_manager = TranscriptManager()
        self.buffer_manager = AudioBufferManager(buffer_duration=10, overlap_duration=2)

        # State
        self.is_recording = False
        self.processing_thread = None

        # Auto-save state
        self.auto_save_enabled = True
        self.auto_save_interval = 600000  # 10 minutes in milliseconds
        self.backup_interval = 1200000    # 20 minutes in milliseconds
        self.auto_save_job = None
        self.backup_job = None
        self.current_session_file = None

        # New features
        self.audio_backup = None
        self.background_transcriber = None
        self.continue_in_background = tk.BooleanVar(value=True)
        self.enable_audio_backup = tk.BooleanVar(value=True)

        # Setup UI
        self.setup_ui()

        # Initialize components
        self.init_components()

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg='#1e293b')
        title_frame.pack(pady=20, padx=20, fill='x')

        title_label = tk.Label(
            title_frame,
            text="SessionNoteTaker",
            font=("Arial", 24, "bold"),
            bg='#1e293b',
            fg='#6366f1'
        )
        title_label.pack()

        subtitle_label = tk.Label(
            title_frame,
            text="Real-time RPG Session Transcription",
            font=("Arial", 12),
            bg='#1e293b',
            fg='#94a3b8'
        )
        subtitle_label.pack()

        # Control Buttons
        control_frame = tk.Frame(self.root, bg='#1e293b')
        control_frame.pack(pady=20, padx=20)

        self.start_btn = tk.Button(
            control_frame,
            text="Start Recording",
            font=("Arial", 14, "bold"),
            bg='#10b981',
            fg='white',
            command=self.start_session,
            cursor='hand2',
            relief='flat',
            padx=30,
            pady=15,
            width=15
        )
        self.start_btn.pack(side='left', padx=10)

        self.end_btn = tk.Button(
            control_frame,
            text="End Recording",
            font=("Arial", 14, "bold"),
            bg='#ef4444',
            fg='white',
            command=self.end_session,
            cursor='hand2',
            relief='flat',
            padx=30,
            pady=15,
            width=15,
            state='disabled'
        )
        self.end_btn.pack(side='left', padx=10)

        # Status
        self.status_label = tk.Label(
            self.root,
            text="Ready to start",
            font=("Arial", 11),
            bg='#1e293b',
            fg='#94a3b8'
        )
        self.status_label.pack(pady=5)

        # Options Frame
        options_frame = tk.Frame(self.root, bg='#1e293b')
        options_frame.pack(pady=5, padx=20)

        # Audio backup option
        backup_check = tk.Checkbutton(
            options_frame,
            text="Save audio backup for power-loss recovery (uses disk space)",
            variable=self.enable_audio_backup,
            bg='#1e293b',
            fg='#f1f5f9',
            selectcolor='#334155',
            font=("Arial", 10),
            activebackground='#1e293b',
            activeforeground='#f1f5f9'
        )
        backup_check.pack(anchor='w', pady=2)

        # Info label about processing behavior
        info_label = tk.Label(
            options_frame,
            text="Note: Clicking 'End Recording' stops audio capture but continues processing until transcript is complete",
            font=("Arial", 9, "italic"),
            bg='#1e293b',
            fg='#94a3b8',
            wraplength=650,
            justify='left'
        )
        info_label.pack(anchor='w', pady=(5, 2))

        # Transcript Display
        transcript_frame = tk.LabelFrame(
            self.root,
            text="Live Transcript",
            font=("Arial", 12, "bold"),
            bg='#334155',
            fg='#f1f5f9',
            padx=10,
            pady=10
        )
        transcript_frame.pack(pady=10, padx=20, fill='both', expand=True)

        self.transcript_text = scrolledtext.ScrolledText(
            transcript_frame,
            font=("Courier New", 10),
            bg='#1e293b',
            fg='#f1f5f9',
            insertbackground='#f1f5f9',
            wrap='word',
            state='disabled'
        )
        self.transcript_text.pack(fill='both', expand=True)

        # Configure text tags for coloring
        self.transcript_text.tag_config("timestamp", foreground="#94a3b8", font=("Courier New", 9))

        # Bottom buttons
        bottom_frame = tk.Frame(self.root, bg='#1e293b')
        bottom_frame.pack(pady=10, padx=20, fill='x')

        save_btn = tk.Button(
            bottom_frame,
            text="Save Transcript",
            font=("Arial", 10),
            bg='#334155',
            fg='#f1f5f9',
            command=self.save_transcript,
            cursor='hand2',
            relief='flat',
            padx=15,
            pady=8
        )
        save_btn.pack(side='left', padx=5)

        clear_btn = tk.Button(
            bottom_frame,
            text="Clear",
            font=("Arial", 10),
            bg='#334155',
            fg='#f1f5f9',
            command=self.clear_transcript,
            cursor='hand2',
            relief='flat',
            padx=15,
            pady=8
        )
        clear_btn.pack(side='left', padx=5)

        recover_btn = tk.Button(
            bottom_frame,
            text="Recover from Backup",
            font=("Arial", 10),
            bg='#8b5cf6',
            fg='#f1f5f9',
            command=self.recover_from_backup,
            cursor='hand2',
            relief='flat',
            padx=15,
            pady=8
        )
        recover_btn.pack(side='left', padx=5)

    def init_components(self):
        """Initialize audio and transcription components"""
        try:
            # Initialize audio capture
            self.audio_capture = AudioCapture(sample_rate=16000)

            # Initialize transcription engine
            self.update_status("Loading AI model...")
            self.transcription_engine = TranscriptionEngine(
                model_size="tiny",  # Using tiny for 4x faster real-time transcription
                device="cpu",
                compute_type="int8"
            )

            self.update_status("Ready to start")

        except Exception as e:
            messagebox.showerror("Initialization Error", f"Failed to initialize: {e}")
            self.update_status("Initialization failed")

    def start_session(self):
        """Start recording and transcription"""
        if self.is_recording:
            return

        try:
            # Clear any remaining transcriptions from previous session
            self.transcription_engine.clear_queues()
            print("Transcription queues cleared for new session")

            # Initialize audio backup if enabled
            if self.enable_audio_backup.get():
                session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
                self.audio_backup = AudioBackup(session_id)
                print(f"Audio backup enabled for session {session_id}")

            # Start components
            self.transcript_manager.start_session()
            self.buffer_manager.clear()

            self.audio_capture.start_recording()
            self.transcription_engine.start()

            self.is_recording = True

            # Start processing thread
            self.processing_thread = threading.Thread(target=self.process_audio, daemon=True)
            self.processing_thread.start()

            # Update UI
            self.start_btn.config(state='disabled', bg='#475569')
            self.end_btn.config(state='normal', bg='#ef4444')
            self.update_status("Recording... Speak naturally!")

            # Append session start marker to file
            self.transcript_manager.append_session_marker("[Session Started]")
            self.append_transcript("[Session Started]\n\n", tag="timestamp")

            # Start auto-save timers
            self.start_auto_save()

        except Exception as e:
            messagebox.showerror("Recording Error", f"Failed to start recording: {e}")
            self.update_status("Failed to start")

    def end_session(self):
        """Stop recording and transcription"""
        if not self.is_recording:
            return

        self.update_status("Stopping audio capture...")

        # Stop auto-save timers
        self.stop_auto_save()

        # Stop audio capture (no more new audio)
        self.audio_capture.stop_recording()

        # Set flag to stop processing thread
        self.is_recording = False

        # Wait for processing thread to finish current work
        # This ensures all audio chunks are processed before we check for remaining audio
        if self.processing_thread:
            self.processing_thread.join(timeout=5)
            print("Audio processing thread stopped")

        # Process remaining buffered audio (after processing thread has stopped)
        self.update_status("Processing buffered audio...")
        remaining = self.buffer_manager.get_remaining_audio()
        if remaining is not None and len(remaining) > 0:
            self.transcription_engine.transcribe_audio(remaining)
            print(f"Queued remaining audio buffer for transcription ({len(remaining)} samples)")

        # Always wait for all processing to complete before allowing new actions
        # This ensures the transcript is fully written before stopping
        self.wait_for_transcription_completion()

        # Stop transcription engine
        self.transcription_engine.stop()

        # Update UI
        self.start_btn.config(state='normal', bg='#10b981')
        self.end_btn.config(state='disabled', bg='#475569')
        self.update_status("Session ended")

        # Append session end marker to file
        self.transcript_manager.append_session_marker("[Session Ended]")
        self.append_transcript("\n[Session Ended]", tag="timestamp")

        # Cleanup audio backup
        if self.audio_backup:
            self.audio_backup.cleanup()

        # Copy completed transcript to SessionSummarizer for processing
        copied_file = self.transcript_manager.copy_to_summarizer()

        # Show confirmation with file location and entry count
        if self.transcript_manager.current_filepath:
            total_entries = self.transcript_manager.total_entry_count
            filepath = self.transcript_manager.current_filepath

            # Include copy status in message
            message = f"Transcript saved to:\n{filepath}\n\nTotal entries: {total_entries}"
            if copied_file:
                message += f"\n\nCopied to SessionSummarizer for processing."

            messagebox.showinfo("Recording Complete", message)
            print(f"Session complete: {total_entries} entries written to {filepath}")
            self.update_status("Recording ended and saved")

    def process_audio(self):
        """Process audio in background thread"""
        while self.is_recording:
            try:
                # Get audio chunk
                audio_chunk = self.audio_capture.get_audio_chunk(timeout=0.5)

                if audio_chunk:
                    # Backup audio chunk if enabled
                    if self.audio_backup:
                        self.audio_backup.save_chunk(audio_chunk)

                    # Add to buffer manager
                    audio_buffer = self.buffer_manager.add_audio(audio_chunk)

                    if audio_buffer is not None:
                        # Queue for transcription
                        self.transcription_engine.transcribe_audio(audio_buffer)

                # Check for transcription results
                result = self.transcription_engine.get_transcription(timeout=0.1)

                if result:
                    text = result['text']

                    # Add to transcript
                    self.transcript_manager.add_entry(text)

                    # Update display
                    self.display_transcript_entry(text)

            except Exception as e:
                print(f"Processing error: {e}")

        # Process remaining audio
        remaining = self.buffer_manager.get_remaining_audio()
        if remaining is not None and len(remaining) > 0:
            self.transcription_engine.transcribe_audio(remaining)

    def display_transcript_entry(self, text):
        """Display a transcript entry in the UI"""
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Run on main thread
        self.root.after(0, self._update_transcript_display, timestamp, text)

    def _update_transcript_display(self, timestamp, text):
        """Update transcript display (runs on main thread)"""
        self.transcript_text.config(state='normal')

        # Add timestamp and text
        self.transcript_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.transcript_text.insert(tk.END, f"{text}\n")

        # Auto-scroll to bottom
        self.transcript_text.see(tk.END)

        self.transcript_text.config(state='disabled')

    def append_transcript(self, text, tag=None):
        """Append text to transcript display"""
        self.transcript_text.config(state='normal')
        if tag:
            self.transcript_text.insert(tk.END, text, tag)
        else:
            self.transcript_text.insert(tk.END, text)
        self.transcript_text.see(tk.END)
        self.transcript_text.config(state='disabled')

    def save_transcript(self):
        """Save the current transcript"""
        if not self.transcript_manager.transcript_entries:
            messagebox.showinfo("No Data", "No transcript to save")
            return

        try:
            filepath = self.transcript_manager.save_transcript()
            messagebox.showinfo("Saved", f"Transcript saved to:\n{filepath}")
            self.update_status(f"Transcript saved")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save transcript: {e}")

    def clear_transcript(self):
        """Clear the transcript display"""
        response = messagebox.askyesno("Clear Transcript", "Clear the current transcript?")
        if response:
            self.transcript_text.config(state='normal')
            self.transcript_text.delete(1.0, tk.END)
            self.transcript_text.config(state='disabled')
            self.transcript_manager.clear()
            self.update_status("Transcript cleared")

    def update_status(self, message):
        """Update status label"""
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def start_auto_save(self):
        """Start auto-save timers"""
        if not self.auto_save_enabled:
            return

        # Get the session filename
        self.current_session_file = self.transcript_manager.get_current_filename()

        # Schedule auto-save (every 10 minutes)
        self.auto_save_job = self.root.after(self.auto_save_interval, self.auto_save)

        # Schedule backup (every 20 minutes)
        self.backup_job = self.root.after(self.backup_interval, self.create_backup)

        print(f"Incremental file writing enabled - each entry saved immediately to {self.current_session_file}")
        print(f"Status updates every 10 min, backups every 20 min")

    def stop_auto_save(self):
        """Stop auto-save timers"""
        if self.auto_save_job:
            self.root.after_cancel(self.auto_save_job)
            self.auto_save_job = None

        if self.backup_job:
            self.root.after_cancel(self.backup_job)
            self.backup_job = None

    def auto_save(self):
        """Auto-save status update (file is already being written incrementally)"""
        if not self.is_recording:
            return

        if self.transcript_manager.total_entry_count > 0:
            # File is already being written incrementally, just update status
            print(f"Auto-save checkpoint: {self.transcript_manager.total_entry_count} entries written to {self.current_session_file}")
            self.update_status(f"Auto-save: {self.transcript_manager.total_entry_count} entries saved")

            # Schedule next auto-save
            self.auto_save_job = self.root.after(self.auto_save_interval, self.auto_save)

    def create_backup(self):
        """Create a backup copy of the transcript"""
        if not self.is_recording:
            return

        if self.transcript_manager.transcript_entries:
            try:
                # Create backup with timestamp
                filepath = self.transcript_manager.save_transcript(is_backup=True)
                print(f"Backup created: {filepath}")

                # Schedule next backup
                self.backup_job = self.root.after(self.backup_interval, self.create_backup)

            except Exception as e:
                print(f"Backup error: {e}")
                # Try again next time
                self.backup_job = self.root.after(self.backup_interval, self.create_backup)

    def wait_for_transcription_completion(self):
        """Wait for all queued transcriptions to complete with progress updates"""
        import time

        print("Waiting for transcription queues to empty...")
        max_wait_time = 300  # Maximum 5 minutes to wait
        start_time = time.time()
        last_update = 0

        while time.time() - start_time < max_wait_time:
            # Get queue sizes
            transcription_q, result_q = self.transcription_engine.get_queue_sizes()
            total_pending = transcription_q + result_q

            if total_pending == 0:
                print("All transcription queues empty")
                self.update_status("All audio processed")
                break

            # Update status every second
            elapsed = time.time() - start_time
            if elapsed - last_update >= 1.0:
                status_msg = f"Processing remaining audio... ({total_pending} chunks left)"
                self.update_status(status_msg)
                print(f"Queue status: {transcription_q} transcribing, {result_q} results pending")
                last_update = elapsed

            # Process any available results while waiting
            result = self.transcription_engine.get_transcription(timeout=0.1)
            if result:
                text = result['text']
                self.transcript_manager.add_entry(text)
                self.display_transcript_entry(text)

            # Small sleep to prevent CPU spinning
            time.sleep(0.1)

        # Check if we timed out
        if time.time() - start_time >= max_wait_time:
            transcription_q, result_q = self.transcription_engine.get_queue_sizes()
            print(f"WARNING: Timed out waiting for queues to empty. Remaining: {transcription_q + result_q} chunks")
            self.update_status(f"Timeout - {transcription_q + result_q} chunks may be lost")
        else:
            elapsed = time.time() - start_time
            print(f"All transcriptions completed in {elapsed:.1f} seconds")

    def recover_from_backup(self):
        """Recover and process backed up audio"""
        # List available backups
        backups = AudioBackup.list_backups()

        if not backups:
            messagebox.showinfo("No Backups", "No audio backups found.\n\nBackups are only created when 'Save audio backup' is enabled.")
            return

        # Create selection dialog
        backup_window = tk.Toplevel(self.root)
        backup_window.title("Recover from Audio Backup")
        backup_window.geometry("500x300")
        backup_window.configure(bg='#1e293b')

        tk.Label(
            backup_window,
            text="Select backup session to recover:",
            font=("Arial", 12, "bold"),
            bg='#1e293b',
            fg='#f1f5f9'
        ).pack(pady=10)

        # Listbox with backups
        listbox_frame = tk.Frame(backup_window, bg='#1e293b')
        listbox_frame.pack(pady=10, padx=20, fill='both', expand=True)

        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side='right', fill='y')

        listbox = tk.Listbox(
            listbox_frame,
            yscrollcommand=scrollbar.set,
            bg='#334155',
            fg='#f1f5f9',
            font=("Arial", 10),
            selectmode='single'
        )
        listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=listbox.yview)

        # Populate listbox
        for session_id, session_dir, metadata in backups:
            if metadata:
                created = metadata.get('created', 'Unknown')
                chunks = len(metadata.get('chunks', []))
                size_mb = AudioBackup.get_backup_size(session_id)
                display = f"{session_id} - {chunks} chunks ({size_mb:.1f} MB) - {created}"
            else:
                display = f"{session_id} (no metadata)"
            listbox.insert(tk.END, display)

        # Recovery button
        def do_recovery():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("No Selection", "Please select a backup to recover")
                return

            session_id = backups[selection[0]][0]
            backup_window.destroy()

            # Perform recovery
            self.update_status(f"Recovering session {session_id}...")
            chunks = AudioBackup.recover_session(session_id)

            if not chunks:
                messagebox.showerror("Recovery Failed", f"No audio chunks found for session {session_id}")
                return

            # Start new session for recovered audio
            self.transcript_manager.start_session()
            self.transcription_engine.start()

            # Process recovered chunks
            total = len(chunks)
            for i, chunk in enumerate(chunks):
                self.transcription_engine.transcribe_audio(chunk)
                if (i + 1) % 10 == 0:
                    print(f"Queued {i + 1}/{total} recovered chunks")

            # Wait for processing
            self.update_status(f"Processing {total} recovered audio chunks...")
            self.wait_for_transcription_completion()

            # Stop engine
            self.transcription_engine.stop()

            messagebox.showinfo(
                "Recovery Complete",
                f"Recovered {total} audio chunks.\n\nTranscript saved to:\n{self.transcript_manager.current_filepath}"
            )
            self.update_status("Recovery complete")

        recover_btn = tk.Button(
            backup_window,
            text="Recover Selected Session",
            font=("Arial", 11, "bold"),
            bg='#10b981',
            fg='white',
            command=do_recovery,
            cursor='hand2'
        )
        recover_btn.pack(pady=10)

    def on_closing(self):
        """Handle window closing"""
        if self.is_recording:
            response = messagebox.askyesno(
                "Session Active",
                "A session is currently active. End session and exit?"
            )
            if not response:
                return

            self.end_session()

        # Cleanup
        if self.audio_capture:
            self.audio_capture.cleanup()

        if self.transcription_engine:
            self.transcription_engine.stop()

        # Stop background transcriber if running
        if self.background_transcriber and self.background_transcriber.is_running:
            response = messagebox.askyesno(
                "Background Processing",
                "Background transcription is still running. Stop it and exit?"
            )
            if response:
                self.background_transcriber.stop()
            else:
                return

        self.root.destroy()


def main():
    """Main entry point"""
    # Create root window
    root = tk.Tk()

    # Create application
    app = SessionNoteTakerApp(root)

    # Run
    root.mainloop()


if __name__ == "__main__":
    main()

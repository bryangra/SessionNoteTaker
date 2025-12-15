"""
Real-time audio capture from system microphone using sounddevice
"""

import sounddevice as sd
import queue
import numpy as np


class AudioCapture:
    """Captures audio from system microphone in real-time"""

    def __init__(self, sample_rate=16000, chunk_size=1024):
        """
        Initialize audio capture

        Args:
            sample_rate: Audio sample rate (16000 Hz is optimal for Whisper)
            chunk_size: Size of audio chunks to capture
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = 1  # Mono audio

        self.stream = None
        self.is_recording = False
        self.audio_queue = queue.Queue()

    def start_recording(self, device_index=None):
        """
        Start recording audio

        Args:
            device_index: Specific audio device to use (None for default)
        """
        if self.is_recording:
            print("Already recording!")
            return

        try:
            self.is_recording = True

            # Create input stream with callback
            self.stream = sd.InputStream(
                device=device_index,
                channels=self.channels,
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                dtype=np.int16,
                callback=self._audio_callback
            )

            # Start the stream
            self.stream.start()

            print(f"Recording started on device {device_index or 'default'}")
            print(f"Sample rate: {self.sample_rate} Hz, Channels: {self.channels}")

        except Exception as e:
            print(f"Error starting recording: {e}")
            self.is_recording = False

    def _audio_callback(self, indata, frames, time, status):
        """Callback for audio stream"""
        if status:
            print(f"Audio status: {status}")

        # Copy and convert audio data to bytes
        audio_bytes = indata.copy().tobytes()

        # Add to queue for real-time processing
        self.audio_queue.put(audio_bytes)

    def stop_recording(self):
        """Stop recording audio"""
        if not self.is_recording:
            print("Not currently recording")
            return

        self.is_recording = False

        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        print("Recording stopped")

    def get_audio_chunk(self, timeout=1):
        """
        Get next audio chunk from queue

        Args:
            timeout: Timeout in seconds

        Returns:
            Audio data bytes or None
        """
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def cleanup(self):
        """Clean up audio resources"""
        if self.is_recording:
            self.stop_recording()

        print("Audio capture cleaned up")


class AudioBufferManager:
    """Manages audio buffers for real-time transcription"""

    def __init__(self, buffer_duration=30, overlap_duration=5):
        """
        Initialize buffer manager

        Args:
            buffer_duration: Duration of each buffer in seconds
            overlap_duration: Overlap between buffers in seconds
        """
        self.buffer_duration = buffer_duration
        self.overlap_duration = overlap_duration
        self.sample_rate = 16000

        self.current_buffer = []
        self.buffer_size = buffer_duration * self.sample_rate
        self.overlap_size = overlap_duration * self.sample_rate

    def add_audio(self, audio_data):
        """
        Add audio data to buffer

        Args:
            audio_data: Audio data bytes

        Returns:
            Audio array if buffer is full, None otherwise
        """
        # Convert to numpy array
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        audio_float = audio_array.astype(np.float32) / 32768.0

        self.current_buffer.extend(audio_float)

        # Check if buffer is full
        if len(self.current_buffer) >= self.buffer_size:
            # Get the full buffer
            buffer = np.array(self.current_buffer[:int(self.buffer_size)])

            # Keep overlap for next buffer
            self.current_buffer = self.current_buffer[
                int(self.buffer_size - self.overlap_size):
            ]

            return buffer

        return None

    def get_remaining_audio(self):
        """Get any remaining audio in buffer"""
        if self.current_buffer:
            return np.array(self.current_buffer)
        return None

    def clear(self):
        """Clear the buffer"""
        self.current_buffer = []
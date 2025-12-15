"""
Audio backup system for power-loss recovery
Saves audio chunks to disk so they can be reprocessed after crashes
"""

import wave
import numpy as np
from pathlib import Path
from datetime import datetime
import json


class AudioBackup:
    """Backs up audio chunks to disk for recovery"""

    def __init__(self, session_id, backup_dir="audio_backup"):
        """
        Initialize audio backup system

        Args:
            session_id: Unique session identifier (e.g., timestamp)
            backup_dir: Directory to store audio backups
        """
        self.session_id = session_id
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)

        self.session_dir = self.backup_dir / session_id
        self.session_dir.mkdir(exist_ok=True)

        self.chunk_counter = 0
        self.metadata = {
            'session_id': session_id,
            'created': datetime.now().isoformat(),
            'chunks': []
        }

        print(f"Audio backup enabled: {self.session_dir}")

    def save_chunk(self, audio_data, sample_rate=16000):
        """
        Save audio chunk to disk

        Args:
            audio_data: Audio data (bytes or numpy array)
            sample_rate: Sample rate in Hz
        """
        filename = f"chunk_{self.chunk_counter:04d}.wav"
        filepath = self.session_dir / filename

        # Handle both bytes and numpy arrays
        if isinstance(audio_data, bytes):
            # Already int16 bytes from audio capture
            audio_bytes = audio_data
            duration = len(audio_data) / (2 * sample_rate)  # 2 bytes per sample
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

        # Save as WAV file
        with wave.open(str(filepath), 'wb') as wf:
            wf.setnchannels(1)  # Mono
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(audio_bytes)

        # Update metadata
        self.metadata['chunks'].append({
            'filename': filename,
            'timestamp': datetime.now().isoformat(),
            'duration': duration
        })

        self.chunk_counter += 1

        # Save metadata every 10 chunks
        if self.chunk_counter % 10 == 0:
            self._save_metadata()

    def _save_metadata(self):
        """Save metadata JSON file"""
        metadata_file = self.session_dir / "metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def cleanup(self):
        """Remove backup files after successful transcription"""
        import shutil

        if self.session_dir.exists():
            shutil.rmtree(self.session_dir)
            print(f"Audio backup cleaned up: {self.session_dir}")

    @staticmethod
    def list_backups(backup_dir="audio_backup"):
        """
        List all available backup sessions

        Returns:
            List of tuples (session_id, session_dir, metadata)
        """
        backup_path = Path(backup_dir)
        if not backup_path.exists():
            return []

        backups = []
        for session_dir in backup_path.iterdir():
            if session_dir.is_dir():
                metadata_file = session_dir / "metadata.json"
                metadata = None

                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)

                backups.append((session_dir.name, session_dir, metadata))

        return sorted(backups, key=lambda x: x[0], reverse=True)

    @staticmethod
    def recover_session(session_id, backup_dir="audio_backup"):
        """
        Recover audio from backup folder

        Args:
            session_id: Session ID to recover
            backup_dir: Backup directory path

        Returns:
            List of audio arrays (numpy float32)
        """
        session_dir = Path(backup_dir) / session_id
        if not session_dir.exists():
            print(f"No backup found for session {session_id}")
            return []

        chunks = []
        wav_files = sorted(session_dir.glob("chunk_*.wav"))

        for wav_file in wav_files:
            with wave.open(str(wav_file), 'rb') as wf:
                audio_bytes = wf.readframes(wf.getnframes())
                audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
                audio_float = audio_array.astype(np.float32) / 32767.0
                chunks.append(audio_float)

        print(f"Recovered {len(chunks)} audio chunks from {session_dir}")
        return chunks

    @staticmethod
    def get_backup_size(session_id, backup_dir="audio_backup"):
        """
        Get total size of backup in MB

        Returns:
            Size in megabytes
        """
        session_dir = Path(backup_dir) / session_id
        if not session_dir.exists():
            return 0

        total_bytes = sum(f.stat().st_size for f in session_dir.glob("*.wav"))
        return total_bytes / (1024 * 1024)  # Convert to MB

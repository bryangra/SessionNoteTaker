"""
Background transcription continuation after session ends
Allows transcription to complete without blocking the UI
"""

import threading
import time
from datetime import datetime


class BackgroundTranscriber:
    """Continues transcription after session ends"""

    def __init__(self, transcription_engine, transcript_manager, callback=None):
        """
        Initialize background transcriber

        Args:
            transcription_engine: TranscriptionEngine instance
            transcript_manager: TranscriptManager instance
            callback: Optional callback function when complete
        """
        self.engine = transcription_engine
        self.manager = transcript_manager
        self.callback = callback
        self.is_running = False
        self.worker = None
        self.total_processed = 0

    def start_background_processing(self):
        """Start processing remaining queue in background"""
        if self.is_running:
            print("Background transcription already running")
            return

        trans_q, result_q = self.engine.get_queue_sizes()
        total_items = trans_q + result_q

        if total_items == 0:
            print("No items to process in background")
            if self.callback:
                self.callback(0)
            return

        self.is_running = True
        self.total_processed = 0

        # Use a non-daemon thread so it completes even if main app closes
        self.worker = threading.Thread(
            target=self._process_remaining,
            daemon=False
        )
        self.worker.start()

        print(f"Background transcription started: {total_items} items in queue")

    def _process_remaining(self):
        """Process all remaining transcriptions"""
        start_time = time.time()
        trans_q, result_q = self.engine.get_queue_sizes()
        initial_count = trans_q + result_q

        print(f"Background processing: {initial_count} items to process")

        while self.is_running:
            # Check if queues are empty
            trans_q, result_q = self.engine.get_queue_sizes()
            total_remaining = trans_q + result_q

            if total_remaining == 0:
                elapsed = time.time() - start_time
                print(f"Background processing complete! Processed {self.total_processed} items in {elapsed:.1f}s")
                self.is_running = False
                break

            # Process any results
            result = self.engine.get_transcription(timeout=0.5)
            if result:
                text = result['text']
                self.manager.add_entry(text)
                self.total_processed += 1

                # Log progress every 10 items
                if self.total_processed % 10 == 0:
                    print(f"Background: processed {self.total_processed}/{initial_count} ({total_remaining} remaining)")

            # Small sleep to prevent CPU spinning
            time.sleep(0.1)

        # Call completion callback
        if self.callback:
            self.callback(self.total_processed)

        print("Background transcriber stopped")

    def stop(self):
        """Stop background processing"""
        if not self.is_running:
            return

        print("Stopping background transcription...")
        self.is_running = False

        if self.worker and self.worker.is_alive():
            self.worker.join(timeout=5)

    def get_status(self):
        """
        Get current status

        Returns:
            Dictionary with status information
        """
        trans_q, result_q = self.engine.get_queue_sizes()

        return {
            'is_running': self.is_running,
            'total_processed': self.total_processed,
            'items_remaining': trans_q + result_q,
            'transcription_queue': trans_q,
            'result_queue': result_q
        }

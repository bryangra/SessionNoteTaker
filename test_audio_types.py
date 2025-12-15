"""
Quick test to verify audio data types are handled correctly
"""

import numpy as np
from audio_backup import AudioBackup

# Test 1: Bytes (from audio capture)
print("Test 1: Saving audio as bytes (from microphone)")
test_bytes = b'\x00\x00' * 8000  # 0.5 seconds of silence at 16kHz
backup = AudioBackup("test_session")
backup.save_chunk(test_bytes)
print("✓ Bytes saved successfully")

# Test 2: Float32 numpy array (from buffer manager)
print("\nTest 2: Saving audio as float32 numpy array")
test_float = np.zeros(8000, dtype=np.float32)
backup.save_chunk(test_float)
print("✓ Float32 array saved successfully")

# Test 3: Int16 numpy array
print("\nTest 3: Saving audio as int16 numpy array")
test_int16 = np.zeros(8000, dtype=np.int16)
backup.save_chunk(test_int16)
print("✓ Int16 array saved successfully")

# Test 4: Recovery
print("\nTest 4: Recovering audio")
chunks = AudioBackup.recover_session("test_session")
print(f"✓ Recovered {len(chunks)} chunks")
print(f"  First chunk type: {type(chunks[0])}")
print(f"  First chunk dtype: {chunks[0].dtype}")
print(f"  First chunk shape: {chunks[0].shape}")

# Cleanup
print("\nCleaning up test...")
backup.cleanup()
print("✓ Test complete!")

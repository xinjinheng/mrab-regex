import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import regex
from regex._unicode_segmentation import SegmentType

try:
    # Test basic word segmentation
    text = "Hello, world! This is a test."
    pattern = regex.compile_segment(r"\w+", SegmentType.WORD)
    matches = list(pattern.segment_finditer(text))
    print(f"Found {len(matches)} word matches:")
    for match in matches:
        print(f"  '{match.group()}' at positions {match.start()}-{match.end()}")

    # Test with non-ASCII characters
    text = "こんにちは世界！Hello world!"
    pattern = regex.compile_segment(r"\w+", SegmentType.WORD)
    matches = list(pattern.segment_finditer(text))
    print(f"\nFound {len(matches)} word matches with non-ASCII:")
    for match in matches:
        print(f"  '{match.group()}' at positions {match.start()}-{match.end()}")

    # Test sentence segmentation
    text = "First sentence. Second sentence! Third sentence?"
    pattern = regex.compile_segment(r"[A-Za-z]+", SegmentType.SENTENCE)
    matches = list(pattern.segment_finditer(text))
    print(f"\nFound {len(matches)} sentence matches:")
    for match in matches:
        print(f"  '{match.group()}' at positions {match.start()}-{match.end()}")

    print("\nTest completed successfully!")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

#!/usr/bin/env python3
"""
Test script for improved Unicode segmentation implementation.
This script tests various text segmentation scenarios according to UAX #29 rules.
"""

import sys
import os

# Add the regex directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'regex'))

from _unicode_segmentation import UnicodeSegment, SegmentType

def test_grapheme_segmentation():
    """Test grapheme cluster segmentation"""
    print("Testing Grapheme Segmentation...")
    
    # Test combining marks
    text1 = "café"
    segments = UnicodeSegment(SegmentType.GRAPHEME).get_segments(text1)
    print(f"Text: {repr(text1)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['c', 'a', 'f', 'é'], f"Expected ['c', 'a', 'f', 'é'], got {segments}"
    
    # Test emoji sequences
    text2 = "👨‍👩‍👧‍👦"
    segments = UnicodeSegment(SegmentType.GRAPHEME).get_segments(text2)
    print(f"Text: {repr(text2)}")
    print(f"Segments: {repr(segments)}")
    assert len(segments) == 1, f"Expected single segment, got {len(segments)}"
    
    # Test regional indicators (flags)
    text3 = "🇺🇸🇨🇦"
    segments = UnicodeSegment(SegmentType.GRAPHEME).get_segments(text3)
    print(f"Text: {repr(text3)}")
    print(f"Segments: {repr(segments)}")
    assert len(segments) == 2, f"Expected two segments, got {len(segments)}"
    
    print("✓ Grapheme segmentation tests passed!")

def test_word_segmentation():
    """Test word segmentation"""
    print("\nTesting Word Segmentation...")
    
    # Test basic words
    text1 = "Hello, world!"
    segments = UnicodeSegment(SegmentType.WORD).get_segments(text1)
    print(f"Text: {repr(text1)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['Hello', ',', 'world', '!'], f"Expected ['Hello', ',', 'world', '!'], got {segments}"
    
    # Test apostrophes
    text2 = "don't stop won't quit"
    segments = UnicodeSegment(SegmentType.WORD).get_segments(text2)
    print(f"Text: {repr(text2)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['don\'t', 'stop', 'won\'t', 'quit'], f"Expected ['don\'t', 'stop', 'won\'t', 'quit'], got {segments}"
    
    # Test hyphenated words
    text3 = "state-of-the-art"
    segments = UnicodeSegment(SegmentType.WORD).get_segments(text3)
    print(f"Text: {repr(text3)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['state-of-the-art'], f"Expected ['state-of-the-art'], got {segments}"
    
    # Test numbers and symbols
    text4 = "123.45 USD"
    segments = UnicodeSegment(SegmentType.WORD).get_segments(text4)
    print(f"Text: {repr(text4)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['123.45', 'USD'], f"Expected ['123.45', 'USD'], got {segments}"
    
    print("✓ Word segmentation tests passed!")

def test_sentence_segmentation():
    """Test sentence segmentation"""
    print("\nTesting Sentence Segmentation...")
    
    # Test basic sentences
    text1 = "Hello! How are you? I'm fine."
    segments = UnicodeSegment(SegmentType.SENTENCE).get_segments(text1)
    print(f"Text: {repr(text1)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['Hello!', 'How are you?', "I'm fine."], f"Expected ['Hello!', 'How are you?', \"I'm fine.\"], got {segments}"
    
    # Test abbreviations
    text2 = "Mr. Smith went to Dr. Jones's office."
    segments = UnicodeSegment(SegmentType.SENTENCE).get_segments(text2)
    print(f"Text: {repr(text2)}")
    print(f"Segments: {repr(segments)}")
    assert segments == ['Mr. Smith went to Dr. Jones's office.'], f"Expected single sentence, got {len(segments)}"
    
    print("✓ Sentence segmentation tests passed!")

def test_paragraph_segmentation():
    """Test paragraph segmentation"""
    print("\nTesting Paragraph Segmentation...")
    
    # Test multiple paragraphs
    text1 = "First paragraph.

Second paragraph with multiple lines.
Another line."
    segments = UnicodeSegment(SegmentType.PARAGRAPH).get_segments(text1)
    print(f"Text: {repr(text1)}")
    print(f"Segments: {repr(segments)}")
    assert len(segments) == 2, f"Expected two paragraphs, got {len(segments)}"
    
    print("✓ Paragraph segmentation tests passed!")

def main():
    """Run all tests"""
    try:
        test_grapheme_segmentation()
        test_word_segmentation()
        test_sentence_segmentation()
        test_paragraph_segmentation()
        print("\n🎉 All tests passed!")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
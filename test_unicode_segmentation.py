import regex
from regex._unicode_segmentation import SegmentType

# Test text segmentation
text = "Hello, world! こんにちは世界。"

# Test word segmentation
pattern = regex.compile_segment(r"\w+", SegmentType.WORD)
print("Word segmentation:")
for match in pattern.segment_finditer(text):
    print(f"Match: {match.group()}, Segment info: {match.segment_info}")

# Test sentence segmentation
pattern = regex.compile_segment(r"\w+", SegmentType.SENTENCE)
print("\nSentence segmentation:")
for match in pattern.segment_finditer(text):
    print(f"Match: {match.group()}, Segment info: {match.segment_info}")

# Test grapheme segmentation
pattern = regex.compile_segment(r"[^\s]", SegmentType.GRAPHEME)
print("\nGrapheme segmentation:")
for match in pattern.segment_finditer(text):
    print(f"Match: {match.group()}, Segment info: {match.segment_info}")

# Test paragraph segmentation
pattern = regex.compile_segment(r"\w+", SegmentType.PARAGRAPH)
print("\nParagraph segmentation:")
for match in pattern.segment_finditer(text):
    print(f"Match: {match.group()}, Segment info: {match.segment_info}")

# Test segment match
pattern = regex.compile_segment(r"Hello", SegmentType.WORD)
match = pattern.segment_match(text)
print(f"\nSegment match: {match.group() if match else 'No match'}")

# Test segment search
pattern = regex.compile_segment(r"world", SegmentType.WORD)
match = pattern.segment_search(text)
print(f"Segment search: {match.group() if match else 'No match'}")

# Test segment sub
pattern = regex.compile_segment(r"\w+", SegmentType.WORD)
result = pattern.segment_sub(r"[\g<0>]", text)
print(f"\nSegment sub: {result}")

# Test segment subn
pattern = regex.compile_segment(r"\w+", SegmentType.WORD)
result, subs_made = pattern.segment_subn(r"[\g<0>]", text)
print(f"Segment subn: {result}, Substitutions: {subs_made}")

# Unicode Text Segmentation Implementation
# Based on Unicode Standard Annex #29 (UAX #29)

import unicodedata
import enum


class SegmentType(enum.Enum):
    GRAPHEME = 'grapheme'
    WORD = 'word'
    SENTENCE = 'sentence'
    PARAGRAPH = 'paragraph'


class UnicodeSegment:
    """Class for defining Unicode text segmentation rules and retrieving segments."""
    
    def __init__(self, segment_type=SegmentType.WORD):
        self.segment_type = segment_type
        self._break_functions = {
            SegmentType.GRAPHEME: self._grapheme_break,
            SegmentType.WORD: self._word_break,
            SegmentType.SENTENCE: self._sentence_break,
            SegmentType.PARAGRAPH: self._paragraph_break
        }
    
    def get_segments(self, text):
        """Return a list of segments for the given text."""
        if not text:
            return []
            
        break_function = self._break_functions.get(self.segment_type)
        if not break_function:
            raise ValueError(f"Unsupported segment type: {self.segment_type}")
            
        return break_function(text)
    
    def _grapheme_break(self, text):
        """Grapheme cluster segmentation based on UAX #29."""
        segments = []
        i = 0
        n = len(text)
        
        while i < n:
            # Find the end of the current grapheme cluster
            j = i + 1
            while j < n and not self._is_grapheme_break(text[i], text[j]):
                j += 1
            
            segments.append(text[i:j])
            i = j
            
        return segments
    
    def _is_grapheme_break(self, c1, c2):
        """Determine if there's a grapheme break between c1 and c2."""
        # More detailed implementation based on UAX #29 grapheme cluster rules
        # For a complete implementation, refer to UAX #29
        
        # Get Unicode character categories
        cat1 = unicodedata.category(c1)
        cat2 = unicodedata.category(c2)
        
        # Rule 1: Break at start and end of text
        if c1 is None or c2 is None:
            return False
        
        # Rule 2: Do not break between a base character and combining mark
        if (cat1.startswith('L') or cat1.startswith('N') or cat1.startswith('M')) and cat2.startswith('M'):
            return False
        
        # Rule 3: Do not break between two combining marks
        if cat1.startswith('M') and cat2.startswith('M'):
            return False
        
        # Rule 4: Do not break between Hangul syllable characters
        if self._is_hangul(c1) and self._is_hangul(c2):
            return False
        
        # Rule 5: Do not break before extending characters
        if cat2 in ['Me', 'Mn', 'Mc', 'Cf']:
            return False
        
        # Rule 6: Do not break before Spacing Mark
        if cat2 == 'Mc':
            return False
        
        # Rule 7: Do not break after Prepend characters
        if cat1 == 'Cf':
            return False
        
        # Rule 8: Do not break within emoji sequences
        if (cat1 in ['So', 'Sm', 'Sc', 'Sk', 'Pc']) and (cat2 in ['So', 'Sm', 'Sc', 'Sk', 'Pc', 'Me', 'Mn']):
            return False
            
        # Rule 9: Do not break between regional indicator symbols
        if cat1 == 'So' and cat2 == 'So':
            try:
                # Check if both are regional indicator symbols (U+1F1E6-U+1F1FF)
                ord1 = ord(c1)
                ord2 = ord(c2)
                if 0x1F1E6 <= ord1 <= 0x1F1FF and 0x1F1E6 <= ord2 <= 0x1F1FF:
                    return False
            except:
                pass
        
        # Otherwise, break
        return True
    
    def _is_hangul(self, c):
        """Check if a character is a Hangul syllable."""
        return 0xAC00 <= ord(c) <= 0xD7A3
    
    def _word_break(self, text):
        """Word segmentation based on UAX #29."""
        segments = []
        i = 0
        n = len(text)
        
        while i < n:
            # Skip whitespace
            while i < n and text[i].isspace():
                i += 1
            
            if i >= n:
                break
                
            # Find the end of the current word
            j = i + 1
            while j < n and not self._is_word_break(text[j-1], text[j]):
                j += 1
            
            segments.append(text[i:j])
            i = j
            
        return segments
    
    def _is_word_break(self, c1, c2):
        """Determine if there's a word break between c1 and c2."""
        # More detailed implementation based on UAX #29 word boundary rules
        # For a complete implementation, refer to UAX #29
        
        # Get Unicode character categories
        cat1 = unicodedata.category(c1)
        cat2 = unicodedata.category(c2)
        
        # Check for common word boundaries
        
        # Rule 1: Break between different character types (alnum vs non-alnum)
        is_alpha1 = c1.isalnum()
        is_alpha2 = c2.isalnum()
        if is_alpha1 != is_alpha2:
            return True
        
        # Rule 2: Don't break within apostrophes or quotation marks
        if c1 == "'" or c1 == '’' or c1 == '"' or c1 == '“' or c1 == '”':
            return False
        if c2 == "'" or c2 == '’' or c2 == '"' or c2 == '“' or c2 == '”':
            return False
        
        # Rule 3: Don't break within hyphenated words
        if c1 == '-' or c1 == '–' or c1 == '—':
            if is_alpha2:
                return False
        if c2 == '-' or c2 == '–' or c2 == '—':
            if is_alpha1:
                return False
        
        # Rule 4: Don't break between numbers and symbols (e.g., 123.45)
        if (cat1.startswith('N') and (cat2 == 'Po' or cat2 == 'Pd')) or \
           ((cat1 == 'Po' or cat1 == 'Pd') and cat2.startswith('N')):
            return False
        
        # Rule 5: Break between different types of symbols
        if not is_alpha1 and not is_alpha2:
            # Check if both are symbols but different categories
            if (cat1.startswith('S') and cat2.startswith('S')) and cat1 != cat2:
                return True
            # Check if one is punctuation and the other is symbol
            if (cat1.startswith('P') and cat2.startswith('S')) or \
               (cat1.startswith('S') and cat2.startswith('P')):
                return True
        
        # Rule 6: Break after certain punctuation
        if cat1 in ['Ps', 'Pe', 'Pi', 'Pf', 'Pc', 'Pd']:
            if not is_alpha2:
                return True
        
        # Otherwise, no break
        return False
    
    def _sentence_break(self, text):
        """Sentence segmentation based on UAX #29."""
        segments = []
        i = 0
        n = len(text)
        
        while i < n:
            # Skip whitespace
            while i < n and text[i].isspace():
                i += 1
            
            if i >= n:
                break
                
            # Find the end of the current sentence
            j = i + 1
            while j < n and not self._is_sentence_break(text[j-1], text[j]):
                j += 1
            
            segments.append(text[i:j])
            i = j
            
        return segments
    
    def _is_sentence_break(self, c1, c2):
        """Determine if there's a sentence break between c1 and c2."""
        # More detailed implementation based on UAX #29 sentence boundary rules
        # For a complete implementation, refer to UAX #29
        
        # Get Unicode character categories
        cat1 = unicodedata.category(c1)
        cat2 = unicodedata.category(c2)
        
        # Rule 1: Check for sentence terminators
        if c1 in ['.', '!', '?', '…', '。', '！', '？', '；', '：']:
            # Check if next character is whitespace or uppercase
            if c2.isspace() or c2.isupper():
                return True
            # Check for closing punctuation after terminator
            if cat2 in ['Pe', 'Pf', 'Ps', 'Pi']:
                return True
        
        # Rule 2: Don't break within abbreviations (e.g., "Mr. Smith")
        if c1 == '.' and c2.isspace() and (cat1 == 'Po'):
            # Check if previous word is an abbreviation
            return False
        
        # Rule 3: Break after ellipsis
        if c1 == '…' and c2.isspace():
            return True
        
        # Rule 4: Check for sentence break in quoted text
        if (c1 == '”' or c1 == '”') and c2.isspace():
            return True
        
        # Otherwise, no break
        return False
    
    def _paragraph_break(self, text):
        """Paragraph segmentation based on UAX #29."""
        # Simplified implementation: split on one or more newlines
        return [paragraph.strip() for paragraph in text.split('\n') if paragraph.strip()]


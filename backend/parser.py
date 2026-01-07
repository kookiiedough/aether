"""Markdown structure analyzer - The Synthesis Engine."""
import re
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from backend.models import ReportStructure, ReportSection, ExpertProfile


class ReportParser:
    """Parses markdown reports into structured data for visualization."""
    
    def __init__(self):
        self.expert_patterns = {
            "name": r'\*\*Name:\*\*\s*(.+?)(?:\n|$)',
            "credentials": r'\*\*Credentials:\*\*\s*(.+?)(?=\n\*\*|\n\n|$)'
        }
    
    def parse(self, markdown_text: str, topic: str) -> ReportStructure:
        """
        Parse markdown report into structured format.
        
        Args:
            markdown_text: Raw markdown content
            topic: Original topic request
            
        Returns:
            ReportStructure with hierarchical sections and metadata
        """
        # Extract expert profile
        expert = self._extract_expert_profile(markdown_text)
        
        # Parse hierarchical structure
        sections = self._parse_sections(markdown_text)
        
        # Extract key insights using heuristics
        key_insights = self._extract_key_insights(markdown_text)
        
        # Calculate statistics
        stats = self._calculate_stats(markdown_text, sections)
        
        # Generate title
        title = self._generate_title(topic, expert)
        
        return ReportStructure(
            title=title,
            topic=topic,
            expert=expert,
            sections=sections,
            key_insights=key_insights,
            stats=stats,
            raw_markdown=markdown_text
        )
    
    def _extract_expert_profile(self, text: str) -> Optional[ExpertProfile]:
        """Extract expert name and credentials from the report."""
        name_match = re.search(self.expert_patterns["name"], text, re.MULTILINE)
        creds_match = re.search(self.expert_patterns["credentials"], text, re.MULTILINE | re.DOTALL)
        
        if name_match:
            name = name_match.group(1).strip()
            credentials = creds_match.group(1).strip() if creds_match else ""
            
            # Clean up credentials (remove extra newlines)
            credentials = re.sub(r'\s+', ' ', credentials)
            
            return ExpertProfile(name=name, credentials=credentials)
        
        return None
    
    def _parse_sections(self, text: str) -> List[ReportSection]:
        """Parse markdown headings into hierarchical sections."""
        lines = text.split('\n')
        sections = []
        current_hierarchy = {1: None, 2: None, 3: None, 4: None, 5: None, 6: None}
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Match markdown headings
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            
            if heading_match:
                level = len(heading_match.group(1))
                title = heading_match.group(2).strip()
                
                # Extract content until next heading of same or higher level
                content_lines = []
                j = i + 1
                while j < len(lines):
                    next_line = lines[j]
                    next_heading = re.match(r'^(#{1,6})\s+', next_line)
                    
                    if next_heading and len(next_heading.group(1)) <= level:
                        break
                    
                    content_lines.append(next_line)
                    j += 1
                
                content = '\n'.join(content_lines).strip()
                word_count = len(content.split())
                
                # Extract key sentences from this section
                key_sentences = self._extract_section_key_sentences(content)
                
                section = ReportSection(
                    level=level,
                    title=title,
                    content=content,
                    word_count=word_count,
                    key_sentences=key_sentences,
                    subsections=[]
                )
                
                # Handle hierarchy
                if level == 1:
                    sections.append(section)
                    current_hierarchy[1] = section
                else:
                    # Find parent section
                    parent_level = level - 1
                    while parent_level > 0:
                        if current_hierarchy[parent_level] is not None:
                            current_hierarchy[parent_level].subsections.append(section)
                            break
                        parent_level -= 1
                
                current_hierarchy[level] = section
                
                # Clear lower levels
                for clear_level in range(level + 1, 7):
                    current_hierarchy[clear_level] = None
            
            i += 1
        
        return sections
    
    def _extract_section_key_sentences(self, content: str, max_sentences: int = 2) -> List[str]:
        """Extract key sentences from section content using heuristic rules."""
        sentences = re.split(r'[.!?]+\s+', content)
        key_sentences = []
        
        # Heuristic: sentences with signal words
        signal_words = [
            'therefore', 'thus', 'crucially', 'the key is', 'fundamentally',
            'most importantly', 'in essence', 'core tenet', 'principle'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 50:  # Ignore very short sentences
                for signal in signal_words:
                    if signal in sentence.lower():
                        key_sentences.append(sentence)
                        break
            
            if len(key_sentences) >= max_sentences:
                break
        
        return key_sentences
    
    def _extract_key_insights(self, text: str, max_insights: int = 10) -> List[str]:
        """Extract key insights from entire report using TextRank-inspired heuristics."""
        # Split into sentences
        sentences = re.split(r'[.!?]+\s+', text)
        
        insights = []
        
        # Priority patterns that indicate important statements
        priority_patterns = [
            r'the key (?:to|is|insight|finding)',
            r'(?:most|critically|fundamentally) important',
            r'breakthrough',
            r'paradigm shift',
            r'revolutionary',
            r'unprecedented',
            r'will transform',
            r'by \d{4}',  # Year predictions
            r'recommend',
            r'must (?:be|do|have)',
            r'essential',
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            
            # Must be substantial
            if len(sentence) < 40 or len(sentence) > 400:
                continue
            
            # Check for priority patterns
            score = 0
            for pattern in priority_patterns:
                if re.search(pattern, sentence, re.IGNORECASE):
                    score += 1
            
            # Check for quotability (contains numbers, specific terms, action verbs)
            if re.search(r'\d+', sentence):
                score += 0.5
            if re.search(r'\b(?:will|should|must|can)\b', sentence):
                score += 0.5
            
            if score > 0:
                insights.append((score, sentence))
        
        # Sort by score and take top insights
        insights.sort(reverse=True, key=lambda x: x[0])
        
        return [insight[1] for insight in insights[:max_insights]]
    
    def _calculate_stats(self, text: str, sections: List[ReportSection]) -> Dict:
        """Calculate report statistics."""
        words = text.split()
        
        def count_sections(sections_list):
            count = len(sections_list)
            for section in sections_list:
                count += count_sections(section.subsections)
            return count
        
        def max_depth(sections_list, current_depth=1):
            if not sections_list:
                return current_depth - 1
            
            max_d = current_depth
            for section in sections_list:
                subsection_depth = max_depth(section.subsections, current_depth + 1)
                max_d = max(max_d, subsection_depth)
            
            return max_d
        
        return {
            "total_words": len(words),
            "section_count": count_sections(sections),
            "deepest_nesting": max_depth(sections),
            "avg_section_length": len(words) // max(count_sections(sections), 1)
        }
    
    def _generate_title(self, topic: str, expert: Optional[ExpertProfile]) -> str:
        """Generate report title."""
        if expert:
            return f"Expert Analysis: {topic}"
        return f"Comprehensive Report: {topic}"
    
    def classify_tone(self, text: str) -> str:
        """Classify the writing tone for visual design decisions."""
        technical_markers = len(re.findall(r'\b(?:algorithm|system|architecture|protocol|framework)\b', text, re.IGNORECASE))
        persuasive_markers = len(re.findall(r'\b(?:must|should|recommend|crucial|essential|imperative)\b', text, re.IGNORECASE))
        explanatory_markers = len(re.findall(r'\b(?:because|therefore|thus|means|refers to|defined as)\b', text, re.IGNORECASE))
        
        scores = {
            "technical": technical_markers,
            "persuasive": persuasive_markers,
            "explanatory": explanatory_markers
        }
        
        return max(scores, key=scores.get) if max(scores.values()) > 0 else "default"

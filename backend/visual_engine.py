"""Visual Composition Engine - The Algorithmic Art Director."""
import re
from typing import Dict, List
from backend.models import ReportStructure, VisualConfig
from backend.config import settings


class VisualEngine:
    """Generates visual design parameters based on content analysis."""
    
    # Topic keyword mapping to color palettes
    TOPIC_KEYWORDS = {
        "technology": ["ai", "artificial intelligence", "machine learning", "software", "computing", "digital", "cyber", "algorithm", "data", "tech"],
        "biology": ["bio", "medical", "health", "gene", "cell", "organism", "evolution", "ecology", "neural", "brain"],
        "finance": ["finance", "economic", "market", "investment", "trading", "banking", "currency", "stock", "wealth"],
        "energy": ["energy", "power", "battery", "solar", "fusion", "renewable", "electricity", "quantum", "fuel"],
        "healthcare": ["healthcare", "patient", "clinical", "therapy", "diagnosis", "treatment", "pharma", "medicine"]
    }
    
    def __init__(self):
        self.color_palettes = settings.color_palettes
        self.font_pairs = settings.font_pairs
    
    def generate_config(self, report: ReportStructure, tone: str) -> VisualConfig:
        """
        Generate complete visual configuration for a report.
        
        Args:
            report: Parsed report structure
            tone: Writing tone classification (technical/persuasive/explanatory)
            
        Returns:
            VisualConfig with colors, fonts, and layout parameters
        """
        # Detect topic category from content
        category = self._detect_category(report.topic, report.raw_markdown)
        
        # Select color palette
        palette = self.color_palettes.get(category, self.color_palettes["default"])
        
        # Select fonts based on tone
        fonts = self.font_pairs.get(tone, self.font_pairs["default"])
        
        # Determine layout style based on content density
        layout_style = self._determine_layout_style(report)
        
        return VisualConfig(
            color_palette=palette,
            font_heading=fonts["heading"],
            font_body=fonts["body"],
            layout_style=layout_style,
            topic_category=category
        )
    
    def _detect_category(self, topic: str, content: str) -> str:
        """Detect topic category from keywords."""
        # Combine topic and content for analysis (sample first 2000 chars)
        text = f"{topic} {content[:2000]}".lower()
        
        scores = {}
        for category, keywords in self.TOPIC_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            scores[category] = score
        
        # Return category with highest score, or default
        max_score = max(scores.values()) if scores else 0
        if max_score > 0:
            return max(scores, key=scores.get)
        
        return "default"
    
    def _determine_layout_style(self, report: ReportStructure) -> str:
        """Determine layout style based on content characteristics."""
        stats = report.stats
        
        # Dense technical content → more whitespace
        if stats.get("deepest_nesting", 0) > 2 and stats.get("avg_section_length", 0) > 600:
            return "technical-spacious"
        
        # Many sections → grid layout
        elif stats.get("section_count", 0) > 8:
            return "grid-structured"
        
        # Default modern layout
        return "modern-flow"
    
    def generate_layout_grammar(self, report: ReportStructure, config: VisualConfig) -> Dict:
        """
        Generate layout instructions for the HTML template.
        
        Returns a dictionary with layout decisions for different report components.
        """
        grammar = {
            "header_style": "full-bleed" if len(report.sections) > 0 else "standard",
            "section_layout": {},
            "callout_positions": [],
            "diagram_placements": []
        }
        
        # Assign layouts to sections based on content
        for i, section in enumerate(report.sections):
            section_layout = self._assign_section_layout(section, i, config)
            grammar["section_layout"][i] = section_layout
            
            # Place callouts for key sentences
            if section.key_sentences:
                grammar["callout_positions"].append({
                    "section_index": i,
                    "content": section.key_sentences[0],
                    "style": "floating-right" if i % 2 == 0 else "floating-left"
                })
        
        # Identify sections that would benefit from diagrams
        for i, section in enumerate(report.sections):
            if self._should_have_diagram(section):
                grammar["diagram_placements"].append({
                    "section_index": i,
                    "type": "mermaid",
                    "position": "inline"
                })
        
        return grammar
    
    def _assign_section_layout(self, section, index: int, config: VisualConfig) -> str:
        """Assign layout type to a section."""
        # First section often gets hero treatment
        if index == 0:
            return "hero"
        
        # Dense sections get two-column
        if section.word_count > 500:
            return "two-column"
        
        # Sections with many subsections get hierarchical
        if len(section.subsections) > 3:
            return "hierarchical"
        
        return "standard"
    
    def _should_have_diagram(self, section) -> bool:
        """Determine if a section would benefit from a diagram."""
        # Heuristic: sections about systems, processes, architectures
        diagram_keywords = [
            "system", "architecture", "process", "workflow", "pipeline",
            "framework", "structure", "model", "flow", "cycle"
        ]
        
        title_lower = section.title.lower()
        content_sample = section.content[:500].lower()
        
        return any(keyword in title_lower or keyword in content_sample 
                  for keyword in diagram_keywords)

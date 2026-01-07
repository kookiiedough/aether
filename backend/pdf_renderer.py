"""PDF Rendering Engine using WeasyPrint."""
import os
from pathlib import Path
from typing import Optional
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
from backend.models import ReportStructure, VisualConfig
from backend.config import settings
import base64


class PDFRenderer:
    """Renders structured reports as beautiful PDFs using HTML/CSS."""
    
    def __init__(self):
        # Set up Jinja2 template environment
        self.template_env = Environment(
            loader=FileSystemLoader(settings.templates_dir),
            autoescape=True
        )
        
        # WeasyPrint font configuration
        self.font_config = FontConfiguration()
    
    def render(
        self, 
        report: ReportStructure, 
        visual_config: VisualConfig,
        layout_grammar: dict,
        output_path: Path
    ) -> Path:
        """
        Render report to PDF.
        
        Args:
            report: Structured report data
            visual_config: Visual design configuration
            layout_grammar: Layout instructions
            output_path: Path to save PDF
            
        Returns:
            Path to generated PDF file
        """
        # Prepare template context
        context = {
            "report": report,
            "config": visual_config,
            "grammar": layout_grammar,
            "fonts": self._get_font_urls(visual_config),
            "mermaid_diagrams": self._prepare_diagrams(report, layout_grammar)
        }
        
        # Render HTML from template
        template = self.template_env.get_template("report.html")
        html_content = template.render(**context)
        
        # Generate CSS with dynamic variables
        css_content = self._generate_css(visual_config)
        
        # Create PDF with WeasyPrint
        html = HTML(string=html_content, base_url=str(settings.base_dir))
        
        # Render to PDF
        output_path.parent.mkdir(parents=True, exist_ok=True)
        html.write_pdf(
            output_path,
            stylesheets=[CSS(string=css_content)],
            font_config=self.font_config
        )
        
        return output_path
    
    def generate_preview(self, pdf_path: Path) -> Path:
        """Generate PNG preview of first page."""
        # For now, just return the PDF path
        # In production, could use pdf2image or similar
        preview_path = pdf_path.with_suffix('.png')
        
        # Placeholder: would use actual PDF to image conversion
        # from pdf2image import convert_from_path
        # images = convert_from_path(pdf_path, first_page=1, last_page=1)
        # images[0].save(preview_path)
        
        return preview_path
    
    def _get_font_urls(self, config: VisualConfig) -> dict:
        """Generate Google Fonts URLs."""
        heading_font = config.font_heading.replace(' ', '+')
        body_font = config.font_body.replace(' ', '+')
        
        return {
            "heading": f"https://fonts.googleapis.com/css2?family={heading_font}:wght@600;700;800&display=swap",
            "body": f"https://fonts.googleapis.com/css2?family={body_font}:wght@400;500;600&display=swap"
        }
    
    def _prepare_diagrams(self, report: ReportStructure, grammar: dict) -> list:
        """Prepare diagram data for rendering."""
        diagrams = []
        
        for placement in grammar.get("diagram_placements", []):
            section_idx = placement["section_index"]
            if section_idx < len(report.sections):
                section = report.sections[section_idx]
                
                # Generate simple Mermaid diagram based on section content
                diagram_code = self._generate_mermaid_diagram(section)
                
                diagrams.append({
                    "section_index": section_idx,
                    "code": diagram_code,
                    "title": section.title
                })
        
        return diagrams
    
    def _generate_mermaid_diagram(self, section) -> str:
        """Generate a simple Mermaid diagram from section content."""
        # Simplified diagram generation
        # In production, this would use more sophisticated NLP
        
        title = section.title.replace('"', "'")
        
        # Create a simple flowchart
        return f"""graph TD
    A["{title}"] --> B["Analysis"]
    B --> C["Key Findings"]
    C --> D["Implications"]
"""
    
    def _generate_css(self, config: VisualConfig) -> str:
        """Generate CSS with design system variables."""
        palette = config.color_palette
        
        css = f"""
        :root {{
            --color-primary: {palette['primary']};
            --color-accent: {palette['accent']};
            --color-text: {palette['text']};
            --font-heading: '{config.font_heading}', sans-serif;
            --font-body: '{config.font_body}', serif;
        }}
        
        @page {{
            size: A4;
            margin: 2cm;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: var(--font-body);
            font-size: 11pt;
            line-height: 1.6;
            color: var(--color-text);
            background: var(--color-primary);
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            font-family: var(--font-heading);
            color: var(--color-accent);
            margin-top: 1.5em;
            margin-bottom: 0.5em;
            line-height: 1.2;
        }}
        
        h1 {{ font-size: 28pt; }}
        h2 {{ font-size: 20pt; }}
        h3 {{ font-size: 16pt; }}
        h4 {{ font-size: 14pt; }}
        
        p {{
            margin-bottom: 1em;
        }}
        
        .report-header {{
            background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-accent) 100%);
            padding: 3cm 2cm;
            margin: -2cm;
            margin-bottom: 2cm;
            color: white;
        }}
        
        .report-title {{
            font-size: 32pt;
            font-weight: 800;
            margin-bottom: 0.5cm;
            color: white;
        }}
        
        .expert-credentials {{
            background: rgba(255, 255, 255, 0.1);
            padding: 1cm;
            border-left: 4px solid var(--color-accent);
            margin-top: 1cm;
        }}
        
        .expert-name {{
            font-size: 14pt;
            font-weight: 700;
            color: white;
        }}
        
        .expert-bio {{
            font-size: 10pt;
            margin-top: 0.5cm;
            color: rgba(255, 255, 255, 0.9);
        }}
        
        .section {{
            page-break-inside: avoid;
            margin-bottom: 2em;
        }}
        
        .callout {{
            background: rgba({self._hex_to_rgb(palette['accent'])}, 0.1);
            border-left: 4px solid var(--color-accent);
            padding: 1cm;
            margin: 1cm 0;
            font-size: 12pt;
            font-style: italic;
        }}
        
        .two-column {{
            column-count: 2;
            column-gap: 1cm;
        }}
        
        .stats-box {{
            background: rgba(255, 255, 255, 0.05);
            padding: 0.5cm;
            border-radius: 8px;
            margin: 1cm 0;
        }}
        
        .mermaid {{
            text-align: center;
            margin: 1cm 0;
        }}
        """
        
        return css
    
    def _hex_to_rgb(self, hex_color: str) -> str:
        """Convert hex color to RGB string."""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return f"{r}, {g}, {b}"

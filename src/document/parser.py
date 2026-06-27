import json
import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from .schema_models import DocumentSchema, StyleSchema

class DocumentParser:
    def extract_schema(self, file_path: str) -> str:
        doc = docx.Document(file_path)
        schema = DocumentSchema()
        
        if doc.sections:
            section = doc.sections[0]
            schema.margin_top = section.top_margin.pt if section.top_margin else None
            schema.margin_bottom = section.bottom_margin.pt if section.bottom_margin else None
            schema.margin_left = section.left_margin.pt if section.left_margin else None
            schema.margin_right = section.right_margin.pt if section.right_margin else None

        schema.styles = {}
        target_styles = ['Title', 'Heading 1', 'Heading 2', 'Normal']
        
        for style_name in target_styles:
            if style_name in doc.styles:
                style = doc.styles[style_name]
                font = style.font
                pf = style.paragraph_format
                
                s = StyleSchema(
                    font_name=font.name,
                    font_size=font.size.pt if font.size else None,
                    bold=font.bold,
                    italic=font.italic,
                    alignment=pf.alignment if pf else None
                )
                schema.styles[style_name] = s
                
        return schema.to_json()

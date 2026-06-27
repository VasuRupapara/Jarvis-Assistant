import json
import docx
from docx.shared import Pt
from .schema_models import DocumentSchema, StyleSchema

class DocumentAssembler:
    def build(self, schema_json: str, content: list[dict], output_path: str):
        schema = DocumentSchema.from_json(schema_json)
        doc = docx.Document()
        
        if doc.sections:
            section = doc.sections[0]
            if schema.margin_top is not None:
                section.top_margin = Pt(schema.margin_top)
            if schema.margin_bottom is not None:
                section.bottom_margin = Pt(schema.margin_bottom)
            if schema.margin_left is not None:
                section.left_margin = Pt(schema.margin_left)
            if schema.margin_right is not None:
                section.right_margin = Pt(schema.margin_right)

        # Modifies the document styles to match the schema_json
        for style_name, style_schema in schema.styles.items():
            if style_name in doc.styles:
                style = doc.styles[style_name]
                if style_schema.font_name is not None:
                    style.font.name = style_schema.font_name
                if style_schema.font_size is not None:
                    style.font.size = Pt(style_schema.font_size)
                if style_schema.bold is not None:
                    style.font.bold = style_schema.bold
                if style_schema.italic is not None:
                    style.font.italic = style_schema.italic
                if style_schema.alignment is not None:
                    style.paragraph_format.alignment = style_schema.alignment
                
        for item in content:
            style = item.get("type", "Normal")
            text = item.get("text", "")
            
            try:
                doc.add_paragraph(text, style=style)
            except KeyError:
                doc.add_paragraph(text)
                
        doc.save(output_path)

import os
import sys
import json
import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Add src to sys path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))

from document.parser import DocumentParser
from document.assembler import DocumentAssembler

def test_clone_document():
    # 1. Create a basic docx
    temp_in = "temp_test_in.docx"
    temp_out = "temp_test_out.docx"
    
    doc = docx.Document()
    
    # modify normal style
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Arial'
    normal_style.font.size = Pt(12)
    normal_style.font.bold = True
    
    # modify heading 1
    h1_style = doc.styles['Heading 1']
    h1_style.font.name = 'Times New Roman'
    h1_style.font.size = Pt(16)
    
    doc.add_paragraph("This is a title", style="Title")
    doc.add_paragraph("Introduction", style="Heading 1")
    doc.add_paragraph("Some normal text here.", style="Normal")
    
    doc.save(temp_in)
    
    # 2. Extract schema
    parser = DocumentParser()
    schema_json = parser.extract_schema(temp_in)
    
    schema = json.loads(schema_json)
    styles = schema.get("styles", {})
    
    assert "Normal" in styles
    assert "Heading 1" in styles
    
    assert styles["Normal"]["font_name"] == "Arial"
    assert styles["Normal"]["font_size"] == 12.0
    assert styles["Normal"]["bold"] is True
    
    # 3. Call assembler
    content = [
        {"type": "Title", "text": "Cloned Title"},
        {"type": "Heading 1", "text": "Cloned Intro"},
        {"type": "Normal", "text": "Cloned normal text."}
    ]
    
    assembler = DocumentAssembler()
    assembler.build(schema_json, content, temp_out)
    
    # verify out doc exists
    assert os.path.exists(temp_out)
    
    # check out doc
    out_doc = docx.Document(temp_out)
    assert len(out_doc.paragraphs) == 3
    assert out_doc.paragraphs[0].text == "Cloned Title"
    
    # cleanup
    os.remove(temp_in)
    os.remove(temp_out)

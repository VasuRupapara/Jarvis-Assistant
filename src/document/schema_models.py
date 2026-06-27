import json
from dataclasses import dataclass, asdict
from typing import Optional, Dict

@dataclass
class StyleSchema:
    font_name: Optional[str] = None
    font_size: Optional[float] = None # in pt
    bold: Optional[bool] = None
    italic: Optional[bool] = None
    alignment: Optional[int] = None # WD_ALIGN_PARAGRAPH enum values

@dataclass
class DocumentSchema:
    margin_top: Optional[float] = None
    margin_bottom: Optional[float] = None
    margin_left: Optional[float] = None
    margin_right: Optional[float] = None
    styles: Dict[str, StyleSchema] = None

    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, json_str: str) -> 'DocumentSchema':
        data = json.loads(json_str)
        styles_data = data.pop('styles', {}) or {}
        styles = {k: StyleSchema(**v) for k, v in styles_data.items()}
        return cls(**data, styles=styles)

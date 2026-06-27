import os
import importlib.util
import inspect
from pathlib import Path
from typing import Dict, Type

from .base_skill import BaseSkill

class SkillRegistry:
    def __init__(self):
        self.skills: Dict[str, Type[BaseSkill]] = {}

    def discover_skills(self, *paths):
        """
        Dynamically discover and load skills from the given paths.
        Looks for classes inheriting from BaseSkill.
        """
        for path_str in paths:
            path = Path(path_str)
            if not path.exists() or not path.is_dir():
                continue

            for file_path in path.rglob("*.py"):
                if file_path.name == "__init__.py" or file_path.name.startswith("."):
                    continue

                module_name = file_path.stem
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    try:
                        spec.loader.exec_module(module)
                    except Exception as e:
                        print(f"Failed to load module {file_path}: {e}")
                        continue

                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and issubclass(obj, BaseSkill) and obj is not BaseSkill:
                            self.skills[name] = obj

    def get_skill(self, name: str) -> Type[BaseSkill]:
        return self.skills.get(name)

    def list_skills(self) -> Dict[str, Type[BaseSkill]]:
        return self.skills

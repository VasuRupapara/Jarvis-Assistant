import os
from pathlib import Path
from src.skills.registry import SkillRegistry
from src.skills.extensions.system_macros import VolumeControlSkill

def test_skill_registry_discovery():
    """Test that SkillRegistry can discover system_macros.py"""
    registry = SkillRegistry()
    
    # Path to the extensions directory
    current_dir = Path(__file__).parent
    extensions_path = current_dir.parent / "src" / "skills" / "extensions"
    
    # Discover skills
    registry.discover_skills(str(extensions_path))
    
    # Verify that VolumeControlSkill was discovered
    skills = registry.list_skills()
    
    assert "VolumeControlSkill" in skills, "VolumeControlSkill was not discovered!"
    assert skills["VolumeControlSkill"].__name__ == VolumeControlSkill.__name__, "Discovered skill class does not match expected class!"
    print("Test passed: VolumeControlSkill successfully discovered.")

if __name__ == "__main__":
    test_skill_registry_discovery()

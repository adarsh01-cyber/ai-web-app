"""
AURA — Identity Engine
Manages persona profiles, identity creation from image/voice inputs.
"""

import hashlib
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict

from backend.config import PERSONAS_DIR
from backend.models.schemas import PersonaProfile, IdentityResponse


class IdentityEngine:
    """Manages persistent persona profiles."""

    def __init__(self):
        self._personas: Dict[str, PersonaProfile] = {}
        self._load_personas()

    def _load_personas(self):
        """Load persisted personas from disk."""
        personas_file = PERSONAS_DIR / "profiles.json"
        if personas_file.exists():
            try:
                data = json.loads(personas_file.read_text())
                for pid, pdata in data.items():
                    self._personas[pid] = PersonaProfile(**pdata)
            except (json.JSONDecodeError, Exception):
                pass

    def _persist_personas(self):
        """Save personas to disk."""
        personas_file = PERSONAS_DIR / "profiles.json"
        data = {pid: p.model_dump() for pid, p in self._personas.items()}
        personas_file.write_text(json.dumps(data, indent=2, default=str))

    def create_persona(
        self,
        name: str = "AURA",
        personality_type: str = "adaptive",
        image_data: Optional[bytes] = None,
    ) -> PersonaProfile:
        """Create a new persona profile."""
        persona_id = f"persona_{uuid.uuid4().hex[:12]}"

        image_hash = None
        if image_data:
            image_hash = hashlib.sha256(image_data).hexdigest()[:16]
            # Save the original image
            image_path = PERSONAS_DIR / f"{persona_id}_original.png"
            image_path.write_bytes(image_data)

        persona = PersonaProfile(
            id=persona_id,
            name=name,
            visual_style="blueprint",
            personality_type=personality_type,
            image_hash=image_hash,
            created_at=datetime.now().isoformat(),
        )

        self._personas[persona_id] = persona
        self._persist_personas()
        return persona

    def get_persona(self, persona_id: str) -> Optional[PersonaProfile]:
        """Get a persona by ID."""
        return self._personas.get(persona_id)

    def get_default_persona(self) -> PersonaProfile:
        """Get or create the default persona."""
        for persona in self._personas.values():
            if persona.name == "AURA":
                return persona
        return self.create_persona()

    def update_persona(self, persona_id: str, **kwargs) -> Optional[PersonaProfile]:
        """Update persona fields."""
        persona = self._personas.get(persona_id)
        if not persona:
            return None

        for key, value in kwargs.items():
            if hasattr(persona, key):
                setattr(persona, key, value)

        self._personas[persona_id] = persona
        self._persist_personas()
        return persona

    def link_voice_profile(self, persona_id: str, voice_profile_id: str) -> bool:
        """Link a voice profile to a persona."""
        persona = self._personas.get(persona_id)
        if not persona:
            return False
        persona.voice_profile_id = voice_profile_id
        self._persist_personas()
        return True

    def get_persona_response(self, persona_id: str) -> Optional[IdentityResponse]:
        """Get persona info for API response."""
        persona = self._personas.get(persona_id)
        if not persona:
            return None

        return IdentityResponse(
            persona_id=persona.id,
            name=persona.name,
            visual_style=persona.visual_style,
            personality_type=persona.personality_type,
            has_voice=persona.voice_profile_id is not None,
            has_image=persona.image_hash is not None,
        )

    def list_personas(self):
        """List all personas."""
        return [
            self.get_persona_response(pid)
            for pid in self._personas
        ]

    def get_image_path(self, persona_id: str) -> Optional[Path]:
        """Get the path to a persona's original image."""
        image_path = PERSONAS_DIR / f"{persona_id}_original.png"
        if image_path.exists():
            return image_path
        return None


# Singleton
identity_engine = IdentityEngine()

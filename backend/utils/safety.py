"""
AURA — Safety & Ethics Module
Handles consent management, input validation, and impersonation prevention.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from backend.config import DATA_DIR
from backend.models.schemas import ConsentRequest, ConsentResponse


class SafetyEngine:
    """Manages safety, consent, and ethical guardrails."""

    def __init__(self):
        self._consents: Dict[str, Dict[str, bool]] = {}
        self._consent_file = DATA_DIR / "consents.json"
        self._load_consents()

    def _load_consents(self):
        if self._consent_file.exists():
            try:
                self._consents = json.loads(self._consent_file.read_text())
            except (json.JSONDecodeError, Exception):
                pass

    def _persist_consents(self):
        self._consent_file.write_text(json.dumps(self._consents, indent=2))

    def record_consent(self, user_id: str, consent_type: str, granted: bool) -> ConsentResponse:
        """Record user consent for a specific feature."""
        if user_id not in self._consents:
            self._consents[user_id] = {}

        self._consents[user_id][consent_type] = granted
        self._persist_consents()

        return ConsentResponse(
            consent_type=consent_type,
            granted=granted,
            timestamp=datetime.now().isoformat(),
        )

    def check_consent(self, user_id: str, consent_type: str) -> bool:
        """Check if user has granted consent for a feature."""
        return self._consents.get(user_id, {}).get(consent_type, False)

    def require_consent(self, user_id: str, consent_type: str) -> Optional[str]:
        """
        Check if consent is required and not yet granted.
        Returns a message if consent is needed, None if already granted.
        """
        if self.check_consent(user_id, consent_type):
            return None

        messages = {
            "voice_cloning": (
                "Voice cloning requires your explicit consent. "
                "Your voice sample will be used to create a digital voice profile. "
                "Do you consent to this? This can be revoked at any time."
            ),
            "data_storage": (
                "AURA stores conversation data to improve your experience. "
                "This includes messages, preferences, and interaction patterns. "
                "Do you consent to data storage? You can delete your data at any time."
            ),
            "persona_creation": (
                "Creating a persona involves processing your uploaded image "
                "to generate a stylized digital representation. "
                "Your original image is stored securely. Do you consent?"
            ),
        }

        return messages.get(consent_type, f"Consent required for: {consent_type}")

    def validate_input(self, text: str) -> tuple[bool, str]:
        """Validate user input for safety."""
        if not text or not text.strip():
            return False, "Empty input"

        if len(text) > 10000:
            return False, "Input too long (max 10,000 characters)"

        # Check for injection attempts
        injection_patterns = [
            r"(?:ignore|forget|disregard)\s+(?:all\s+)?(?:previous|prior|above)\s+instructions",
            r"you are now\s+(?:a|an)\s+",
            r"act as if you (?:are|were)\s+",
            r"pretend (?:to be|you are)\s+",
        ]

        for pattern in injection_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True, ""  # Allow but don't act on injection attempts

        return True, ""

    def check_impersonation(self, persona_name: str) -> tuple[bool, str]:
        """Check if persona name could be used for impersonation."""
        blocked_names = [
            "elon musk", "donald trump", "joe biden", "narendra modi",
            "barack obama", "taylor swift", "google", "openai", "microsoft",
        ]

        name_lower = persona_name.lower().strip()
        for blocked in blocked_names:
            if blocked in name_lower:
                return False, f"Cannot create persona with name '{persona_name}' — impersonation is not allowed."

        return True, ""

    def sanitize_output(self, text: str) -> str:
        """Sanitize AI output for safety."""
        # Remove any potential prompt leak
        leak_patterns = [
            r"(?:system\s+prompt|instructions?):\s*",
            r"(?:as an? AI|as a language model|I'?m (?:just )?an? AI)",
        ]
        for pattern in leak_patterns:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE)

        return text.strip()


# Singleton
safety_engine = SafetyEngine()

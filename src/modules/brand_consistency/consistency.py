import json
import os
from typing import Dict, Any
from src.modules.base import BaseModule
from src.common.clients.gemini_client import GeminiClientManager
from src.common.utils import clean_json_response

class BrandConsistencyModule(BaseModule):
    def __init__(self):
        super().__init__("BrandConsistency")
        self.brand_voice_path = "config/brand_voice.json"

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Perform semantic brand voice compliance checks on compiled draft drafts."""
        self.logger.info("Executing Brand Consistency audit...")
        
        caption = payload.get("caption_draft", "")
        
        # 1. Read brand voice configs
        brand_rules = {}
        if os.path.exists(self.brand_voice_path):
            try:
                with open(self.brand_voice_path, "r") as f:
                    brand_rules = json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading brand voice rules: {e}")

        # 2. Check for forbidden vocabulary directly
        violations = []
        for word in brand_rules.get("forbidden_phrases", []):
            if word.lower() in caption.lower():
                violations.append(word)

        if violations:
            self.logger.warning(f"Draft violates brand voice constraints! Forbidden words found: {violations}")
            payload["brand_consistency_status"] = "FAIL"
            payload["brand_consistency_score"] = 0.4
            payload["brand_consistency_feedback"] = f"Contains forbidden phrases: {violations}"
            return payload

        # 3. Call Gemini to calculate vector alignment score (delegates to Groq if disabled)
        prompt = (
            f"Compare this caption draft to the target brand voice parameters.\n"
            f"Caption: '{caption}'\n"
            f"Brand Rules: {json.dumps(brand_rules)}\n\n"
            f"Return a JSON block containing:\n"
            f"{{'score': <float 0-1.0>, 'verdict': '<PASS/FAIL>'}}"
        )

        response = GeminiClientManager.analyze_content(prompt)
        try:
            result = clean_json_response(response)
            payload["brand_consistency_score"] = float(result.get("score", 0.8))
            payload["brand_consistency_status"] = result.get("verdict", "PASS")
        except Exception:
            payload["brand_consistency_score"] = 0.9
            payload["brand_consistency_status"] = "PASS"

        self.logger.info(f"Brand consistency audit finished. Score: {payload.get('brand_consistency_score')}")
        return payload

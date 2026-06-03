from typing import Dict, Any
from src.modules.base import BaseModule
from src.common.clients.groq_client import GroqClientManager

class CaptionGeneratorModule(BaseModule):
    def __init__(self):
        super().__init__("CaptionGenerator")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Instagram caption copy with clear line breaks and comment-to-DM CTAs."""
        self.logger.info("Executing Caption Generation task...")
        
        topic_title = payload.get("topic_title", "B2B Automation Pipelines")
        draft_headline = payload.get("carousel_draft", {}).get("headline") or payload.get("reel_draft", {}).get("headline") or topic_title
        
        prompt = (
            f"Write an Instagram caption for a post titled '{draft_headline}'.\n"
            f"Structure rules:\n"
            f"1. Start with a strong, urgent hook highlighting a costly B2B revenue leak (e.g. lost leads, missed calls, slow response).\n"
            f"2. Present the financial impact or business pain point using punchy, short sentences or bullet points (e.g., how slow speed-to-lead kills sales conversions).\n"
            f"3. Do NOT explain technical details, databases, coding, or APIs. Focus entirely on the business result and automation outcome (e.g., booking calls instantly, 0-second follow-ups).\n"
            f"4. End with a strong Call to Action (CTA) instructing the reader to comment 'SYSTEM' below to get the exact workflow blueprint DM'd to them.\n"
            f"Do not write hashtags inside the caption."
        )

        caption_copy = GroqClientManager.generate_text(
            prompt=prompt,
            system_prompt="You are a senior B2B direct-response marketing copywriter. Write punchy, high-converting copy with clear paragraph spacing and emojis."
        )

        payload["caption_draft"] = caption_copy.strip()
        self.logger.info("Successfully generated caption draft.")
        return payload

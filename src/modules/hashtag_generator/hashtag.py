from typing import Dict, Any
from src.modules.base import BaseModule
from src.common.clients.groq_client import GroqClientManager

class HashtagGeneratorModule(BaseModule):
    def __init__(self):
        super().__init__("HashtagGenerator")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Generate specific tech-centric hashtags matching the topic semantics."""
        self.logger.info("Executing Hashtag Generation task...")
        
        topic_title = payload.get("topic_title", "B2B Automation Pipelines")
        
        prompt = (
            f"Generate a list of exactly 6 strategic Instagram hashtags for the topic: '{topic_title}'.\n"
            f"Focus on business growth, client acquisition, lead generation, sales automation, speed to lead, and B2B growth systems.\n"
            f"Output only the hashtags separated by spaces. Example: #leadgeneration #clientacquisition #salesautomation"
        )

        response_raw = GroqClientManager.generate_text(
            prompt=prompt,
            system_prompt="You are a social media marketing assistant. Output hashtags only."
        )

        # Parse output into clean list format
        hashtags = [tag.strip() for tag in response_raw.split() if tag.startswith("#")]
        
        # Fallback if generation is broken
        if not hashtags:
            hashtags = ["#leadgeneration", "#clientacquisition", "#salesautomation"]

        payload["hashtags_draft"] = hashtags
        self.logger.info(f"Hashtags generated: {hashtags}")
        return payload

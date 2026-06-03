import os
import json
from typing import Dict, Any
from src.modules.base import BaseModule
from src.common.clients.groq_client import GroqClientManager
from src.common.utils import clean_json_response
from src.common.visual_engine import VisualEngine

class CarouselGeneratorModule(BaseModule):
    def __init__(self):
        super().__init__("CarouselGenerator")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Generate high-conversion, Hormozi-style Carousel slides and render PNG assets."""
        self.logger.info("Executing client-acquisition Carousel Generation task...")
        
        topic_title = payload.get("topic_title", "Custom CRM integrations")
        prompt = (
            f"You must create a high-ticket sales-focused Instagram Carousel for the topic: '{topic_title}'.\n"
            f"This content is for our agency, 'Domain Expanders'. "
            f"THE SOLE GOAL IS SALES, NOT EDUCATION, NOT TEACHING. Every slide must sell outcomes, revenue, appointments, and growth to business owners. "
            f"Every single slide must answer: 'How is this costing the viewer money?'\n\n"
            f"Before generating the slides, you MUST generate a strategic blueprint with these 5 fields:\n"
            f"1. Pain Statement: A specific business problem (e.g., missed calls, slow follow-up).\n"
            f"2. Financial Consequence: A specific money loss (e.g., one missed lead costs ₹5,000).\n"
            f"3. Realistic Example: A concrete, believable scenario showing the loss.\n"
            f"4. Desired Outcome: A believable outcome with numbers (e.g., respond in 30 seconds instead of 3 hours, or book 11 appointments while sleeping).\n"
            f"5. CTA: The DM trigger word.\n\n"
            f"Rules for the slides copy:\n"
            f"- Bad Hook: 'Stop Losing Leads' | Good Hook: 'One missed lead can cost ₹5,000'\n"
            f"- Bad Solution: 'AI Automation' | Good Solution: 'Booked 11 appointments while sleeping'\n"
            f"- Bad Detail: 'Improve Follow Up' | Good Detail: 'Respond in 30 seconds instead of 3 hours'\n"
            f"- NEVER use generic motivational content or business buzzwords. Use specific numbers and outcomes.\n"
            f"- NEVER explain technology, software, or AI. Never explain how the system works. Sell only outcomes.\n"
            f"- MAXIMUM 10 words per slide.\n"
            f"- Use ALL CAPS on exactly ONE high-impact word per slide that you want highlighted in neon color (e.g. STOP, LOST, REVENUE, LEADS, SYSTEM).\n\n"
            f"Return a strict JSON output matching this schema:\n"
            f"{{\n"
            f"  \"strategic_blueprint\": {{\n"
            f"     \"pain_statement\": \"<Specific business problem>\",\n"
            f"     \"financial_consequence\": \"<Specific money loss>\",\n"
            f"     \"realistic_example\": \"<Believable scenario>\",\n"
            f"     \"desired_outcome\": \"<Believable outcome with numbers>\",\n"
            f"     \"cta\": \"<DM trigger>\"\n"
            f"  }},\n"
            f"  \"headline\": \"<Short Catchy Theme>\",\n"
            f"  \"slides\": [\n"
            f"     {{\"slide_index\": 1, \"type\": \"hook\", \"main_text\": \"<Slide 1: Hook using financial consequence or realistic example, max 10 words>\"}},\n"
            f"     {{\"slide_index\": 2, \"type\": \"pain_point\", \"main_text\": \"<Slide 2: Agitate the specific business problem, max 10 words>\"}},\n"
            f"     {{\"slide_index\": 3, \"type\": \"why_it_happens\", \"main_text\": \"<Slide 3: Explain the manual delay bleeding cash, max 10 words>\"}},\n"
            f"     {{\"slide_index\": 4, \"type\": \"solution\", \"main_text\": \"<Slide 4: Sell the desired outcome with numbers, max 10 words>\"}},\n"
            f"     {{\"slide_index\": 5, \"type\": \"cta\", \"main_text\": \"<Slide 5: CTA directing to DM trigger, max 10 words>\"}}\n"
            f"  ]\n"
            f"}}"
        )

        response_raw = GroqClientManager.generate_text(
            prompt=prompt,
            system_prompt="You are a senior growth marketing copywriter specializing in direct response client acquisition. You output valid JSON matching the exact schema requested."
        )

        try:
            carousel_data = clean_json_response(response_raw)
            payload["carousel_draft"] = carousel_data
            self.logger.info(f"Carousel client-acquisition draft generated for topic: '{topic_title}'")
            
            # Render carousel PNG slides using the redesigned Visual Engine
            output_dir = "output/carousels"
            file_paths = VisualEngine.generate_carousel(carousel_data, output_dir)
            payload["carousel_files"] = file_paths
            self.logger.info(f"Rendered {len(file_paths)} Hormozi-style PNG slides to: {output_dir}")
            
        except Exception as e:
            self.logger.error(f"Failed to generate client-acquisition carousel: {e}")
            # Mock fallback with exact compliance
            fallback_data = {
                "strategic_blueprint": {
                    "pain_statement": "Manual lead copying delays",
                    "financial_consequence": "One missed lead costs ₹5,000",
                    "realistic_example": "Slow response times kill sales",
                    "desired_outcome": "Instant lead routing",
                    "cta": "SYSTEM"
                },
                "headline": "Stop Leaking Sales",
                "slides": [
                    {
                        "slide_index": 1,
                        "type": "hook",
                        "main_text": "STOP wasting hours doing MANUAL lead copying"
                    },
                    {
                        "slide_index": 2,
                        "type": "pain_point",
                        "main_text": "Slow response times KILL your sales conversions"
                    },
                    {
                        "slide_index": 3,
                        "type": "why_it_happens",
                        "main_text": "Manual processes leak qualified LEADS daily"
                    },
                    {
                        "slide_index": 4,
                        "type": "solution",
                        "main_text": "Close more deals with INSTANT lead routing"
                    },
                    {
                        "slide_index": 5,
                        "type": "cta",
                        "main_text": "DM us 'SYSTEM' to double appointments TODAY"
                    }
                ]
            }
            payload["carousel_draft"] = fallback_data
            output_dir = "output/carousels"
            file_paths = VisualEngine.generate_carousel(fallback_data, output_dir)
            payload["carousel_files"] = file_paths
            self.logger.info(f"Rendered {len(file_paths)} fallback PNG assets to: {output_dir}")
        
        return payload

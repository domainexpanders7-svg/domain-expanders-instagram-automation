import os
import json
from typing import Dict, Any
from src.modules.base import BaseModule
from src.common.clients.groq_client import GroqClientManager
from src.common.utils import clean_json_response
from src.common.visual_engine import VisualEngine

class ReelScriptGeneratorModule(BaseModule):
    def __init__(self):
        super().__init__("ReelScriptGenerator")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Generate high-conversion, Hormozi-style Reel scenes and compile to MP4."""
        self.logger.info("Executing client-acquisition Reel Script Generation task...")
        
        topic_title = payload.get("topic_title", "CRM lead automation")
        prompt = (
            f"You must create a high-ticket sales-focused Instagram Reel storyboard for the topic: '{topic_title}'.\n"
            f"This content is for our agency, 'Domain Expanders'. "
            f"THE SOLE GOAL IS SALES, NOT EDUCATION, NOT TEACHING. Every scene must sell outcomes, revenue, appointments, and growth to business owners. "
            f"Every single scene must answer: 'How is this costing the viewer money?'\n\n"
            f"Before generating the storyboard scenes, you MUST generate a strategic blueprint with these 5 fields:\n"
            f"1. Pain Statement: A specific business problem (e.g., missed calls, slow follow-up).\n"
            f"2. Financial Consequence: A specific money loss (e.g., one missed lead costs ₹5,000).\n"
            f"3. Realistic Example: A concrete, believable scenario showing the loss.\n"
            f"4. Desired Outcome: A believable outcome with numbers (e.g., respond in 30 seconds instead of 3 hours, or book 11 appointments while sleeping).\n"
            f"5. CTA: The DM trigger word.\n\n"
            f"Rules for the scene copy:\n"
            f"- Bad Hook: 'Stop Losing Leads' | Good Hook: 'One missed lead can cost ₹5,000'\n"
            f"- Bad Solution: 'AI Automation' | Good Solution: 'Booked 11 appointments while sleeping'\n"
            f"- Bad Detail: 'Improve Follow Up' | Good Detail: 'Respond in 30 seconds instead of 3 hours'\n"
            f"- NEVER use generic motivational content or business buzzwords. Use specific numbers and outcomes.\n"
            f"- NEVER explain technology, software, or AI. Never explain how the system works. Sell only outcomes.\n"
            f"- MAXIMUM 8 words per scene.\n"
            f"- Use ALL CAPS on exactly ONE high-impact word per scene that you want highlighted in neon color (e.g. STOP, LOST, REVENUE, LEADS, SYSTEM).\n\n"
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
            f"  \"reel_script\": [\n"
            f"     {{\"scene_index\": 1, \"type\": \"hook\", \"voiceover_script\": \"<Scene 1: Hook using financial consequence or realistic example, max 8 words>\"}},\n"
            f"     {{\"scene_index\": 2, \"type\": \"pain_point\", \"voiceover_script\": \"<Scene 2: Agitate specific business problem, max 8 words>\"}},\n"
            f"     {{\"scene_index\": 3, \"type\": \"consequence\", \"voiceover_script\": \"<Scene 3: Explain the bleeding cash consequence, max 8 words>\"}},\n"
            f"     {{\"scene_index\": 4, \"type\": \"proof\", \"voiceover_script\": \"<Scene 4: Specific proof or outcome metric, max 8 words>\"}},\n"
            f"     {{\"scene_index\": 5, \"type\": \"solution\", \"voiceover_script\": \"<Scene 5: Sell the outcome of instant response, max 8 words>\"}},\n"
            f"     {{\"scene_index\": 6, \"type\": \"cta\", \"voiceover_script\": \"<Scene 6: CTA directing to DM trigger, max 8 words>\"}}\n"
            f"  ]\n"
            f"}}"
        )

        response_raw = GroqClientManager.generate_text(
            prompt=prompt,
            system_prompt="You are a senior growth marketing copywriter specializing in direct response client acquisition. You output valid JSON matching the exact schema requested."
        )

        try:
            reel_data = clean_json_response(response_raw)
            payload["reel_draft"] = reel_data
            self.logger.info(f"Reel client-acquisition script draft generated for topic: '{topic_title}'")
            
            # Map JSON scene array to sections for the visual rendering engine
            scenes = reel_data.get("reel_script", [])
            sections = []
            for i, scene in enumerate(scenes):
                scene_idx = scene.get("scene_index", i + 1)
                sections.append({
                    "title": f"Scene {scene_idx}",
                    "script": scene.get("voiceover_script", "Domain Expanders AI automation workflow."),
                    "type": scene.get("type", "normal")
                })
            
            output_dir = "output/reels"
            render_payload = {
                "topic_title": topic_title,
                "sections": sections
            }
            
            # Print debug data as requested
            print("\n" + "="*80)
            print("★ DEBUG - REEL GENERATION PIPELINE DATA (GENERATED) ★")
            print("-"*80)
            print("1. Strategic Blueprint:")
            print(json.dumps(reel_data.get("strategic_blueprint", {}), indent=2))
            print("-"*80)
            print("2. Generated Storyboard:")
            print(json.dumps(reel_data.get("reel_script", []), indent=2))
            print("-"*80)
            print("3. Final Render Payload:")
            print(json.dumps(render_payload, indent=2))
            print("="*80 + "\n")

            video_path = VisualEngine.generate_reel(render_payload, output_dir)
            payload["reel_video_file"] = video_path
            self.logger.info(f"Generated client-acquisition Reel MP4: {video_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to generate client-acquisition reel: {e}")
            # Mock fallback with exact compliance
            fallback_data = {
                "strategic_blueprint": {
                    "pain_statement": "Manual lead routing delays",
                    "financial_consequence": "One missed lead costs ₹5,000",
                    "realistic_example": "Slow follow-ups kill 80% of sales",
                    "desired_outcome": "Automate lead routing instantly",
                    "cta": "SYSTEM"
                },
                "headline": "Stop Leaking Cash",
                "reel_script": [
                    {
                        "scene_index": 1,
                        "type": "hook",
                        "voiceover_script": "STOP chasing leads manually every single day"
                    },
                    {
                        "scene_index": 2,
                        "type": "pain_point",
                        "voiceover_script": "Manual copying leaks thousands in sales REVENUE"
                    },
                    {
                        "scene_index": 3,
                        "type": "consequence",
                        "voiceover_script": "Slow follow-ups KILL eighty percent of sales"
                    },
                    {
                        "scene_index": 4,
                        "type": "proof",
                        "voiceover_script": "Our clients BOOK five times more calls"
                    },
                    {
                        "scene_index": 5,
                        "type": "solution",
                        "voiceover_script": "AUTOMATE your entire routing pipeline instantly"
                    },
                    {
                        "scene_index": 6,
                        "type": "cta",
                        "voiceover_script": "Comment SYSTEM below to get full blueprint"
                    }
                ]
            }
            payload["reel_draft"] = fallback_data
            
            sections = []
            for i, scene in enumerate(fallback_data["reel_script"]):
                sections.append({
                    "title": f"Scene {scene['scene_index']}",
                    "script": scene.get("voiceover_script", "Domain Expanders AI automation workflow."),
                    "type": scene.get("type", "normal")
                })
            output_dir = "output/reels"
            render_payload = {
                "topic_title": topic_title,
                "sections": sections
            }

            # Print debug data as requested
            print("\n" + "="*80)
            print("★ DEBUG - REEL GENERATION PIPELINE DATA (FALLBACK) ★")
            print("-"*80)
            print("1. Strategic Blueprint:")
            print(json.dumps(fallback_data.get("strategic_blueprint", {}), indent=2))
            print("-"*80)
            print("2. Generated Storyboard:")
            print(json.dumps(fallback_data.get("reel_script", []), indent=2))
            print("-"*80)
            print("3. Final Render Payload:")
            print(json.dumps(render_payload, indent=2))
            print("="*80 + "\n")

            video_path = VisualEngine.generate_reel(render_payload, output_dir)
            payload["reel_video_file"] = video_path
            self.logger.info(f"Generated fallback client-acquisition Reel MP4: {video_path}")
        
        return payload

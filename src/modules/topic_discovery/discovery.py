import json
import logging
from typing import Dict, Any, List
from src.modules.base import BaseModule
from src.common.clients.gemini_client import GeminiClientManager
from src.common.clients.groq_client import GroqClientManager
from src.common.utils import clean_json_response
from database.connection import DBConnectionManager
from config.settings import settings

class TopicDiscoveryModule(BaseModule):
    def __init__(self):
        super().__init__("TopicDiscovery")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch/generate raw trends, check duplicate/similarity via Supabase, write new candidates."""
        self.logger.info("Executing Topic Discovery task...")
        
        raw_trends = payload.get("raw_trends")
        if not raw_trends:
            self.logger.info("No explicit raw trends provided. Querying Groq to perform direct-response marketing analysis and generate client hooks...")
            try:
                prompt = (
                    "You are a growth marketer and high-ticket client acquisition strategist. Before generating any topics, perform this analysis:\n"
                    "1. Identify what mid-market business owners are currently worried about (e.g. cash flow, lead leaks, labor costs).\n"
                    "2. Analyze what competitors are posting in high-ticket marketing.\n"
                    "3. Identify the main pain points causing direct revenue loss (e.g. slow follow-up, missed calls).\n"
                    "4. Determine what content formats receive high engagement (e.g. bold call-outs, money leaks).\n"
                    "5. Pinpoint what topics trigger comments, saves, shares, and inbound DMs.\n\n"
                    "Based on this analysis, generate a list of 5 high-impact Instagram post topic titles designed to attract inbound client DMs for our agency, Domain Expanders.\n\n"
                    "TOPIC RULES:\n"
                    "- NEVER generate topics containing technical words like AI, Machine Learning, Databases, APIs, Programming, Software, or Technical tutorials.\n"
                    "- FOCUS ENTIRELY ON: Lost Leads, Missed Calls, Slow Follow Up, Appointment No-Shows, Revenue Leaks, Sales Bottlenecks, Hiring Costs, Customer Support Delays, Agency Scaling Problems, or Local Business Growth Problems.\n"
                    "- FORMAT CRITERIA: Use direct, scroll-stopping hooks with numbers, percentages, or money. Never sound educational or academic.\n"
                    "  * Bad format: 'AI CRM Automation', 'Database Integration', 'Machine Learning Analytics'\n"
                    "  * Good format: 'You're Losing Leads Every Day', 'Why Prospects Never Reply', 'The ₹50,000 Revenue Leak'\n\n"
                    "Output the topics strictly as a JSON list of strings, for example:\n"
                    "[\"Title 1\", \"Title 2\", \"Title 3\", \"Title 4\", \"Title 5\"]"
                )
                response_raw = GroqClientManager.generate_text(
                    prompt=prompt,
                    system_prompt="You are a direct-response agency growth strategist. You output a clean JSON array of strings only."
                )
                parsed = clean_json_response(response_raw)
                if isinstance(parsed, list):
                    raw_trends = [str(item).strip() for item in parsed]
                    self.logger.info(f"Dynamically generated {len(raw_trends)} growth trends: {raw_trends}")
                else:
                    self.logger.warning("Groq response was not a JSON list. Falling back to marketing hooks.")
            except Exception as e:
                self.logger.error(f"Failed to dynamically generate trends via Groq: {e}. Falling back to default list.")

        # Fallback if generation failed or returned empty list
        if not raw_trends:
            raw_trends = [
                "You're Losing Leads Every Day",
                "Why Prospects Never Reply",
                "The ₹50,000 Revenue Leak"
            ]
        
        discovered_topics = []
        client = DBConnectionManager.get_client()
        try:
            for trend in raw_trends:
                # 1. Check for exact duplicate in DB
                if self._check_exact_match(client, trend):
                    continue
                
                # 2. Check for semantic duplicate via embedding similarity (if Gemini is enabled)
                if settings.use_gemini:
                    vector_embedding = GeminiClientManager.generate_embedding(trend)
                    if self._check_duplicate_similarity(client, vector_embedding):
                        continue
                
                # 3. Insert/upsert new topic if unique
                # Generate a mock/dummy vector of 1536 dimensions if Gemini is disabled
                embedding_data = None
                if settings.use_gemini:
                    embedding_data = GeminiClientManager.generate_embedding(trend)

                # Use upsert to handle any race conditions or conflicts gracefully
                response = client.table("topics").upsert({
                    "raw_title": trend,
                    "summary": f"AI-discovered topic: {trend}",
                    "status": "discovered",
                    "embedding": embedding_data
                }, on_conflict="raw_title").execute()
                
                new_id = response.data[0]["id"] if response.data else "mock-id"
                discovered_topics.append({"id": new_id, "title": trend})
                self.logger.info(f"Discovered new unique topic: '{trend}' (ID: {new_id})")
        except Exception as e:
            self.logger.error(f"Error during discovery database write: {e}")

        payload["discovered_topics"] = discovered_topics
        return payload

    def _check_exact_match(self, client, title: str) -> bool:
        """Check if a topic with the exact raw_title already exists in the database."""
        try:
            response = client.table("topics").select("id").eq("raw_title", title).execute()
            if response.data:
                self.logger.info(f"Exact duplicate match found: '{title}'")
                return True
        except Exception as e:
            self.logger.error(f"Error checking exact duplicate match: {e}")
        return False

    def _check_duplicate_similarity(self, client, embedding: List[float]) -> bool:
        """Query match_topics RPC to verify if a semantically similar topic exists."""
        if not embedding or all(v == 0.0 for v in embedding):
            return False
            
        try:
            response = client.rpc("match_topics", {
                "query_embedding": embedding,
                "match_threshold": settings.duplicate_threshold,
                "match_count": 1
            }).execute()
            
            if response.data:
                matched_title = response.data[0].get("raw_title")
                similarity = response.data[0].get("similarity", 0.0)
                self.logger.info(
                    f"Semantic duplicate match found. Existing: '{matched_title}' "
                    f"(Similarity: {similarity:.4f})"
                )
                return True
        except Exception as e:
            self.logger.error(f"Error checking semantic duplicate via match_topics RPC: {e}")
            
        return False

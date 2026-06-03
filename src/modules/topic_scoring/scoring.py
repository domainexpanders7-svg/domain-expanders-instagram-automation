import json
from typing import Dict, Any
from src.modules.base import BaseModule
from src.common.clients.groq_client import GroqClientManager
from src.common.utils import clean_json_response
from database.connection import DBConnectionManager

class TopicScoringModule(BaseModule):
    def __init__(self):
        super().__init__("TopicScoring")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Query Groq to evaluate discovered topics, update scores in database."""
        self.logger.info("Executing Topic Scoring task...")
        
        client = DBConnectionManager.get_client()
        try:
            # 1. Fetch newly discovered topics that haven't been scored yet
            response = client.table("topics").select("id, raw_title").eq("status", "discovered").execute()
            candidate_rows = response.data or []
            
            for row in candidate_rows:
                topic_id = row.get("id")
                raw_title = row.get("raw_title")
                
                # 2. Invoke Groq API with context prompt
                scoring_prompt = (
                    f"Evaluate this Instagram post topic idea for relevance, tech feasibility, and viral hook potential:\n"
                    f"Topic: '{raw_title}'\n\n"
                    f"Format the output strictly as a JSON object containing:\n"
                    f"{{'relevance': <float 0-10>, 'feasibility': <float 0-10>, 'virality': <float 0-10>, 'reasoning': '<str>'}}"
                )
                
                response_raw = GroqClientManager.generate_text(
                    prompt=scoring_prompt,
                    system_prompt="You are a data analyst agent. You output clean JSON only."
                )
                
                try:
                    scores = clean_json_response(response_raw)
                    relevance = float(scores.get("relevance", 5.0))
                    feasibility = float(scores.get("feasibility", 5.0))
                    virality = float(scores.get("virality", 5.0))
                    
                    # Formula: Relevance (50%), Feasibility (30%), Virality (20%)
                    aggregate_score = (relevance * 0.5) + (feasibility * 0.3) + (virality * 0.2)
                    
                    # 3. Save scores back to database
                    status = "scored" if aggregate_score >= 6.5 else "rejected"
                    client.table("topics").update({
                        "score_relevance": relevance,
                        "score_feasibility": feasibility,
                        "score_engagement": virality,
                        "aggregate_score": aggregate_score,
                        "status": status
                    }).eq("id", topic_id).execute()
                    
                    self.logger.info(f"Topic ID {topic_id} scored: {aggregate_score:.2f} (Status: {status})")
                    
                except Exception as parse_error:
                    self.logger.error(f"Failed to parse scoring output: {parse_error}. Setting default values.")
                    client.table("topics").update({
                        "status": "failed_scoring"
                    }).eq("id", topic_id).execute()
        except Exception as e:
            self.logger.error(f"Error during database scoring pipeline: {e}")

        return payload

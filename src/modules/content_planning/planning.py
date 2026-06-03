from datetime import date, timedelta
from typing import Dict, Any
from src.modules.base import BaseModule
from database.connection import DBConnectionManager

class ContentPlanningModule(BaseModule):
    def __init__(self):
        super().__init__("ContentPlanning")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch scored topics, assign them to next empty date slots in the calendar grid."""
        self.logger.info("Executing Content Planning task...")
        
        client = DBConnectionManager.get_client()
        try:
            # 1. Fetch scored topics ordered by score
            response = client.table("topics").select("id").eq("status", "scored").order("aggregate_score", desc=True).execute()
            topic_rows = response.data or []
            if not topic_rows:
                self.logger.info("No fresh scored topics available for scheduling.")
                return payload
            
            # 2. Identify the first empty date starting from today
            current_date = date.today()
            scheduled_topics_count = 0
            
            for topic_row in topic_rows:
                topic_id = topic_row.get("id")
                slot_found = False
                attempts = 0
                
                # Search ahead for the next open date slot
                while not slot_found and attempts < 180:
                    target_date = current_date + timedelta(days=attempts)
                    target_date_str = target_date.isoformat()
                    
                    # Query slot schedule status from Supabase
                    cal_response = client.table("content_calendar").select("id").eq("scheduled_date", target_date_str).execute()
                    
                    if not cal_response.data:
                        # Allocate post type (alternate Carousel on odd days, Reel on even days)
                        content_type = "reel" if target_date.day % 2 == 0 else "carousel"
                        
                        client.table("content_calendar").insert({
                            "topic_id": topic_id,
                            "scheduled_date": target_date_str,
                            "content_type": content_type,
                            "status": "draft"
                        }).execute()
                        
                        # Mark topic as scheduled
                        client.table("topics").update({
                            "status": "scheduled"
                        }).eq("id", topic_id).execute()
                        
                        self.logger.info(f"Allocated Topic ID {topic_id} as '{content_type}' on {target_date}")
                        scheduled_topics_count += 1
                        slot_found = True
                    
                    attempts += 1
                        
            self.logger.info(f"Successfully scheduled {scheduled_topics_count} new content assets.")
        except Exception as e:
            self.logger.error(f"Error during calendar slotting logic: {e}")

        return payload

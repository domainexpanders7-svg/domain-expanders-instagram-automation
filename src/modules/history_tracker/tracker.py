from typing import Dict, Any
from src.modules.base import BaseModule
from database.connection import DBConnectionManager

class HistoryTrackerModule(BaseModule):
    def __init__(self):
        super().__init__("HistoryTracker")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Track post generation history and archive the validated draft details to the database."""
        self.logger.info("Executing History Tracker archive tasks...")
        
        calendar_id = payload.get("calendar_id")
        caption = payload.get("caption_draft", "")
        hashtags = payload.get("hashtags_draft", [])
        
        if not calendar_id:
            self.logger.warning("No calendar_id provided in payload. Skipping database write.")
            return payload

        client = DBConnectionManager.get_client()
        try:
            # 1. Archive content asset to DB
            response = client.table("content_assets").insert({
                "calendar_id": calendar_id,
                "headline": payload.get("carousel_draft", {}).get("headline") or payload.get("reel_draft", {}).get("headline") or "Untitled",
                "carousel_slides": payload.get("carousel_draft", {}).get("slides"),
                "reel_script": payload.get("reel_draft", {}).get("reel_script"),
                "caption": caption,
                "hashtags": hashtags,
                "review_score": payload.get("review_score"),
                "review_feedback": payload.get("review_feedback"),
                "brand_consistency_score": payload.get("brand_consistency_score")
            }).execute()
            
            asset_id = response.data[0].get("id") if response.data else "mock-asset-id"
            
            # 2. Update calendar status to approved or failed_review
            new_status = "approved" if payload.get("review_status") == "PASS" else "failed_review"
            client.table("content_calendar").update({
                "status": new_status
            }).eq("id", calendar_id).execute()
            
            self.logger.info(f"Successfully archived content asset. ID: {asset_id} (Status: {new_status})")
        except Exception as e:
            self.logger.error(f"Error archiving post metadata to DB: {e}")

        return payload

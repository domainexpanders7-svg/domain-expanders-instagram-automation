from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import date, datetime

class TopicBase(BaseModel):
    raw_title: str
    summary: Optional[str] = None
    source: str = "manual"

class TopicCreate(TopicBase):
    pass

class Topic(TopicBase):
    id: str
    status: str = "discovered"
    score_engagement: float = 0.0
    score_relevance: float = 0.0
    score_feasibility: float = 0.0
    aggregate_score: float = 0.0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Carousel slide sub-model
class CarouselSlide(BaseModel):
    slide_index: int
    graphic_cue: str
    header_text: str
    body_text: str

# Reel script scene sub-model
class ReelScene(BaseModel):
    scene_index: int
    duration_seconds: float
    visual_cue: str
    audio_cue: str
    voiceover_script: str

class ContentAssetCreate(BaseModel):
    calendar_id: str
    headline: str
    carousel_slides: Optional[List[CarouselSlide]] = None
    reel_script: Optional[List[ReelScene]] = None
    caption: str
    hashtags: List[str] = Field(default_factory=list)

class ContentAsset(ContentAssetCreate):
    id: str
    review_score: Optional[float] = None
    review_feedback: Optional[str] = None
    brand_consistency_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True

class CalendarSlot(BaseModel):
    id: str
    topic_id: Optional[str] = None
    scheduled_date: date
    content_type: str
    status: str
    created_at: datetime
    updated_at: datetime

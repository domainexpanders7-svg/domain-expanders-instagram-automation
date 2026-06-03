import pytest
from src.modules import (
    TopicDiscoveryModule,
    TopicScoringModule,
    ContentPlanningModule,
    CarouselGeneratorModule,
    ReelScriptGeneratorModule,
    CaptionGeneratorModule,
    HashtagGeneratorModule,
    BrandConsistencyModule,
    QualityReviewModule,
    HistoryTrackerModule
)

def test_pipeline_instantiation():
    """Verify that all pipeline components initialize and instantiate correctly."""
    modules = [
        TopicDiscoveryModule(),
        TopicScoringModule(),
        ContentPlanningModule(),
        CarouselGeneratorModule(),
        ReelScriptGeneratorModule(),
        CaptionGeneratorModule(),
        HashtagGeneratorModule(),
        BrandConsistencyModule(),
        QualityReviewModule(),
        HistoryTrackerModule()
    ]
    for module in modules:
        assert module.name is not None
        assert module.logger is not None


def test_mock_generation_run():
    """Run an end-to-end simulation of content generation in mock configuration."""
    payload = {
        "calendar_id": "00000000-0000-0000-0000-000000000000",
        "topic_title": "Automated CRM Syncing Solutions",
        "content_type": "carousel"
    }

    # Execute carousel, copy, hashtags, consistency, review
    payload = CarouselGeneratorModule().run(payload)
    assert "carousel_draft" in payload
    assert payload["carousel_draft"]["headline"] is not None

    payload = CaptionGeneratorModule().run(payload)
    assert "caption_draft" in payload

    payload = HashtagGeneratorModule().run(payload)
    assert "hashtags_draft" in payload
    assert len(payload["hashtags_draft"]) > 0

    payload = BrandConsistencyModule().run(payload)
    assert "brand_consistency_score" in payload
    assert payload["brand_consistency_status"] in ("PASS", "FAIL")

    payload = QualityReviewModule().run(payload)
    assert "review_score" in payload
    assert payload["review_status"] in ("PASS", "FAIL")

    payload = HistoryTrackerModule().run(payload)
    assert payload["calendar_id"] == "00000000-0000-0000-0000-000000000000"

import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import argparse
from typing import Dict, Any
from src.common.utils import setup_logger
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

logger = setup_logger("IAC-Engine.CLI")

def execute_discovery_pipeline(raw_trends_input: list) -> Dict[str, Any]:
    """Execute Discovery -> Scoring -> Planning sequences."""
    logger.info("Starting Daily Topic Discovery & Ingestion Pipeline...")
    
    payload = {"raw_trends": raw_trends_input}
    
    # 1. Discover Topics
    payload = TopicDiscoveryModule().run(payload)
    # 2. Score Topics
    payload = TopicScoringModule().run(payload)
    # 3. Plan Topics (Calendar slot allocation)
    payload = ContentPlanningModule().run(payload)
    
    logger.info("Daily Ingestion Pipeline execution finished.")
    return payload


def execute_generation_pipeline(calendar_id: str, topic_title: str, content_type: str) -> Dict[str, Any]:
    """Execute Carousel/Reel Gen -> Caption -> Hashtag -> Brand Check -> Quality Review -> History Archiver."""
    logger.info(f"Starting Generation Pipeline for '{topic_title}' ({content_type})...")
    
    payload = {
        "calendar_id": calendar_id,
        "topic_title": topic_title,
        "content_type": content_type
    }
    
    # 1. Generate core layout (Carousel or Reel script)
    if content_type.lower() == "carousel":
        payload = CarouselGeneratorModule().run(payload)
    else:
        payload = ReelScriptGeneratorModule().run(payload)
        
    # 2. Generate marketing copy
    payload = CaptionGeneratorModule().run(payload)
    payload = HashtagGeneratorModule().run(payload)
    
    # 3. Perform style audit and brand safety alignment checks
    payload = BrandConsistencyModule().run(payload)
    
    # 4. Perform final Adversarial AI validation check
    payload = QualityReviewModule().run(payload)
    
    # 5. Save content parameters to the database
    payload = HistoryTrackerModule().run(payload)
    
    logger.info("Generation Pipeline finished.")
    return payload


def run_health_check():
    """Verify loading of environment variables and validate connections to external APIs."""
    logger.info("Starting System Health Check...")
    
    from config.settings import settings
    from groq import Groq
    from google import genai
    from supabase import create_client

    results = {}

    # 1. Check Groq
    if not settings.groq_api_key or settings.groq_api_key == "mock_groq_key":
        results["Groq Connection"] = "FAIL (No API Key or mock key configured)"
    else:
        try:
            client = Groq(api_key=settings.groq_api_key)
            client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=5
            )
            results["Groq Connection"] = "PASS"
        except Exception as e:
            results["Groq Connection"] = f"FAIL ({str(e)})"

    # 2. Check Gemini
    if not settings.use_gemini:
        results["Gemini Connection"] = "DISABLED (Feature flag is set to False)"
    elif not settings.gemini_api_key or settings.gemini_api_key == "mock_gemini_key":
        results["Gemini Connection"] = "FAIL (No API Key or mock key configured)"
    else:
        try:
            client = genai.Client(api_key=settings.gemini_api_key)
            client.models.generate_content(
                model="gemini-2.5-flash",
                contents="ping"
            )
            results["Gemini Connection"] = "PASS"
        except Exception as e:
            results["Gemini Connection"] = f"FAIL ({str(e)})"

    # 3. Check Supabase
    if not settings.supabase_url or settings.supabase_url == "https://mock.supabase.co" or \
       not settings.supabase_anon_key or settings.supabase_anon_key == "mock_anon_key":
        results["Supabase Connection"] = "FAIL (No URL or Anon Key configured)"
    else:
        try:
            client = create_client(settings.supabase_url, settings.supabase_anon_key)
            client.table("topics").select("id").limit(1).execute()
            results["Supabase Connection"] = "PASS"
        except Exception as e:
            err_msg = str(e)
            if "relation" in err_msg.lower() or "does not exist" in err_msg.lower() or "42P01" in err_msg or "PGRST205" in err_msg or "schema cache" in err_msg.lower():
                # Connection / authentication succeeded, but table layout does not exist yet
                results["Supabase Connection"] = "PASS (Authenticated, database tables not migrated)"
            else:
                results["Supabase Connection"] = f"FAIL ({err_msg})"

    print("\n================ SYSTEM HEALTH STATUS ================")
    for service, status in results.items():
        print(f"{service:25} : {status}")
    print("======================================================\n")

    # Exit with code 1 if any check failed
    if any(status.startswith("FAIL") for status in results.values()):
        sys.exit(1)
    else:
        sys.exit(0)


def main():
    parser = argparse.ArgumentParser(description="Domain Expanders IAC-Engine Orchestration CLI.")
    
    parser.add_argument(
        "--discover", action="store_true",
        help="Run discovery, scoring, and calendar planning pipeline."
    )
    parser.add_argument(
        "--generate", action="store_true",
        help="Run generation, brand audit, quality review, and history logging pipeline."
    )
    parser.add_argument(
        "--health", action="store_true",
        help="Verify connection health for all APIs and database services."
    )
    
    # Parameters for manual override/testing
    parser.add_argument("--trends", type=str, nargs="+", help="Explicit list of trends to feed into discovery.")
    parser.add_argument("--calendar-id", type=str, help="Target content calendar ID for generation runs.")
    parser.add_argument("--topic", type=str, help="Specific topic text for manual generation runs.")
    parser.add_argument("--type", type=str, choices=["carousel", "reel"], help="Asset layout format.")

    args = parser.parse_args()

    if not any(vars(args).values()):
        parser.print_help()
        sys.exit(1)

    if args.health:
        run_health_check()

    elif args.discover:
        execute_discovery_pipeline(args.trends)

    elif args.generate:
        cal_id = args.calendar_id or "00000000-0000-0000-0000-000000000000"
        topic = args.topic or "Automating Lead Sourcing Pipelines"
        ctype = args.type or "carousel"
        execute_generation_pipeline(cal_id, topic, ctype)


if __name__ == "__main__":
    main()

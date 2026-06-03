import logging
from groq import Groq
from config.settings import settings

logger = logging.getLogger("IAC-Engine.GroqClient")

class GroqClientManager:
    _client = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            api_key = settings.groq_api_key
            if not api_key or api_key == "mock_groq_key":
                logger.warning("GROQ_API_KEY is not configured. Running in mock mode.")
                cls._client = "MOCK"
            else:
                try:
                    cls._client = Groq(api_key=api_key)
                except Exception as e:
                    logger.error(f"Error initializing Groq SDK: {e}. Falling back to mock.")
                    cls._client = "MOCK"
        return cls._client

    @classmethod
    def generate_text(cls, prompt: str, system_prompt: str = None, model: str = "llama-3.3-70b-versatile", max_tokens: int = 1000) -> str:
        client = cls.get_client()
        if client == "MOCK":
            return cls._get_mock_response(prompt)
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            return completion.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq API call failed: {e}. Returning fallback mock response.")
            return cls._get_mock_response(prompt)

    @classmethod
    def _get_mock_response(cls, prompt: str) -> str:
        logger.info("[MOCK GROQ] Generating fake text response...")
        # Basic check to provide somewhat relevant mocks
        lower_prompt = prompt.lower()
        if "score" in lower_prompt or "evaluate" in lower_prompt:
            return '{"relevance": 8.5, "feasibility": 9.0, "virality": 7.5, "reasoning": "Highly relevant B2B automation workflow with high audience retention potential."}'
        
        # Extract topic
        topic = "AI Automation"
        if "topic: '" in prompt:
            parts = prompt.split("topic: '")
            if len(parts) > 1:
                topic = parts[1].split("'")[0]
        elif "topic: \"" in prompt:
            parts = prompt.split("topic: \"")
            if len(parts) > 1:
                topic = parts[1].split("\"")[0]

        import json
        
        # Determine strategic response based on topic
        if "prospects never reply" in topic.lower():
            blueprint = {
                "strategic_blueprint": {
                    "pain_statement": "Prospects ignore cold emails and messages",
                    "financial_consequence": "No replies cost ₹10,000 per prospect",
                    "realistic_example": "Sending 100 messages with 0 replies",
                    "desired_outcome": "Get replies in 30 seconds",
                    "cta": "SYSTEM"
                },
                "headline": "Why Prospects Never Reply",
                "reel_script": [
                    {"scene_index": 1, "type": "hook", "voiceover_script": "STOP sending messages that get ignored"},
                    {"scene_index": 2, "type": "pain_point", "voiceover_script": "Cold outreach fails and leaks sales REVENUE"},
                    {"scene_index": 3, "type": "consequence", "voiceover_script": "Slow response times KILL eighty percent of sales"},
                    {"scene_index": 4, "type": "proof", "voiceover_script": "Our client booked 11 APPOINTMENTS this week"},
                    {"scene_index": 5, "type": "solution", "voiceover_script": "AUTOMATE follow ups to get instant replies"},
                    {"scene_index": 6, "type": "cta", "voiceover_script": "Comment SYSTEM to double sales today"}
                ],
                "slides": [
                    {"slide_index": 1, "type": "hook", "main_text": "STOP sending messages that get ignored"},
                    {"slide_index": 2, "type": "pain_point", "main_text": "Cold outreach fails and leaks REVENUE"},
                    {"slide_index": 3, "type": "why_it_happens", "main_text": "Slow response times KILL sales conversions"},
                    {"slide_index": 4, "type": "solution", "main_text": "AUTOMATE follow ups for instant replies"},
                    {"slide_index": 5, "type": "cta", "main_text": "DM us SYSTEM to scale today"}
                ]
            }
        elif "revenue leak" in topic.lower() or "50,000" in topic.lower():
            blueprint = {
                "strategic_blueprint": {
                    "pain_statement": "Manual lead copying delays routing",
                    "financial_consequence": "One missed lead costs ₹50,000",
                    "realistic_example": "Leads sit in inbox for hours",
                    "desired_outcome": "Respond in 30 seconds instead of hours",
                    "cta": "LEAK"
                },
                "headline": "The ₹50,000 Revenue Leak",
                "reel_script": [
                    {"scene_index": 1, "type": "hook", "voiceover_script": "Your inbox leaks fifty thousand in REVENUE"},
                    {"scene_index": 2, "type": "pain_point", "voiceover_script": "Manual lead copying delays sales FOLLOWUP"},
                    {"scene_index": 3, "type": "consequence", "voiceover_script": "Slow follow up kills lead CONVERSIONS"},
                    {"scene_index": 4, "type": "proof", "voiceover_script": "Our client booked eleven APPOINTMENTS instantly"},
                    {"scene_index": 5, "type": "solution", "voiceover_script": "AUTOMATE lead routing to reps under 10 seconds"},
                    {"scene_index": 6, "type": "cta", "voiceover_script": "Comment LEAK to claim your system"}
                ],
                "slides": [
                    {"slide_index": 1, "type": "hook", "main_text": "Your inbox leaks fifty thousand in REVENUE"},
                    {"slide_index": 2, "type": "pain_point", "main_text": "Manual copying delays sales FOLLOWUP"},
                    {"slide_index": 3, "type": "why_it_happens", "main_text": "Slow follow up kills lead CONVERSIONS"},
                    {"slide_index": 4, "type": "solution", "main_text": "AUTOMATE lead routing under ten seconds"},
                    {"slide_index": 5, "type": "cta", "main_text": "DM us LEAK to claim system"}
                ]
            }
        elif "competitor called first" in topic.lower():
            blueprint = {
                "strategic_blueprint": {
                    "pain_statement": "Slow speed to lead",
                    "financial_consequence": "Competitors steal ₹20,000 deals daily",
                    "realistic_example": "Calling leads 3 hours too late",
                    "desired_outcome": "Call leads in 30 seconds",
                    "cta": "FAST"
                },
                "headline": "Your Competitor Called First",
                "reel_script": [
                    {"scene_index": 1, "type": "hook", "voiceover_script": "Your COMPETITOR called your lead first"},
                    {"scene_index": 2, "type": "pain_point", "voiceover_script": "Calling hours late leaks thousands in REVENUE"},
                    {"scene_index": 3, "type": "consequence", "voiceover_script": "Slow follow up kills lead CONVERSIONS"},
                    {"scene_index": 4, "type": "proof", "voiceover_script": "Our clients book appointments while SLEEPING"},
                    {"scene_index": 5, "type": "solution", "voiceover_script": "AUTOMATE your speed to lead instantly"},
                    {"scene_index": 6, "type": "cta", "voiceover_script": "Comment FAST to close deals today"}
                ],
                "slides": [
                    {"slide_index": 1, "type": "hook", "main_text": "Your COMPETITOR called your lead first"},
                    {"slide_index": 2, "type": "pain_point", "main_text": "Calling hours late leaks sales REVENUE"},
                    {"slide_index": 3, "type": "why_it_happens", "main_text": "Slow follow up kills lead CONVERSIONS"},
                    {"slide_index": 4, "type": "solution", "main_text": "AUTOMATE your speed to lead instantly"},
                    {"slide_index": 5, "type": "cta", "main_text": "DM us FAST to close deals"}
                ]
            }
        else:
            blueprint = {
                "strategic_blueprint": {
                    "pain_statement": f"Slow response to {topic}",
                    "financial_consequence": "Missed leads bleed potential cash daily",
                    "realistic_example": "Prospects waiting hours for answers",
                    "desired_outcome": "Automate response pipeline instantly",
                    "cta": "SYSTEM"
                },
                "headline": f"Scale {topic} Instantly",
                "reel_script": [
                    {"scene_index": 1, "type": "hook", "voiceover_script": f"STOP ignoring your {topic} leads today"},
                    {"scene_index": 2, "type": "pain_point", "voiceover_script": "Slow follow ups leak thousands in REVENUE"},
                    {"scene_index": 3, "type": "consequence", "voiceover_script": "Missed leads kill your sales CONVERSIONS"},
                    {"scene_index": 4, "type": "proof", "voiceover_script": "Our client booked eleven APPOINTMENTS instantly"},
                    {"scene_index": 5, "type": "solution", "voiceover_script": f"AUTOMATE your entire {topic} pipeline now"},
                    {"scene_index": 6, "type": "cta", "voiceover_script": "Comment SYSTEM to scale your revenue"}
                ],
                "slides": [
                    {"slide_index": 1, "type": "hook", "main_text": f"STOP ignoring your {topic} leads today"},
                    {"slide_index": 2, "type": "pain_point", "main_text": "Slow follow ups leak thousands in REVENUE"},
                    {"slide_index": 3, "type": "why_it_happens", "main_text": "Missed leads kill your sales CONVERSIONS"},
                    {"slide_index": 4, "type": "solution", "main_text": f"AUTOMATE your entire {topic} pipeline now"},
                    {"slide_index": 5, "type": "cta", "main_text": "DM us SYSTEM to scale revenue"}
                ]
            }

        return json.dumps(blueprint)

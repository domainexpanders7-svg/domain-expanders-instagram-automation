import logging
from google import genai
from config.settings import settings

logger = logging.getLogger("IAC-Engine.GeminiClient")

class GeminiClientManager:
    _client = None

    @classmethod
    def get_client(cls):
        if not settings.use_gemini:
            logger.info("Gemini feature flag (use_gemini) is disabled. Bypassing SDK initialization.")
            return "MOCK"

        if cls._client is None:
            api_key = settings.gemini_api_key
            if not api_key or api_key == "mock_gemini_key":
                logger.warning("GEMINI_API_KEY is not configured. Running in mock mode.")
                cls._client = "MOCK"
            else:
                try:
                    cls._client = genai.Client(api_key=api_key)
                except Exception as e:
                    logger.error(f"Error initializing Gemini SDK: {e}. Falling back to mock.")
                    cls._client = "MOCK"
        return cls._client

    @classmethod
    def analyze_content(cls, prompt: str, media_paths: list = None, model: str = "gemini-1.5-pro") -> str:
        # Check if Gemini is disabled
        if not settings.use_gemini:
            logger.info("Gemini integration is disabled. Delegating content analysis request to Groq...")
            if media_paths:
                logger.warning(f"Bypassing multimodal media files {media_paths} as Groq operates in text-only mode.")
            
            from src.common.clients.groq_client import GroqClientManager
            try:
                # Use Groq for text-based analysis
                response = GroqClientManager.generate_text(
                    prompt=prompt,
                    system_prompt="You are an AI brand safety and quality auditor. Return valid JSON only matching the schema requested."
                )
                return response
            except Exception as e:
                logger.error(f"Failed to delegate analysis to Groq: {e}. Returning fallback mock response.")
                return cls._get_mock_response(prompt)

        client = cls.get_client()
        if client == "MOCK":
            return cls._get_mock_response(prompt)
        
        try:
            contents = [prompt]
            if media_paths:
                for path in media_paths:
                    logger.info(f"Loading media asset: {path}")
                    with open(path, "rb") as f:
                        file_data = f.read()
                    contents.append({"data": file_data, "mime_type": cls._get_mime_type(path)})

            response = client.models.generate_content(
                model=model,
                contents=contents
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini API call failed: {e}. Returning fallback mock response.")
            return cls._get_mock_response(prompt)

    @classmethod
    def generate_embedding(cls, text: str, model: str = "text-embedding-004") -> list:
        # Check if Gemini is disabled
        if not settings.use_gemini:
            logger.debug("Gemini integration is disabled. Returning fallback mock embedding array.")
            return [0.0] * 1536

        client = cls.get_client()
        if client == "MOCK":
            return [0.1] * 1536
        try:
            response = client.models.embed_content(
                model=model,
                contents=text
            )
            return response.embeddings[0].values
        except Exception as e:
            logger.error(f"Gemini Embedding failed: {e}. Returning mock array.")
            return [0.0] * 1536

    @classmethod
    def _get_mime_type(cls, file_path: str) -> str:
        ext = file_path.split(".")[-1].lower()
        mapping = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
            "mp4": "video/mp4",
            "mp3": "audio/mp3"
        }
        return mapping.get(ext, "application/octet-stream")

    @classmethod
    def _get_mock_response(cls, prompt: str) -> str:
        logger.info("[MOCK GEMINI] Analyzing input content...")
        lower_prompt = prompt.lower()
        if "quality" in lower_prompt or "review" in lower_prompt:
            return '{"status": "PASS", "score": 9.2, "feedback": "Excellent technical layout. Tone is highly professional and consistent with Brand voice."}'
        elif "consistent" in lower_prompt or "brand" in lower_prompt:
            return '{"score": 0.94, "verdict": "PASS"}'
        return "This is a mock analysis response from the offline Gemini client."

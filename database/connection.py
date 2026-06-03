import logging
from typing import Any
from config.settings import settings

logger = logging.getLogger("IAC-Engine.Database")

class DBConnectionManager:
    _supabase_client = None

    @classmethod
    def get_client(cls):
        """Retrieve the Supabase client instance. 
        
        Falls back to MockSupabaseClient if credentials are not configured.
        """
        if cls._supabase_client is None:
            url = settings.supabase_url
            key = settings.supabase_anon_key

            if not url or url == "https://mock.supabase.co" or not key or key == "mock_anon_key":
                logger.warning("Supabase credentials not configured or using mock values. Running in offline/mock mode.")
                cls._supabase_client = MockSupabaseClient()
            else:
                try:
                    from supabase import create_client
                    cls._supabase_client = create_client(url, key)
                    logger.info("Supabase client successfully initialized.")
                except Exception as e:
                    logger.error(f"Failed to initialize Supabase client: {e}. Falling back to mock client.")
                    cls._supabase_client = MockSupabaseClient()

        return cls._supabase_client


class MockSupabaseClient:
    """Mock Supabase client that emulates standard PostgREST queries for offline operation."""
    def table(self, table_name: str):
        return MockTable(table_name)


class MockTable:
    def __init__(self, table_name: str):
        self.table_name = table_name
        self.filters = {}

    def insert(self, data: Any):
        logger.debug(f"[MOCK SUPABASE] Inserting data into '{self.table_name}': {data}")
        # Return a list containing a dict with a generated ID
        import uuid
        mock_id = str(uuid.uuid4())
        
        # Merge ID and return list data structure
        if isinstance(data, dict):
            inserted_data = {**data, "id": mock_id}
        else:
            inserted_data = [{"id": mock_id}]
            
        return MockResponse(inserted_data)

    def select(self, columns: str = "*"):
        logger.debug(f"[MOCK SUPABASE] Selecting columns '{columns}' from '{self.table_name}'")
        return self

    def eq(self, column: str, value: Any):
        logger.debug(f"[MOCK SUPABASE] Filtering where '{column}' == '{value}'")
        self.filters[column] = value
        return self

    def order(self, column: str, desc: bool = False):
        return self

    def update(self, data: dict):
        logger.debug(f"[MOCK SUPABASE] Updating '{self.table_name}' with data: {data}")
        return self

    def execute(self):
        # Emulate select values based on target query table
        if self.table_name == "topics":
            if self.filters.get("status") == "discovered":
                return MockResponse([
                    {"id": "11111111-1111-1111-1111-111111111111", "raw_title": "Integrating custom database hooks into GoHighLevel using Python"},
                    {"id": "22222222-2222-2222-2222-222222222222", "raw_title": "5-minute speed-to-lead workflow using SMS APIs and Google Sheets"}
                ])
            # Return list of scored topics
            return MockResponse([
                {"id": "11111111-1111-1111-1111-111111111111", "aggregate_score": 8.5}
            ])
        elif self.table_name == "content_calendar":
            # Emulate no conflicting dates in content schedule queries
            return MockResponse([])
            
        return MockResponse([])


class MockResponse:
    def __init__(self, data: Any):
        self.data = data

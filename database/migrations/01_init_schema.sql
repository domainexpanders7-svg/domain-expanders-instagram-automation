-- Enable the pgvector extension to work with embedding vectors
CREATE EXTENSION IF NOT EXISTS vector;

-- Create topics table
CREATE TABLE IF NOT EXISTS topics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    raw_title TEXT NOT NULL UNIQUE,
    summary TEXT,
    status TEXT NOT NULL DEFAULT 'discovered',
    score_relevance NUMERIC,
    score_feasibility NUMERIC,
    score_engagement NUMERIC,
    aggregate_score NUMERIC,
    embedding VECTOR(1536),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Create HNSW index for cosine distance searches on the topics embedding column
CREATE INDEX IF NOT EXISTS topics_embedding_idx ON topics USING hnsw (embedding vector_cosine_ops);

-- Create content_calendar table
CREATE TABLE IF NOT EXISTS content_calendar (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_id UUID REFERENCES topics(id) ON DELETE CASCADE,
    scheduled_date DATE NOT NULL UNIQUE,
    content_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Create content_assets table
CREATE TABLE IF NOT EXISTS content_assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    calendar_id UUID REFERENCES content_calendar(id) ON DELETE CASCADE,
    headline TEXT NOT NULL,
    carousel_slides JSONB,
    reel_script TEXT,
    caption TEXT,
    hashtags TEXT[],
    review_score NUMERIC,
    review_feedback TEXT,
    brand_consistency_score NUMERIC,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Create performance_history table
CREATE TABLE IF NOT EXISTS performance_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID REFERENCES content_assets(id) ON DELETE CASCADE,
    insights_fetched_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    saves INTEGER DEFAULT 0,
    impressions INTEGER DEFAULT 0,
    reach INTEGER DEFAULT 0,
    engagement_rate NUMERIC DEFAULT 0.0
);

-- Indexes for performance & query optimization
CREATE INDEX IF NOT EXISTS content_calendar_topic_id_idx ON content_calendar(topic_id);
CREATE INDEX IF NOT EXISTS content_calendar_scheduled_date_idx ON content_calendar(scheduled_date);
CREATE INDEX IF NOT EXISTS content_assets_calendar_id_idx ON content_assets(calendar_id);
CREATE INDEX IF NOT EXISTS performance_history_asset_id_idx ON performance_history(asset_id);

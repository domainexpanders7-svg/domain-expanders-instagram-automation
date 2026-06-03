-- Seed topics
INSERT INTO topics (raw_title, summary, status, score_relevance, score_feasibility, score_engagement, aggregate_score)
VALUES 
('Integrating custom database hooks into GoHighLevel using Python', 'AI-discovered topic: GHL custom hooks', 'scored', 9.0, 8.5, 7.0, 8.45),
('5-minute speed-to-lead workflow using SMS APIs and Google Sheets', 'AI-discovered topic: speed-to-lead SMS', 'scored', 8.5, 9.0, 8.0, 8.55),
('Automatically syncing CRM leads with Stripe payments', 'AI-discovered topic: stripe sync', 'discovered', NULL, NULL, NULL, NULL)
ON CONFLICT (raw_title) DO NOTHING;

-- Seed calendar and assets
DO $$
DECLARE
    topic1_id UUID;
    calendar1_id UUID;
BEGIN
    -- Get ID of the GHL topic
    SELECT id INTO topic1_id FROM topics WHERE raw_title = '5-minute speed-to-lead workflow using SMS APIs and Google Sheets' LIMIT 1;
    
    IF topic1_id IS NOT NULL THEN
        -- Insert into calendar
        INSERT INTO content_calendar (topic_id, scheduled_date, content_type, status)
        VALUES (topic1_id, CURRENT_DATE + INTERVAL '1 day', 'carousel', 'approved')
        ON CONFLICT (scheduled_date) DO NOTHING
        RETURNING id INTO calendar1_id;

        -- Update the topic to scheduled
        UPDATE topics SET status = 'scheduled' WHERE id = topic1_id;

        IF calendar1_id IS NOT NULL THEN
            -- Insert into assets
            INSERT INTO content_assets (calendar_id, headline, carousel_slides, caption, hashtags, review_score, review_feedback, brand_consistency_score)
            VALUES (
                calendar1_id, 
                '5-Minute Speed-to-Lead Automation', 
                '[{"title": "Intro", "body": "Why speed-to-lead matters."}, {"title": "The Tech Stack", "body": "SMS API + Google Sheets."}]'::jsonb,
                'Never lose a lead again. Here is our 5-minute automation breakdown.', 
                ARRAY['#leadgen', '#automation', '#growthhacking'], 
                8.5, 
                'Strong structure, high relevance.', 
                9.0
            );
        END IF;
    END IF;
END $$;

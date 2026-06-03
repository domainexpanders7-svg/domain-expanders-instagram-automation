# Instagram Automation Content & Acquisition Engine (IAC-Engine)

This repository hosts the **IAC-Engine** for **Domain Expanders**—a production-grade, AI-powered system designed to automate topic discovery, calendar planning, content drafting (Carousels & Reels), and multi-agent adversarial reviews.

The engine uses **Groq** for high-speed textual content generation, **Gemini** for multi-modal verification and quality review gates, and **Supabase** as the remote datastore.

---

## 🛠️ Quick Start

### 1. Setup Environment
Clone the repository and install the dependencies:
```bash
pip install -r requirements.txt
```

Create a `.env` file in the root directory using the layout from `.env.example`:
```bash
cp .env.example .env
```
Edit `.env` to include your:
- `GEMINI_API_KEY`
- `GROQ_API_KEY`
- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`

---

## 🤖 System CLI Usage
The engine runs via a command-line interface in `src/main.py`.

### Run Ingestion, Scoring, and Calendar Planning
This workflow scrapes raw trends, uses Groq to score them, filters out duplicates using semantic embeddings, and schedules approved topics on empty calendar days:
```bash
python src/main.py --discover
```

### Run Asset Generation & Quality Gate Reviews
This workflow picks scheduled calendar slots, generates visual carousels/reels, captions, and hashtags, runs a brand consistency audit, and applies an adversarial review via Gemini:
```bash
python src/main.py --generate --topic "Speed-To-Lead CRM Systems" --type carousel
```

---

## 🏗️ Architecture

### 1. Supabase Database Schema
Execute the schema definitions on your Supabase Postgres Database instance. The engine utilizes `pgvector` to run cosine similarity queries for topic deduplication:
```sql
SELECT id FROM topics WHERE (1 - (embedding <=> :new_embedding)) > 0.85;
```

### 2. GitHub Actions Integration
Workflows are configured under `.github/workflows/`:
1.  **daily_topic_discovery.yml:** Runs daily to search trends, score topics, and schedule content.
2.  **content_generation_pipeline.yml:** Runs automatically or on-demand to process planned slots and generate ready-to-post drafts.

---

## 🧪 Running Tests
Verify the pipeline works correctly with:
```bash
$env:PYTHONPATH="."; pytest tests/
```
The test suite validates module instantiation, Supabase client fallbacks, and executes mock-environment pipeline simulations.

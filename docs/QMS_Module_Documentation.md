# QMS Module Documentation

## Overview
This document describes the 6 Quality Management System (QMS) modules for the HCP-CRM system, outlining their workflows, integration points, and example implementations.

---

## Module 1: Interaction Logging & Tracking

### Purpose
Capture and store all HCP interactions with automatic AI summarization and entity extraction.

### Workflow
1. Sales rep completes interaction with HCP
2. Enters details via LogInteractionScreen (manual or voice)
3. AI agent (gemma2-9b-it) generates summary
4. Data stored in InteractionDB
5. HCP profile updated automatically

### Key Features
- Dual-panel UI (Form + AI Chat)
- Automatic sentiment analysis
- Material tracking
- AI-generated summaries
- Real-time validation

### Example Use Case
```
Input:
- HCP: Dr. Sarah Chen
- Specialty: Cardiology
- Sentiment: Positive
- Materials: Clinical Study, Product Brochure
- Notes: "Discussed new cardiac medication efficacy..."

Output:
- Interaction ID: 1234
- AI Summary: "Productive meeting with Dr. Chen discussing cardiac medication efficacy. Shared clinical study and product brochure. Follow-up scheduled for product demo."
```

---

## Module 2: AI Entity Extraction

### Purpose
Convert unstructured text into structured interaction data using NLP.

### Workflow
1. User provides free-form text
2. LLM (gemma2-9b-it) extracts entities
3. Structured data returned
4. Auto-populate form fields

### Key Features
- Named entity recognition
- Sentiment detection
- Topic extraction
- Material identification
- Action item extraction

### Example Use Case
```
Input (Free Text):
"Had a great conversation with Dr. Martinez about our new oncology drug. 
She was very interested in the Phase III results. Gave her the clinical 
trial brochure and sample kit. She wants to schedule a follow-up demo 
next week."

Output (Structured):
{
  "hcp_name": "Dr. Martinez",
  "specialty": "Oncology",
  "sentiment": "Positive",
  "topics": ["oncology drug", "Phase III results", "clinical trial"],
  "materials": ["clinical trial brochure", "sample kit"],
  "next_steps": ["schedule follow-up demo next week"]
}
```

---

## Module 3: Follow-Up Recommendations

### Purpose
AI-powered next-best-action suggestions based on interaction history and context.

### Workflow
1. User requests follow-up suggestions
2. Agent retrieves HCP interaction history
3. LLM (llama-3.3-70b) analyzes context
4. Generates 3-5 specific recommendations
5. Displays actionable suggestions

### Key Features
- Context-aware recommendations
- Historical trend analysis
- Sentiment-based prioritization
- Personalized action items
- Timeline suggestions

### Example Use Case
```
Input:
- HCP: Dr. Sarah Chen
- Recent Interaction: Positive meeting about cardiac medication
- History: 5 previous interactions, all positive

Output (Suggestions):
1. Schedule product demo within next 7 days
2. Send Phase III clinical trial results PDF
3. Introduce to cardiology medical liaison
4. Provide pricing comparison vs. competitors
5. Invite to upcoming cardiology webinar (March 15)
```

---

## Module 4: HCP Search & History

### Purpose
Comprehensive search and historical analysis of HCP interactions.

### Workflow
1. User searches for HCP by name
2. System retrieves all past interactions
3. Displays interaction timeline
4. Shows sentiment trend analysis
5. Provides material distribution

### Key Features
- Fuzzy name search
- Interaction timeline
- Sentiment trend visualization
- Material usage tracking
- Engagement scoring

### Example Use Case
```
Input:
- Search Query: "Dr. Chen"

Output:
{
  "hcp_name": "Dr. Sarah Chen",
  "total_interactions": 8,
  "sentiment_trend": {
    "Positive": 6,
    "Neutral": 2,
    "Negative": 0
  },
  "recent_interactions": [
    {
      "date": "2024-02-10",
      "sentiment": "Positive",
      "summary": "Productive meeting about cardiac medication...",
      "materials": ["Clinical Study", "Product Brochure"]
    }
  ]
}
```

---

## Module 5: Interaction Editing & Versioning

### Purpose
Modify existing interactions with automatic summary regeneration.

### Workflow
1. User selects interaction to edit
2. Modifies form fields
3. Submits changes
4. AI regenerates summary
5. Updates database with timestamp

### Key Features
- Field-level editing
- Auto-summary regeneration
- Update timestamp tracking
- Change history
- Validation

### Example Use Case
```
Input:
- Interaction ID: 1234
- Update: sentiment from "Neutral" to "Positive"
- Update: add material "Sample Kit"

Output:
- Updated Interaction ID: 1234
- New AI Summary: "Highly positive meeting with Dr. Chen..."
- Updated At: 2024-02-11 14:30:00
```

---

## Module 6: Analytics & Reporting Dashboard

### Purpose
Aggregate analytics across all interactions for insights and trends.

### Workflow
1. System aggregates all interactions
2. Calculates KPIs
3. Generates visualizations
4. Identifies trends
5. Exports reports

### Key Features
- Sentiment distribution
- Material effectiveness
- HCP engagement metrics
- Rep performance tracking
- Trend forecasting

### Key Metrics
1. **Total Interactions**: Count by period
2. **Sentiment Breakdown**: Positive/Neutral/Negative %
3. **Top HCPs**: By interaction count
4. **Material Usage**: Most shared materials
5. **Follow-up Rate**: % completed vs. suggested

### Example Dashboard View
```
Period: Last 30 Days

Total Interactions: 156
Sentiment Distribution:
- Positive: 72% (112)
- Neutral: 23% (36)
- Negative: 5% (8)

Top 5 HCPs:
1. Dr. Sarah Chen - 8 interactions (100% positive)
2. Dr. James Martinez - 6 interactions (83% positive)
3. Dr. Lisa Wang - 5 interactions (60% positive)

Most Shared Materials:
1. Clinical Study - 89 times
2. Product Brochure - 76 times
3. Sample Kit - 54 times

Follow-up Completion: 68%
```

---

## Integration Architecture

### Data Flow
```
User Input → Frontend (React/Redux)
           ↓
    API (FastAPI)
           ↓
    LangGraph Agent → AI Models (Groq)
           ↓
    Database (SQLAlchemy)
           ↓
    Response → Frontend Display
```

### AI Models
- **gemma2-9b-it**: Summarization, entity extraction
- **llama-3.3-70b**: Follow-up suggestions, conversational AI

### Database Schema
- **InteractionDB**: Core interaction records
- **HCPDB**: HCP profiles and aggregates

---

## API Endpoints Summary

### Chat
- `POST /api/chat` - LangGraph agent interaction

### Interactions
- `POST /api/interactions` - Create
- `GET /api/interactions` - List all
- `GET /api/interactions/{id}` - Get one
- `PUT /api/interactions/{id}` - Update
- `DELETE /api/interactions/{id}` - Delete

### HCP
- `GET /api/hcp/search?query=<name>` - Search
- `GET /api/hcp/history/{name}` - Get history
- `GET /api/hcp/list` - List all

---

## Deployment Checklist

- [ ] Set GROQ_API_KEY in .env
- [ ] Configure DATABASE_URL
- [ ] Install backend dependencies: `pip install -r requirements.txt`
- [ ] Install frontend dependencies: `npm install`
- [ ] Initialize database: `python -m backend.database`
- [ ] Start backend: `uvicorn backend.main:app --reload`
- [ ] Start frontend: `npm run dev`

---

## Future Enhancements

1. **Voice Input**: Integrate speech-to-text for hands-free logging
2. **Mobile App**: Native iOS/Android support
3. **Calendar Integration**: Sync with Outlook/Google Calendar
4. **Email Automation**: Auto-send follow-up emails
5. **Compliance Tracking**: Pharma regulatory compliance
6. **Multi-language**: Support for international markets

---

*Document Version: 1.0*  
*Last Updated: 2024-02-14*

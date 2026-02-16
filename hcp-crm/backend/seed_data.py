"""
Seed the HCP-CRM database with realistic mock interaction data.
Run this script to populate your database with sample data for testing.

Usage: python seed_data.py
"""

import sys
from datetime import datetime, timedelta
from database import SessionLocal, InteractionDB

# Mock data representing realistic pharmaceutical field rep interactions
MOCK_INTERACTIONS = [
    {
        "hcp_name": "Dr. Sarah Chen",
        "interaction_type": "Meeting",
        "date": "2025-02-10",
        "time": "14:30",
        "attendees": "Dr. Chen, Cardiology Team Lead",
        "topics_discussed": "Discussed Phase III trial results for CardioMax. Dr. Chen showed strong interest in the REDUCE-MI study outcomes, particularly the 35% reduction in major adverse cardiac events. Asked detailed questions about the safety profile in elderly patients (>75 years).",
        "materials_shared": '["CardioMax Phase III Study Results", "REDUCE-MI Clinical Data Sheet", "Prescribing Information"]',
        "samples_distributed": '["CardioMax 10mg Starter Kit", "CardioMax 20mg Trial Pack"]',
        "sentiment": "Positive",
        "outcomes": "Dr. Chen agreed to review the data with her team and consider CardioMax for her high-risk MI patients. Expressed interest in participating in the upcoming advisory board.",
        "follow_up_actions": "Schedule follow-up call in 2 weeks to discuss formulary inclusion. Send invitation for March 15 advisory board meeting.",
        "ai_summary": "Productive meeting with Dr. Sarah Chen discussing CardioMax Phase III data. Strong positive reception to REDUCE-MI study results. Dr. Chen interested in advisory board participation and will review data with cardiology team for formulary consideration.",
    },
    {
        "hcp_name": "Dr. Michael Rodriguez",
        "interaction_type": "Phone Call",
        "date": "2025-02-12",
        "time": "10:15",
        "attendees": "Dr. Rodriguez",
        "topics_discussed": "Follow-up on NeuroRx for Alzheimer's patients. Dr. Rodriguez reported good tolerability in his current patients but questioned the cost-effectiveness compared to generic alternatives. Discussed patient assistance programs.",
        "materials_shared": '["NeuroRx Patient Assistance Program", "Health Economics White Paper"]',
        "samples_distributed": '[]',
        "sentiment": "Neutral",
        "outcomes": "Dr. Rodriguez acknowledged the clinical benefits but raised concerns about out-of-pocket costs for Medicare patients. Will consider NeuroRx for appropriate patients if copay assistance is available.",
        "follow_up_actions": "Email patient assistance enrollment forms. Connect Dr. Rodriguez with reimbursement specialist. Follow up in 3 weeks.",
        "ai_summary": "Phone call with Dr. Michael Rodriguez regarding NeuroRx prescribing. Positive clinical feedback but cost concerns for Medicare population. Provided patient assistance program information and will arrange reimbursement specialist consultation.",
    },
    {
        "hcp_name": "Dr. Emily Watson",
        "interaction_type": "CME Event",
        "date": "2025-02-08",
        "time": "18:00",
        "attendees": "Dr. Watson, Dr. Patel, Dr. Kim, 12 other oncologists",
        "topics_discussed": "Attended OncoBoost CME dinner presentation on novel immunotherapy combinations in metastatic melanoma. Dr. Watson asked about the ORR data in BRAF-mutant vs wild-type patients. Engaged discussion on managing immune-related adverse events.",
        "materials_shared": '["OncoBoost CME Clinical Monograph", "irAE Management Guidelines", "Combination Therapy Algorithm"]',
        "samples_distributed": '[]',
        "sentiment": "Positive",
        "outcomes": "Dr. Watson expressed strong interest in OncoBoost for her second-line melanoma patients. Requested access to NCCN guidelines update and patient selection criteria.",
        "follow_up_actions": "Send NCCN updates and patient selection flowchart. Invite to speaker training program for regional KOL development. Schedule 1-on-1 follow-up in 10 days.",
        "ai_summary": "CME event with Dr. Emily Watson and oncology group. OncoBoost immunotherapy data well-received, particularly combination strategies. Dr. Watson shows KOL potential and interest in speaker development program.",
    },
    {
        "hcp_name": "Dr. Robert Thompson",
        "interaction_type": "Virtual Call",
        "date": "2025-02-14",
        "time": "09:00",
        "attendees": "Dr. Thompson, Medical Science Liaison - Dr. James Park",
        "topics_discussed": "Addressed concerns about DiabeCure's gastrointestinal side effects. Dr. Thompson reported 3 patients discontinued due to nausea. MSL provided updated dose titration protocol and anti-nausea co-prescription strategies.",
        "materials_shared": '["DiabeCure Titration Protocol v2.0", "GI Tolerability Optimization Guide"]',
        "samples_distributed": '[]',
        "sentiment": "Negative",
        "outcomes": "Dr. Thompson willing to retry DiabeCure with revised titration schedule but remains skeptical. Prefers GLP-1 alternatives for now due to better patient adherence.",
        "follow_up_actions": "Medical affairs follow-up in 1 week. Escalate to regional medical director if concerns persist. Consider patient case studies for troubleshooting.",
        "ai_summary": "Virtual call with Dr. Robert Thompson addressing DiabeCure tolerability issues. Provided updated titration protocols via MSL support. Dr. Thompson cautiously willing to retry but maintains preference for GLP-1 competitors. Medical affairs escalation may be needed.",
    },
    {
        "hcp_name": "Dr. Lisa Martinez",
        "interaction_type": "Conference",
        "date": "2025-02-05",
        "time": "13:00",
        "attendees": "Dr. Martinez, Conference attendees (ACC Annual Meeting)",
        "topics_discussed": "Connected with Dr. Martinez at ACC booth. Discussed her experience with CardioMax in heart failure patients. She shared positive feedback on symptom reduction but mentioned prior auth delays with insurers.",
        "materials_shared": '["CardioMax Heart Failure Clinical Brief", "Prior Authorization Quick Start Guide"]',
        "samples_distributed": '[]',
        "sentiment": "Positive",
        "outcomes": "Dr. Martinez confirmed she will continue prescribing CardioMax and appreciated the prior auth support resources. Expressed interest in presenting case studies at local HF symposium.",
        "follow_up_actions": "Connect Dr. Martinez with access/reimbursement team. Explore speaker bureau opportunity for local symposium. Follow up post-conference in 1 week.",
        "ai_summary": "ACC conference engagement with Dr. Lisa Martinez. Positive CardioMax experience in HF population with prior auth challenges. Provided access support resources and identified potential speaker bureau opportunity.",
    },
    {
        "hcp_name": "Dr. Amanda Lee",
        "interaction_type": "Sample Drop",
        "date": "2025-02-13",
        "time": "08:30",
        "attendees": "Office Manager - Karen",
        "topics_discussed": "Dropped off PainRelief samples as requested by Dr. Lee's office. Left clinical updates on the new extended-release formulation. Office manager mentioned Dr. Lee is very pleased with patient feedback on ER formulation.",
        "materials_shared": '["PainRelief ER Clinical Update", "Dosing Conversion Chart"]',
        "samples_distributed": '["PainRelief ER 50mg (30 samples)", "PainRelief ER 100mg (30 samples)"]',
        "sentiment": "Positive",
        "outcomes": "Office confirmed continued high prescribing volume. Dr. Lee unavailable but office manager will relay clinical updates.",
        "follow_up_actions": "Schedule proper meeting with Dr. Lee next month. Track prescription data to confirm continued adoption of ER formulation.",
        "ai_summary": "Sample drop-off at Dr. Amanda Lee's office. High satisfaction with PainRelief ER formulation. Office relationship strong, need to schedule face time with physician.",
    },
    {
        "hcp_name": "Dr. Kevin Patel",
        "interaction_type": "Email",
        "date": "2025-02-11",
        "time": "16:45",
        "attendees": "",
        "topics_discussed": "Email exchange regarding NeuroRx dosing in patients with renal impairment. Dr. Patel requested pharmacokinetic data for CrCl <30 mL/min. Sent renal dosing guide and pivotal trial subgroup analysis.",
        "materials_shared": '["NeuroRx Renal Dosing Guidelines", "PK Study in Renal Impairment"]',
        "samples_distributed": '[]',
        "sentiment": "Neutral",
        "outcomes": "Dr. Patel acknowledged receipt of materials and will review before prescribing in CKD patients. Requested medical affairs contact for complex cases.",
        "follow_up_actions": "Introduce MSL for ongoing renal patient support. Follow up in 2 weeks to see if questions resolved.",
        "ai_summary": "Email correspondence with Dr. Kevin Patel on NeuroRx renal dosing. Provided PK data and dosing guidelines. MSL introduction needed for complex case support.",
    },
    {
        "hcp_name": "Dr. Jennifer Brooks",
        "interaction_type": "Meeting",
        "date": "2025-02-09",
        "time": "11:00",
        "attendees": "Dr. Brooks, Nurse Practitioner - Sandra",
        "topics_discussed": "Detailed discussion on ImmunoPro for autoimmune hepatitis. Dr. Brooks concerned about infection risk in immunocompromised patients. Reviewed SHIELD trial safety data and infection prophylaxis protocols.",
        "materials_shared": '["ImmunoPro SHIELD Trial Safety Report", "Infection Monitoring Protocol", "Risk Mitigation Checklist"]',
        "samples_distributed": '[]',
        "sentiment": "Neutral",
        "outcomes": "Dr. Brooks remains cautious but agreed to consider ImmunoPro for carefully selected patients with baseline infectious disease consultation. Will monitor closely.",
        "follow_up_actions": "Arrange ID specialist peer-to-peer discussion. Provide case management support for first patient. Follow up in 6 weeks.",
        "ai_summary": "Thorough safety discussion with Dr. Jennifer Brooks on ImmunoPro in autoimmune hepatitis. Infection risk concerns addressed with SHIELD data. Collaborative approach with ID consultation agreed upon. Close follow-up needed.",
    },
]


def seed_database():
    """Insert mock interaction data into the database."""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing = db.query(InteractionDB).count()
        if existing > 0:
            response = input(f"\nDatabase already has {existing} interactions. Add more mock data anyway? (y/N): ")
            if response.lower() != 'y':
                print("❌ Seed cancelled.")
                return
        
        print("\n🌱 Seeding database with mock HCP interactions...")
        print("=" * 60)
        
        for idx, interaction_data in enumerate(MOCK_INTERACTIONS, 1):
            interaction = InteractionDB(**interaction_data)
            db.add(interaction)
            print(f"✓ Added: {interaction_data['hcp_name']} - {interaction_data['interaction_type']}")
        
        db.commit()
        
        print("=" * 60)
        print(f"✅ Successfully added {len(MOCK_INTERACTIONS)} mock interactions!")
        print("\n📊 Summary:")
        print(f"   - {sum(1 for i in MOCK_INTERACTIONS if i['sentiment'] == 'Positive')} Positive interactions")
        print(f"   - {sum(1 for i in MOCK_INTERACTIONS if i['sentiment'] == 'Neutral')} Neutral interactions")
        print(f"   - {sum(1 for i in MOCK_INTERACTIONS if i['sentiment'] == 'Negative')} Negative interactions")
        print(f"\n🚀 Total interactions in database: {db.query(InteractionDB).count()}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  HCP-CRM Mock Data Generator")
    print("=" * 60)
    seed_database()
    print("\n✨ You can now test the application with realistic data!")
    print("   Frontend: http://localhost:5173")
    print("   Backend:  http://localhost:8000/api/interactions")
    print("=" * 60 + "\n")

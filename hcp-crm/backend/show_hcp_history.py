"""
Simple script to display HCP interaction history and fix duplicates
"""
from database import SessionLocal, InteractionDB
from datetime import datetime
import json

def display_hcp_history(hcp_name, limit=100):
    """Display all interactions for a specific HCP"""
    db = SessionLocal()
    try:
        interactions = (
            db.query(InteractionDB)
            .filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
            .order_by(InteractionDB.date.desc(), InteractionDB.created_at.desc())
            .limit(limit)
            .all()
        )
        
        if not interactions:
            print(f"❌ No interactions found for '{hcp_name}'")
            return []
        
        print(f"\n{'='*100}")
        print(f"📋 INTERACTION HISTORY: {interactions[0].hcp_name}")
        print(f"{'='*100}")
        print(f"Total Interactions: {len(interactions)}")
        print()
        
        # Check for potential duplicates (same date)
        date_groups = {}
        for interaction in interactions:
            date_key = interaction.date
            if date_key not in date_groups:
                date_groups[date_key] = []
            date_groups[date_key].append(interaction)
        
        # Display all interactions
        for i, interaction in enumerate(interactions, 1):
            # Highlight if this date has duplicates
            duplicate_marker = ""
            if len(date_groups[interaction.date]) > 1:
                duplicate_marker = " ⚠️  DUPLICATE DATE"
            
            print(f"\n{i}. Interaction ID: {interaction.id}{duplicate_marker}")
            print(f"   Date: {interaction.date} {interaction.time or '(no time)'}")
            print(f"   Type: {interaction.interaction_type or 'N/A'}")
            print(f"   Sentiment: {interaction.sentiment or 'N/A'}")
            print(f"   Created: {interaction.created_at}")
            
            if interaction.topics_discussed:
                topics = interaction.topics_discussed[:120]
                if len(interaction.topics_discussed) > 120:
                    topics += "..."
                print(f"   Topics: {topics}")
            
            if interaction.ai_summary:
                summary = interaction.ai_summary[:150]
                if len(interaction.ai_summary) > 150:
                    summary += "..."
                print(f"   📝 Summary: {summary}")
        
        # Report duplicates
        print(f"\n{'='*100}")
        duplicate_dates = {date: ints for date, ints in date_groups.items() if len(ints) > 1}
        if duplicate_dates:
            print(f"\n⚠️  DUPLICATES FOUND:")
            for date, ints in duplicate_dates.items():
                print(f"\n   Date: {date} ({len(ints)} interactions)")
                for interaction in ints:
                    print(f"      - ID {interaction.id}: {interaction.interaction_type}, Created at {interaction.created_at}")
        else:
            print("\n✅ No duplicates found (based on same date)")
        
        print(f"\n{'='*100}\n")
        
        return interactions
        
    finally:
        db.close()


def remove_duplicate(interaction_id):
    """Remove a specific interaction by ID"""
    db = SessionLocal()
    try:
        interaction = db.query(InteractionDB).filter(InteractionDB.id == interaction_id).first()
        if not interaction:
            print(f"❌ Interaction ID {interaction_id} not found")
            return False
        
        print(f"🗑️  Removing Interaction ID {interaction_id}:")
        print(f"   HCP: {interaction.hcp_name}")
        print(f"   Date: {interaction.date}")
        print(f"   Type: {interaction.interaction_type}")
        
        db.delete(interaction)
        db.commit()
        print(f"✅ Successfully removed Interaction ID {interaction_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error removing interaction: {e}")
        db.rollback()
        return False
    finally:
        db.close()


def auto_remove_duplicates(hcp_name):
    """Automatically remove duplicate interactions for an HCP"""
    db = SessionLocal()
    try:
        interactions = (
            db.query(InteractionDB)
            .filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
            .order_by(InteractionDB.date, InteractionDB.created_at)
            .all()
        )
        
        if not interactions:
            print(f"❌ No interactions found for '{hcp_name}'")
            return
        
        # Group by date
        date_groups = {}
        for interaction in interactions:
            if interaction.date not in date_groups:
                date_groups[interaction.date] = []
            date_groups[interaction.date].append(interaction)
        
        # Find and remove duplicates (keep earliest created)
        removed_count = 0
        for date, ints in date_groups.items():
            if len(ints) > 1:
                # Sort by created_at (keep the first one)
                ints.sort(key=lambda x: x.created_at)
                keep = ints[0]
                to_remove = ints[1:]
                
                print(f"\n📅 Date: {date}")
                print(f"   ✅ KEEPING:   ID {keep.id} (Created: {keep.created_at})")
                
                for dup in to_remove:
                    print(f"   ❌ REMOVING:  ID {dup.id} (Created: {dup.created_at})")
                    db.delete(dup)
                    removed_count += 1
        
        if removed_count > 0:
            db.commit()
            print(f"\n✅ Successfully removed {removed_count} duplicate(s)!")
        else:
            print("\n✅ No duplicates found to remove")
        
        return removed_count
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python show_hcp_history.py <hcp_name>             # Show history")
        print("  python show_hcp_history.py <hcp_name> --fix       # Remove duplicates")
        print("  python show_hcp_history.py <hcp_name> --remove <id>  # Remove specific ID")
        sys.exit(1)
    
    hcp_name = sys.argv[1]
    
    if "--fix" in sys.argv:
        print(f"🔧 Auto-fixing duplicates for '{hcp_name}'...\n")
        removed = auto_remove_duplicates(hcp_name)
        print(f"\n📋 Updated history:")
        display_hcp_history(hcp_name)
    elif "--remove" in sys.argv:
        try:
            idx = sys.argv.index("--remove")
            interaction_id = int(sys.argv[idx + 1])
            remove_duplicate(interaction_id)
            print(f"\n📋 Updated history:")
            display_hcp_history(hcp_name)
        except (IndexError, ValueError):
            print("❌ Please provide a valid interaction ID after --remove")
    else:
        display_hcp_history(hcp_name)

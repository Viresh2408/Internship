"""
Duplicate Detection and Removal Utility for HCP-CRM
====================================================
Automatically detects and removes duplicate interaction entries based on:
- Same HCP name
- Same date
- Same interaction type
- Created within a short time window (< 5 minutes apart)

Usage:
    python -m utils.duplicate_detector --check           # Check for duplicates only
    python -m utils.duplicate_detector --remove          # Remove duplicates automatically
    python -m utils.duplicate_detector --hcp "Dr. Name"  # Check specific HCP
"""

import argparse
from datetime import datetime, timedelta
from collections import defaultdict
from database import SessionLocal, InteractionDB
from sqlalchemy import func


def find_duplicates(db_session, hcp_name=None):
    """
    Find duplicate interactions in the database.
    
    Duplicates are defined as interactions with:
    - Same HCP name (case-insensitive)
    - Same date
    - Same interaction type
    - Created within 5 minutes of each other
    
    Args:
        db_session: SQLAlchemy session
        hcp_name: Optional HCP name to filter by
        
    Returns:
        List of duplicate groups, each group is a list of InteractionDB objects
    """
    query = db_session.query(InteractionDB)
    
    if hcp_name:
        query = query.filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
    
    all_interactions = query.order_by(InteractionDB.hcp_name, InteractionDB.date, InteractionDB.created_at).all()
    
    # Group interactions by potential duplicate criteria
    groups = defaultdict(list)
    
    for interaction in all_interactions:
        # Create a key based on HCP name, date, and type
        key = (
            interaction.hcp_name.strip().lower(),
            interaction.date,
            interaction.interaction_type
        )
        groups[key].append(interaction)
    
    # Filter to only groups with potential duplicates
    duplicate_groups = []
    
    for key, interactions in groups.items():
        if len(interactions) > 1:
            # Further filter by creation time (within 5 minutes)
            time_grouped = []
            for interaction in interactions:
                added = False
                for group in time_grouped:
                    # Check if created within 5 minutes of any in the group
                    time_diff = abs((interaction.created_at - group[0].created_at).total_seconds())
                    if time_diff < 300:  # 5 minutes = 300 seconds
                        group.append(interaction)
                        added = True
                        break
                if not added:
                    time_grouped.append([interaction])
            
            # Add groups with more than 1 interaction
            for group in time_grouped:
                if len(group) > 1:
                    duplicate_groups.append(group)
    
    return duplicate_groups


def remove_duplicates(db_session, duplicate_groups, dry_run=False):
    """
    Remove duplicate interactions, keeping the first one in each group.
    
    Args:
        db_session: SQLAlchemy session
        duplicate_groups: List of duplicate groups from find_duplicates()
        dry_run: If True, only show what would be removed
        
    Returns:
        Dictionary with statistics
    """
    stats = {
        'total_duplicates': 0,
        'groups_processed': 0,
        'removed_ids': [],
        'kept_ids': []
    }
    
    for group in duplicate_groups:
        # Sort by created_at to keep the first one
        sorted_group = sorted(group, key=lambda x: x.created_at)
        
        keep = sorted_group[0]
        to_remove = sorted_group[1:]
        
        stats['kept_ids'].append(keep.id)
        stats['groups_processed'] += 1
        
        print(f"\n🔍 Duplicate Group for {keep.hcp_name} on {keep.date}:")
        print(f"   ✅ KEEPING   ID {keep.id:3d} (Created: {keep.created_at})")
        
        for dup in to_remove:
            stats['total_duplicates'] += 1
            stats['removed_ids'].append(dup.id)
            print(f"   ❌ REMOVING  ID {dup.id:3d} (Created: {dup.created_at})")
            
            if not dry_run:
                db_session.delete(dup)
    
    if not dry_run and stats['total_duplicates'] > 0:
        db_session.commit()
        print(f"\n✅ Successfully removed {stats['total_duplicates']} duplicate(s)!")
    elif dry_run and stats['total_duplicates'] > 0:
        print(f"\n⚠️  DRY RUN - Would remove {stats['total_duplicates']} duplicate(s)")
    
    return stats


def display_clean_history(db_session, hcp_name):
    """
    Display a clean, deduplicated interaction history for an HCP.
    
    Args:
        db_session: SQLAlchemy session
        hcp_name: HCP name to search for
    """
    interactions = (
        db_session.query(InteractionDB)
        .filter(InteractionDB.hcp_name.ilike(f"%{hcp_name}%"))
        .order_by(InteractionDB.date.desc(), InteractionDB.time.desc())
        .all()
    )
    
    if not interactions:
        print(f"\n❌ No interactions found for '{hcp_name}'")
        return
    
    print(f"\n{'='*80}")
    print(f"📋 INTERACTION HISTORY: {interactions[0].hcp_name}")
    print(f"{'='*80}")
    print(f"Total Interactions: {len(interactions)}\n")
    
    for i, interaction in enumerate(interactions, 1):
        print(f"{i}. ID: {interaction.id:3d} | {interaction.date} {interaction.time or '':5s} | {interaction.interaction_type or 'N/A':15s}")
        print(f"   Sentiment: {interaction.sentiment or 'N/A':8s}")
        if interaction.topics_discussed:
            topics = interaction.topics_discussed[:100]
            if len(interaction.topics_discussed) > 100:
                topics += "..."
            print(f"   Topics: {topics}")
        if interaction.ai_summary:
            summary = interaction.ai_summary[:150]
            if len(interaction.ai_summary) > 150:
                summary += "..."
            print(f"   Summary: {summary}")
        print()
    
    print(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Detect and remove duplicate HCP interactions"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check for duplicates without removing"
    )
    parser.add_argument(
        "--remove",
        action="store_true",
        help="Remove duplicates automatically"
    )
    parser.add_argument(
        "--hcp",
        type=str,
        help="Filter by HCP name"
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Show clean history after processing"
    )
    
    args = parser.parse_args()
    
    db = SessionLocal()
    
    try:
        print("\n🔍 Scanning for duplicate interactions...")
        duplicate_groups = find_duplicates(db, hcp_name=args.hcp)
        
        if not duplicate_groups:
            print("\n✅ No duplicates found!")
            if args.hcp:
                display_clean_history(db, args.hcp)
            return
        
        print(f"\n⚠️  Found {len(duplicate_groups)} duplicate group(s)")
        
        if args.remove:
            stats = remove_duplicates(db, duplicate_groups, dry_run=False)
        else:
            stats = remove_duplicates(db, duplicate_groups, dry_run=True)
            print("\n💡 Run with --remove to actually delete duplicates")
        
        if args.show and args.hcp:
            display_clean_history(db, args.hcp)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()

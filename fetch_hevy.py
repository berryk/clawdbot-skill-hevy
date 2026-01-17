#!/usr/bin/env python3
"""
Hevy Workout Tracking Skill for Clawdbot

Fetches workout data from Hevy API and stores it locally for analysis and AI integration.
"""

import json
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
import requests
import pandas as pd

# Configuration
DEFAULT_CONFIG_PATH = Path.home() / ".clawdbot" / "config.json"
CONFIG_FILE_PATHS = [
    Path.home() / ".clawdbot" / "hevy.json",
    Path.home() / "clawd" / "config.json",
    Path("config.json"),
]

HEVY_API_BASE = "https://api.hevyapp.com"
HEVY_API_VERSION = "v1"


class HevyClient:
    """Client for Hevy API interactions."""

    def __init__(self, api_key: str):
        """Initialize Hevy API client."""
        self.api_key = api_key
        self.base_url = f"{HEVY_API_BASE}/{HEVY_API_VERSION}"
        self.session = requests.Session()
        self.session.headers.update({"api-key": api_key})

    def get_workouts_count(self) -> int:
        """Get total number of workouts."""
        try:
            response = self.session.get(f"{self.base_url}/workouts/count")
            response.raise_for_status()
            data = response.json()
            return data.get("workout_count", 0)
        except requests.RequestException as e:
            print(f"Error fetching workout count: {e}")
            return 0

    def get_workouts(self, page: int = 1, page_size: int = 10) -> Optional[Dict]:
        """
        Fetch paginated workouts.
        
        Args:
            page: Page number (1-indexed)
            page_size: Items per page (max 10)
        
        Returns:
            Dict with 'workouts', 'page', 'page_count' or None on error
        """
        try:
            params = {"page": page, "pageSize": min(page_size, 10)}
            response = self.session.get(
                f"{self.base_url}/workouts",
                params=params,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching workouts (page {page}): {e}")
            return None

    def get_all_workouts(self, days_back: int = 30) -> List[Dict]:
        """
        Fetch all workouts from the last N days.
        
        Args:
            days_back: Number of days to fetch (default 30)
        
        Returns:
            List of workout dictionaries
        """
        workouts = []
        page = 1
        total_count = self.get_workouts_count()
        
        if total_count == 0:
            print("No workouts found in Hevy.")
            return []

        # Estimate pages needed (page size = 10)
        total_pages = (total_count + 9) // 10
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)

        while page <= total_pages:
            result = self.get_workouts(page=page, page_size=10)
            if not result or "workouts" not in result:
                break

            for workout in result["workouts"]:
                # Parse ISO 8601 timestamp
                start_time_str = workout.get("start_time", "")
                try:
                    start_time = datetime.fromisoformat(start_time_str.replace("Z", "+00:00"))
                    if start_time < cutoff_date:
                        return workouts  # Stop if we've gone past cutoff
                    workouts.append(workout)
                except ValueError:
                    # Skip if date parsing fails
                    workouts.append(workout)

            page += 1

        return workouts

    def get_exercise_templates(self) -> List[Dict]:
        """Fetch all available exercise templates."""
        templates = []
        page = 1

        while True:
            try:
                response = self.session.get(
                    f"{self.base_url}/exercise_templates",
                    params={"page": page, "pageSize": 100},
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                if "exercise_templates" not in data:
                    break

                templates.extend(data["exercise_templates"])
                
                # Check if we've fetched all pages
                if data.get("page", 0) >= data.get("page_count", 0):
                    break
                    
                page += 1
            except requests.RequestException as e:
                print(f"Error fetching exercise templates: {e}")
                break

        return templates


def load_config() -> Dict[str, Any]:
    """Load configuration from file."""
    for config_path in CONFIG_FILE_PATHS:
        if config_path.exists():
            try:
                with open(config_path) as f:
                    config = json.load(f)
                    if "hevy" in config and "api_key" in config["hevy"]:
                        return config
            except json.JSONDecodeError:
                continue

    print("Error: No valid Hevy configuration found.")
    print(f"Create {CONFIG_FILE_PATHS[0]} or use --api-key flag")
    sys.exit(1)


def ensure_data_dir(data_dir: Path) -> Path:
    """Ensure data directory exists."""
    data_dir = Path(data_dir).expanduser()
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def calculate_volume(sets: List[Dict]) -> float:
    """
    Calculate total volume (weight × reps × sets).
    
    Args:
        sets: List of set dictionaries
    
    Returns:
        Total volume in kg
    """
    total = 0.0
    for set_data in sets:
        weight = set_data.get("weight_kg")
        reps = set_data.get("reps")
        if weight and reps:
            total += weight * reps
    return total


def extract_muscle_groups(exercises: List[Dict], templates_map: Dict[str, Dict]) -> set:
    """Extract muscle groups from exercises."""
    muscle_groups = set()
    for exercise in exercises:
        template_id = exercise.get("exercise_template_id")
        if template_id and template_id in templates_map:
            template = templates_map[template_id]
            muscle_group = template.get("primary_muscle_group")
            if muscle_group:
                muscle_groups.add(muscle_group)
    return muscle_groups


def process_workouts(
    workouts: List[Dict],
    templates: List[Dict]
) -> tuple[pd.DataFrame, Dict[str, Any], List[Dict]]:
    """
    Process raw workouts into structured data.
    
    Returns:
        - DataFrame for CSV storage
        - Summary dict for JSON
        - List of PRs
    """
    # Build template lookup
    templates_map = {t.get("id"): t for t in templates}

    rows = []
    prs = []
    exercise_stats = {}

    for workout in workouts:
        workout_id = workout.get("id")
        title = workout.get("title", "Untitled")
        description = workout.get("description", "")
        start_time_str = workout.get("start_time", "")
        end_time_str = workout.get("end_time", "")

        # Parse timestamps
        try:
            start_time = datetime.fromisoformat(start_time_str.replace("Z", "+00:00"))
            end_time = datetime.fromisoformat(end_time_str.replace("Z", "+00:00"))
            date = start_time.date()
            duration_seconds = int((end_time - start_time).total_seconds())
            duration_minutes = duration_seconds / 60
        except (ValueError, TypeError):
            continue

        exercises = workout.get("exercises", [])
        muscle_groups = extract_muscle_groups(exercises, templates_map)

        # Calculate workout stats
        total_volume = 0.0
        total_sets = 0
        total_reps = 0

        for exercise in exercises:
            exercise_title = exercise.get("title", "Unknown")
            exercise_id = exercise.get("exercise_template_id")
            sets = exercise.get("sets", [])

            volume = calculate_volume(sets)
            total_volume += volume

            for set_data in sets:
                total_sets += 1
                reps = set_data.get("reps", 0)
                weight = set_data.get("weight_kg")
                total_reps += reps

                # Track personal records (max weight per exercise)
                key = f"{exercise_title}_{exercise_id}"
                if key not in exercise_stats:
                    exercise_stats[key] = {
                        "exercise": exercise_title,
                        "max_weight": weight or 0,
                        "last_date": date,
                    }
                elif weight and weight > exercise_stats[key]["max_weight"]:
                    # New PR
                    old_max = exercise_stats[key]["max_weight"]
                    exercise_stats[key]["max_weight"] = weight
                    exercise_stats[key]["last_date"] = date
                    prs.append({
                        "date": date.isoformat(),
                        "exercise": exercise_title,
                        "weight_kg": weight,
                        "previous_max_kg": old_max,
                    })

        # Add row to CSV
        rows.append({
            "date": date.isoformat(),
            "workout_id": workout_id,
            "title": title,
            "description": description,
            "duration_minutes": round(duration_minutes, 1),
            "total_volume_kg": round(total_volume, 1),
            "total_sets": total_sets,
            "total_reps": total_reps,
            "muscle_groups": ", ".join(sorted(muscle_groups)),
            "exercise_count": len(exercises),
            "start_time": start_time_str,
            "end_time": end_time_str,
        })

    df = pd.DataFrame(rows)
    
    # Summarize latest workout
    latest = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "workouts_fetched": len(workouts),
        "total_volume": round(float(df["total_volume_kg"].sum()), 1) if len(df) > 0 else 0,
    }

    if len(df) > 0:
        latest_workout = df.iloc[0]
        latest.update({
            "latest_workout_date": latest_workout["date"],
            "latest_workout_title": latest_workout["title"],
        })

    return df, latest, prs


def save_csv(df: pd.DataFrame, filepath: Path) -> None:
    """Save workouts to CSV, avoiding duplicates."""
    if filepath.exists():
        existing = pd.read_csv(filepath)
        # Merge on workout_id, keeping existing data (no duplicates)
        df = pd.concat([existing, df]).drop_duplicates(
            subset=["workout_id"], keep="first"
        )
        # Sort by date descending
        df = df.sort_values("date", ascending=False)

    df.to_csv(filepath, index=False)


def generate_summary(
    df: pd.DataFrame,
    prs: List[Dict],
    data_dir: Path
) -> str:
    """Generate summary markdown from workout data."""
    summary = "# Hevy Workout Summary\n\n"
    summary += f"**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n"

    if len(df) == 0:
        summary += "No workout data available.\n"
        return summary

    # Latest workout
    latest = df.iloc[0]
    summary += "## 📊 Latest Workout\n\n"
    summary += f"**Date:** {latest['date']}\n"
    summary += f"**Title:** {latest['title']}\n"
    summary += f"**Duration:** {latest['duration_minutes']} minutes\n"
    summary += f"**Volume:** {latest['total_volume_kg']} kg\n"
    summary += f"**Sets:** {latest['total_sets']}\n"
    summary += f"**Exercises:** {latest['exercise_count']}\n"
    if latest['muscle_groups']:
        summary += f"**Muscle Groups:** {latest['muscle_groups']}\n"
    summary += "\n"

    # Weekly stats
    df["date"] = pd.to_datetime(df["date"])
    this_week = df[df["date"] >= (datetime.utcnow() - timedelta(days=7))]

    summary += "## 📈 This Week\n\n"
    summary += f"**Workouts:** {len(this_week)}\n"
    summary += f"**Total Volume:** {round(this_week['total_volume_kg'].sum(), 1)} kg\n"
    summary += f"**Total Duration:** {int(this_week['duration_minutes'].sum())} minutes\n"
    summary += f"**Total Sets:** {int(this_week['total_sets'].sum())}\n"

    # Muscle groups this week
    all_muscle_groups = set()
    for groups in this_week["muscle_groups"].dropna():
        all_muscle_groups.update(g.strip() for g in groups.split(","))
    if all_muscle_groups:
        summary += f"**Muscle Groups Hit:** {', '.join(sorted(all_muscle_groups))}\n"
    summary += "\n"

    # Recent PRs
    if prs:
        summary += "## 🏆 Recent Personal Records\n\n"
        for pr in prs[-5:]:  # Last 5 PRs
            summary += f"- **{pr['exercise']}**: {pr['weight_kg']} kg "
            summary += f"(was {pr['previous_max_kg']} kg) - {pr['date']}\n"
        summary += "\n"

    # All-time stats
    summary += "## 📊 All-Time Stats\n\n"
    summary += f"**Total Workouts:** {len(df)}\n"
    summary += f"**Total Volume:** {round(df['total_volume_kg'].sum(), 1)} kg\n"
    summary += f"**Total Duration:** {int(df['duration_minutes'].sum())} hours "
    summary += f"({int(df['duration_minutes'].sum() / 60)}h)\n"
    summary += f"**Avg Volume per Workout:** {round(df['total_volume_kg'].mean(), 1)} kg\n"
    summary += f"**Avg Duration per Workout:** {round(df['duration_minutes'].mean(), 1)} minutes\n"

    return summary


def fetch_and_sync(
    config: Dict[str, Any],
    days_back: int = 30,
    verbose: bool = False
) -> bool:
    """Main fetch and sync function."""
    api_key = config.get("hevy", {}).get("api_key")
    if not api_key:
        print("Error: No Hevy API key configured")
        return False

    data_dir = ensure_data_dir(config.get("data_dir", "~/clawd/fitness"))

    if verbose:
        print(f"📍 Data directory: {data_dir}")
        print(f"🔑 Fetching from Hevy API...")

    # Initialize client and fetch data
    client = HevyClient(api_key)
    workouts = client.get_all_workouts(days_back=days_back)
    templates = client.get_exercise_templates()

    if not workouts:
        print("⚠️  No workouts fetched")
        return False

    if verbose:
        print(f"✅ Fetched {len(workouts)} workouts")
        print(f"✅ Fetched {len(templates)} exercise templates")

    # Process workouts
    df, latest_summary, prs = process_workouts(workouts, templates)

    # Save CSV
    csv_path = data_dir / "hevy_workouts.csv"
    save_csv(df, csv_path)
    if verbose:
        print(f"💾 Saved CSV: {csv_path}")

    # Save latest pull JSON
    json_path = data_dir / "hevy_last_pull.json"
    with open(json_path, "w") as f:
        json.dump(latest_summary, f, indent=2)
    if verbose:
        print(f"💾 Saved JSON cache: {json_path}")

    # Generate summary
    summary_md = generate_summary(df, prs, data_dir)
    summary_path = data_dir / "hevy_summary.md"
    with open(summary_path, "w") as f:
        f.write(summary_md)
    if verbose:
        print(f"💾 Saved summary: {summary_path}")

    print(f"✨ Sync complete! ({len(workouts)} workouts)")
    return True


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Hevy Workout Tracking Skill for Clawdbot"
    )
    parser.add_argument(
        "--days-back",
        type=int,
        default=30,
        help="Number of days back to fetch (default: 30)",
    )
    parser.add_argument(
        "--api-key",
        help="Hevy API key (or set in config.json)",
    )
    parser.add_argument(
        "--config",
        help="Path to config file",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Test API connection without saving data",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()

    # Load config
    config = load_config()
    if args.api_key:
        config["hevy"]["api_key"] = args.api_key

    if args.test:
        # Test connection
        api_key = config.get("hevy", {}).get("api_key")
        if not api_key:
            print("Error: No API key provided")
            sys.exit(1)

        client = HevyClient(api_key)
        count = client.get_workouts_count()
        if count >= 0:
            print(f"✅ Connection successful! Found {count} workouts")
            sys.exit(0)
        else:
            print("❌ Connection failed")
            sys.exit(1)

    # Fetch and sync
    success = fetch_and_sync(config, days_back=args.days_back, verbose=args.verbose)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

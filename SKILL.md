---
name: hevy
description: Track Hevy workout data with automated syncs and AI-powered fitness insights. Fetches exercise, volume, and personal records from Hevy Pro API.
homepage: https://github.com/berryk/clawdbot-skill-hevy
metadata: {"clawdbot":{"emoji":"💪","requires":{"bins":["python3"],"packages":["requests","pandas"]}}}
---

# Hevy Workout Tracking

Integrate Hevy workout data into Clawdbot for AI-powered fitness insights and performance tracking.

## Overview

This skill automatically syncs workout data from Hevy multiple times daily and stores it in CSV format for historical tracking and analysis.

**Data Tracked:**
- Workout title, duration, description
- Total volume (weight × reps)
- Exercise breakdown and muscle groups
- Sets, reps, and weight per exercise
- Personal records (PRs)
- Set types (normal, warmup, failure, dropset)

## Setup

### 1. Get Your Hevy API Key

Hevy API is only available to **Hevy Pro** users.

1. Go to [Hevy Settings → Developer](https://hevy.com/settings?developer)
2. Copy your API key (it's a UUID)
3. Keep it safe - store in `config.json`

### 2. Install Dependencies

```bash
cd ~/.npm-global/lib/node_modules/clawdbot/skills/hevy
pip3 install -r requirements.txt
```

### 3. Configure API Key

Create `config.json` in the skill directory:

```json
{
  "hevy": {
    "api_key": "your-hevy-api-key-uuid-here"
  },
  "data_dir": "~/clawd/fitness",
  "timezone": "Europe/London"
}
```

Or copy from example:
```bash
cp config.example.json config.json
# Edit config.json and paste your API key
```

### 4. Test Connection

```bash
python3 fetch_hevy.py --test
```

Expected output:
```
✅ Connection successful! Found 42 workouts
```

### 5. Set Up Scheduled Syncs

Add cron jobs via Clawdbot gateway:

```javascript
{
  "jobs": [
    {
      "id": "hevy-morning",
      "name": "Hevy Morning Sync",
      "schedule": "30 6 * * *",
      "action": {
        "type": "exec",
        "command": "python3",
        "args": [
          "~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py"
        ]
      },
      "enabled": true
    },
    {
      "id": "hevy-noon",
      "name": "Hevy Noon Sync",
      "schedule": "0 12 * * *",
      "action": {
        "type": "exec",
        "command": "python3",
        "args": [
          "~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py"
        ]
      },
      "enabled": true
    },
    {
      "id": "hevy-evening",
      "name": "Hevy Evening Sync",
      "schedule": "0 21 * * *",
      "action": {
        "type": "exec",
        "command": "python3",
        "args": [
          "~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py"
        ]
      },
      "enabled": true
    }
  ]
}
```

**Recommended Schedule (UK Time):**
- 6:30 AM - Morning sync (fetch overnight/yesterday data)
- 12:00 PM - Midday check (morning workout data)
- 9:00 PM - Evening sync (full day data)

## Usage

### Natural Language Queries

Ask questions about your workouts:

**Daily Stats:**
```
"What did I work out today?"
"Show me my workout from yesterday"
"How much volume did I do this week?"
```

**Performance Tracking:**
```
"What's my personal record for bench press?"
"How many sets did I do last week?"
"Show me my workout history for squats"
```

**Trends & Analysis:**
```
"What muscle groups have I been hitting?"
"Analyze my workout frequency this month"
"Compare my volume trends week-over-week"
```

**Goal Tracking:**
```
"Am I hitting my 3 workouts per week goal?"
"How has my total volume changed?"
"Show me my strength progression"
```

### Manual Commands

**Fetch latest data:**
```bash
exec python3 ~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py
```

**Fetch last 60 days:**
```bash
exec python3 ~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py --days-back 60
```

**Test connection:**
```bash
exec python3 ~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py --test
```

**View summary:**
```bash
read ~/clawd/fitness/hevy_summary.md
```

## Data Files

All data stored in `~/clawd/fitness/`:

### hevy_workouts.csv - Historical Workout Data

Append-only CSV with complete workout history:

```csv
date,workout_id,title,description,duration_minutes,total_volume_kg,total_sets,total_reps,muscle_groups,exercise_count,start_time,end_time
2026-01-15,abc123,Leg Day,Heavy quads focus,45,8500.0,12,50,quadriceps;hamstrings;glutes,4,2026-01-15T18:00:00Z,2026-01-15T18:45:00Z
2026-01-14,def456,Upper Body,Chest and back,60,6200.5,15,65,chest;back;shoulders,5,2026-01-14T10:30:00Z,2026-01-14T11:30:00Z
```

### hevy_last_pull.json - Latest Sync Cache

Latest sync metadata and summary:

```json
{
  "timestamp": "2026-01-15T21:00:00Z",
  "workouts_fetched": 5,
  "total_volume": 35850.5,
  "latest_workout_date": "2026-01-15",
  "latest_workout_title": "Leg Day"
}
```

### hevy_summary.md - Auto-Generated Summary

Human-readable workout summary with insights:

```markdown
# Hevy Workout Summary

Generated: 2026-01-15 21:00:00 UTC

## 📊 Latest Workout

**Date:** 2026-01-15
**Title:** Leg Day
**Duration:** 45 minutes
**Volume:** 8500 kg
**Sets:** 12
**Exercises:** 4
**Muscle Groups:** glutes, hamstrings, quadriceps

## 📈 This Week

**Workouts:** 3
**Total Volume:** 21500 kg
**Total Duration:** 165 minutes
**Total Sets:** 37
**Muscle Groups Hit:** back, biceps, chest, glutes, hamstrings, quadriceps, shoulders, triceps

## 🏆 Recent Personal Records

- **Bench Press (Barbell)**: 120 kg (was 115 kg) - 2026-01-14
- **Squat (Barbell)**: 150 kg (was 145 kg) - 2026-01-12
- **Deadlift (Barbell)**: 180 kg (was 175 kg) - 2026-01-10

## 📊 All-Time Stats

**Total Workouts:** 42
**Total Volume:** 156,000 kg
**Total Duration:** 2600 minutes (43h)
**Avg Volume per Workout:** 3,714 kg
**Avg Duration per Workout:** 62 minutes
```

## Examples

### Example: Latest Workout Query

User asks: *"What was my workout today?"*

Assistant reads `hevy_last_pull.json` and `hevy_summary.md`:

```
💪 Latest Workout

**Leg Day** - January 15, 2026
⏱️ 45 minutes | 📊 8,500 kg total volume | 12 sets

Exercises (4):
- Barbell Squat: 150kg × 5 reps, 140kg × 8 reps, 130kg × 10 reps
- Leg Press: 220kg × 12 reps × 4 sets
- Leg Curl: 70kg × 12 reps × 3 sets
- Calf Raises: 100kg × 15 reps × 2 sets

🎯 Muscle Groups: Quadriceps, Hamstrings, Glutes, Calves
🏆 New PR: Squat 150kg (previous: 145kg)

Great session! You hit your target volume and got a new squat PR!
```

### Example: Weekly Summary

User asks: *"How did my training go this week?"*

Assistant analyzes CSV data:

```
📊 Weekly Training Summary (Jan 8-15, 2026)

📈 **Volume:** 21,500 kg total
  - Monday: 6,200 kg (upper body)
  - Tuesday: REST
  - Wednesday: 5,100 kg (legs)
  - Thursday: 4,600 kg (back & biceps)
  - Friday: 5,600 kg (chest & triceps)
  - Weekend: REST

💪 **Muscle Groups Targeted:**
  - Chest: 2 workouts
  - Back: 2 workouts
  - Legs: 1 workout
  - Shoulders: 3 workouts
  - Arms: 2 workouts

⏱️ **Average Session:** 62 minutes
🎯 **Total Sessions:** 4 workouts

🏆 **PRs This Week:**
  - Bench Press: 120kg (↑ 5kg)
  - Squat: 150kg (↑ 5kg)

Excellent consistency! You're hitting good volume and setting new records.
```

## Troubleshooting

### Authentication Issues

**Error: "401 Unauthorized"**
- Check API key is correct (from https://hevy.com/settings?developer)
- Verify you have Hevy Pro subscription
- API is only available to Pro users

**Error: "Invalid API key format"**
- API key should be a UUID (with hyphens, e.g., `550e8400-e29b-41d4-a716-446655440000`)
- Get it from settings: https://hevy.com/settings?developer

### Missing Data

If recent workouts aren't syncing:
1. Verify workouts exist in Hevy app
2. Ensure workout has start/end times
3. Check that exercises are saved with sets
4. Test connection: `python3 fetch_hevy.py --test`

### CSV Issues

If CSV appears corrupted:
1. Backup existing file: `cp hevy_workouts.csv hevy_workouts.csv.bak`
2. Re-fetch with backfill: `python3 fetch_hevy.py --days-back 90`

## Advanced Usage

### Backfill Historical Data

Fetch last 90 days of workouts:
```bash
python3 fetch_hevy.py --days-back 90
```

### Custom Analysis

Use pandas to analyze workout data:
```python
import pandas as pd

df = pd.read_csv('~/clawd/fitness/hevy_workouts.csv')
df['date'] = pd.to_datetime(df['date'])

# Weekly volume trend
weekly = df.groupby(df['date'].dt.isocalendar().week)['total_volume_kg'].sum()
print("Weekly Volume:", weekly)

# Most frequent muscle groups
muscle_counts = {}
for groups in df['muscle_groups'].dropna():
    for group in groups.split(', '):
        muscle_counts[group] = muscle_counts.get(group, 0) + 1
print("Top Muscle Groups:", sorted(muscle_counts.items(), key=lambda x: x[1], reverse=True))
```

### Integrate with Memory

Store fitness goals and insights:

```bash
# Add fitness goals to memory
echo "## Fitness Goals 2026
- Get 5 bench press PR
- Hit 3 workouts per week minimum
- Current PRs: Bench 120kg, Squat 150kg, Deadlift 180kg
" >> ~/clawd/memory/fitness.md
```

Then ask Claude about your goals:
```
memory_search("fitness goals")
```

## Privacy & Security

- **Local Storage:** All data stored locally in `~/clawd/fitness/`
- **No Cloud Sync:** Data never sent to external services (except Hevy API)
- **Secure Credentials:** Keep `config.json` safe; it's in `.gitignore`
- **Data Retention:** You control all data; delete anytime

## Maintenance

### Update Skill

```bash
cd ~/Github/clawdbot-skill-hevy
git pull origin main
pip3 install -r requirements.txt --upgrade
```

### Clear Cache

```bash
rm ~/clawd/fitness/hevy_last_pull.json
```

### Reset Data

⚠️ **Warning:** This deletes all historical workout data.

```bash
rm ~/clawd/fitness/hevy_workouts.csv
```

## Integration Examples

### With Telegram

Send daily workout summary to Telegram:

```bash
SUMMARY=$(cat ~/clawd/fitness/hevy_summary.md)
clawdbot notify telegram "fitness" "$SUMMARY"
```

### With Email

```bash
python3 -c "
import smtplib
with open('~/clawd/fitness/hevy_summary.md') as f:
    # Send via email
"
```

### With Discord Webhook

```bash
curl -X POST $DISCORD_WEBHOOK \
  -H 'Content-Type: application/json' \
  -d '{
    "content": "📊 Workout Update",
    "file": "@hevy_summary.md"
  }'
```

## API Reference

### Hevy API Endpoints Used

- `GET /v1/workouts` - Fetch paginated workouts
- `GET /v1/workouts/count` - Get total workout count
- `GET /v1/exercise_templates` - Fetch available exercises

### fetch_hevy.py Options

```bash
python3 fetch_hevy.py [OPTIONS]

Options:
  --days-back N       Fetch last N days (default: 30)
  --api-key KEY       Override API key from config
  --config FILE       Use alternate config file
  --test              Test connection without saving
  -v, --verbose       Verbose logging output
  -h, --help          Show this help message
```

## Support

- **GitHub:** https://github.com/berryk/clawdbot-skill-hevy
- **Issues:** https://github.com/berryk/clawdbot-skill-hevy/issues
- **Hevy Support:** https://support.hevyapp.com/

---

**Skill Version:** 1.0.0  
**Author:** Keith Berry (@berryk)  
**License:** MIT  
**Requires:** Hevy Pro subscription (for API access)

# Hevy Workout Tracking Skill for Clawdbot

Track your Hevy workout data with AI-powered insights and trend analysis via Clawdbot.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- 📊 **Automated Data Collection** - Pull workouts from Hevy multiple times daily
- 📈 **Historical Tracking** - Store all workouts in CSV for long-term analysis
- 🤖 **AI Insights** - Natural language queries about your fitness performance
- 🏆 **Personal Records** - Track PRs automatically
- ⏰ **Scheduled Updates** - Automatic pulls at 6:30 AM, 12:00 PM, and 9:00 PM
- 📲 **On-Demand Sync** - Manual sync anytime via Clawdbot command
- 💪 **Exercise Tracking** - Full breakdown of sets, reps, weight per exercise
- 🎯 **Muscle Group Analysis** - See which muscle groups you're targeting

## Data Tracked

- **Workouts:** Title, description, duration
- **Volume:** Total weight × reps per workout
- **Exercises:** Sets, reps, weight, distance, duration per exercise
- **Performance:** Set types (normal/warmup/dropset/failure), RPE
- **Personal Records:** Automatic PR detection by exercise
- **Muscle Groups:** Targeted muscle groups per workout

## Requirements

- [Clawdbot](https://github.com/Anthropic/clawdbot) installed
- **Hevy Pro** subscription (API only available to Pro users)
- Python 3.8+
- `requests` and `pandas` libraries

## Quick Start

### 1. Get Your API Key

Hevy API is **only available to Hevy Pro users**.

1. Go to [Hevy Settings → Developer](https://hevy.com/settings?developer)
2. Copy your API key
3. Keep it safe

### 2. Install Skill

```bash
cd ~/.npm-global/lib/node_modules/clawdbot/skills
git clone https://github.com/berryk/clawdbot-skill-hevy.git hevy
cd hevy
```

### 3. Install Dependencies

```bash
pip3 install -r requirements.txt
```

### 4. Configure API Key

```bash
cp config.example.json config.json
# Edit config.json and add your API key
```

### 5. Test Connection

```bash
python3 fetch_hevy.py --test
```

### 6. Set Up Scheduled Syncs

Configure cron jobs in Clawdbot to sync at:
- 6:30 AM
- 12:00 PM
- 9:00 PM

(See `SKILL.md` for detailed cron setup)

## Usage

### Ask Questions About Your Workouts

```
"What did I work out today?"
"Show me my bench press PRs"
"How much volume did I do this week?"
"What muscle groups hit this month?"
"Compare my strength trends"
```

### Manual Commands

```bash
# Fetch latest workouts
exec python3 ~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py

# Test connection
exec python3 ~/.npm-global/lib/node_modules/clawdbot/skills/hevy/fetch_hevy.py --test

# View summary
read ~/clawd/fitness/hevy_summary.md
```

## Configuration

### config.json

```json
{
  "hevy": {
    "api_key": "your-hevy-api-key-uuid-here"
  },
  "data_dir": "~/clawd/fitness",
  "timezone": "Europe/London"
}
```

**Important:** Add `config.json` to `.gitignore` (already configured)

### Data Directory

By default, workouts are stored in `~/clawd/fitness/`:
- `hevy_workouts.csv` - All workout history
- `hevy_last_pull.json` - Latest sync metadata
- `hevy_summary.md` - Auto-generated summary

You can customize this in `config.json` with the `data_dir` option.

## API Documentation

The skill uses the [Hevy API v1](https://hevy.com/settings?developer):

### Endpoints

- `GET /v1/workouts` - Fetch paginated workouts (max 10 per page)
- `GET /v1/workouts/count` - Get total workout count
- `GET /v1/exercise_templates` - Fetch exercise library

### Rate Limits

- Hevy API has reasonable rate limits for Pro users
- The skill respects pagination and fetches efficiently
- Avoid running sync more than 4-5 times per day

## Data Format

### CSV Schema (hevy_workouts.csv)

| Column | Type | Description |
|--------|------|-------------|
| date | ISO 8601 | Workout date |
| workout_id | UUID | Unique workout ID |
| title | string | Workout title |
| description | string | Workout notes |
| duration_minutes | float | Total workout time |
| total_volume_kg | float | Total weight × reps |
| total_sets | int | Total sets performed |
| total_reps | int | Total reps performed |
| muscle_groups | string | Comma-separated muscle groups |
| exercise_count | int | Number of exercises |
| start_time | ISO 8601 | Workout start timestamp |
| end_time | ISO 8601 | Workout end timestamp |

### JSON Cache (hevy_last_pull.json)

```json
{
  "timestamp": "2026-01-15T21:00:00Z",
  "workouts_fetched": 5,
  "total_volume": 35850.5,
  "latest_workout_date": "2026-01-15",
  "latest_workout_title": "Leg Day"
}
```

## Examples

### Example 1: Today's Workout

**User:** "What did I work out today?"

**Assistant:** 
```
💪 Today's Workout - January 15, 2026

Leg Day
⏱️ 45 minutes | 📊 8,500 kg total volume

Exercises:
- Barbell Squat: 3 sets (150kg × 5, 140kg × 8, 130kg × 10)
- Leg Press: 4 sets × 220kg × 12 reps
- Leg Curl: 3 sets × 70kg × 12 reps
- Calf Raises: 2 sets × 100kg × 15 reps

🎯 Muscle Groups: Quadriceps, Hamstrings, Glutes
🏆 New PR: Squat 150kg (↑ 5kg from previous)
```

### Example 2: Weekly Summary

**User:** "How's my training going this week?"

**Assistant:**
```
📊 Weekly Summary (Jan 8-15)

✅ 4 workouts completed
📈 21,500 kg total volume
⏱️ 248 minutes total training time

💪 Muscle Groups Hit:
- Chest: 2 workouts
- Back: 2 workouts
- Legs: 1 workout
- Shoulders: 3 workouts

🏆 PRs This Week:
- Bench Press: 120kg (↑ 5kg)
- Squat: 150kg (↑ 5kg)
- Deadlift: 180kg (↑ 5kg)

Great week! You're hitting volume targets and setting PRs.
```

### Example 3: PR Analysis

**User:** "Show me my progress on bench press"

**Assistant:**
```
🏋️ Bench Press Progress

📊 PR History:
- Jan 15: 120kg (recent)
- Jan 8: 115kg
- Dec 25: 110kg
- Dec 1: 105kg

📈 Trend: +15kg in 6 weeks (consistent progress!)

Recent Sessions:
- Jan 14: 120kg × 5 reps (new PR)
- Jan 7: 115kg × 8 reps
- Dec 31: 110kg × 10 reps

Recommendation: You're making great progress! Keep the momentum going.
```

## Troubleshooting

### Connection Issues

**"401 Unauthorized"**
- Verify API key is correct (from https://hevy.com/settings?developer)
- Check that you have Hevy Pro subscription
- API is only available to Pro users, not free tier

**"Connection refused"**
- Check internet connectivity
- Verify Hevy API is accessible: `curl https://api.hevyapp.com/v1/workouts/count`

### Missing Workouts

**No data after sync**
1. Verify workouts exist in Hevy app
2. Ensure each workout has start/end times
3. Check that exercises are saved
4. Run with verbose flag: `python3 fetch_hevy.py -v`

**Incomplete exercise data**
- Make sure exercises have sets recorded
- Verify sets contain reps and/or weight data
- Check set type is one of: normal, warmup, failure, dropset

### File Issues

**CSV appears corrupted**
```bash
# Backup and reset
cp hevy_workouts.csv hevy_workouts.csv.bak
rm hevy_workouts.csv
python3 fetch_hevy.py --days-back 90
```

## Development

### File Structure

```
clawdbot-skill-hevy/
├── fetch_hevy.py          # Main script
├── config.example.json    # Config template
├── requirements.txt       # Python dependencies
├── SKILL.md              # Clawdbot manifest
├── README.md             # This file
├── LICENSE               # MIT license
└── .gitignore            # Git ignore rules
```

### Code Quality

```bash
# Format code
black fetch_hevy.py

# Check types
mypy fetch_hevy.py

# Run linter
flake8 fetch_hevy.py
```

### Adding New Features

Ideas for future enhancements:
- [ ] Body weight tracking integration
- [ ] Macro/nutrition data tracking
- [ ] Rest period analysis
- [ ] RPE trend analysis
- [ ] Workout intensity scores
- [ ] Custom exercise notes integration
- [ ] Strength curve analysis

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Support

- **GitHub Issues:** [Report bugs](https://github.com/berryk/clawdbot-skill-hevy/issues)
- **Discussions:** [Ask questions](https://github.com/berryk/clawdbot-skill-hevy/discussions)
- **Hevy Support:** [Hevy Help](https://support.hevyapp.com/)

## Changelog

### 1.0.0 (2026-01-15)
- Initial release
- Workout sync from Hevy API
- CSV historical storage
- Automatic PR detection
- AI-powered summaries
- Scheduled sync support

## Acknowledgments

- Built for [Clawdbot](https://github.com/Anthropic/clawdbot)
- Data from [Hevy](https://hevyapp.com)
- Inspired by [clawdbot-skill-garmin](https://github.com/berryk/clawdbot-skill-garmin)

---

**Version:** 1.0.0  
**Author:** Keith Berry  
**Status:** Active Development

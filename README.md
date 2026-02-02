# dev-diary

Turn your git commits into a daily build log + social content.

Inspired by the #buildinpublic movement - automatically generate changelogs, developer journals, and social posts from your git history.

## Features

- **Changelog** - Clean, categorized changelog from commits
- **Build Log** - Personal developer diary style summary
- **Tweet** - Single tweet about your progress
- **Thread** - Twitter thread for deeper dives
- **LinkedIn** - Professional post format

Uses AI (Claude or GPT) for intelligent summaries, with a fallback template system.

## Installation

```bash
# Clone
git clone https://github.com/DataHarbinger456/2026-02-02-dev-diary.git
cd 2026-02-02-dev-diary

# Install dependencies
pip install -r requirements.txt

# Set up API key (optional - works without AI too)
export ANTHROPIC_API_KEY="sk-ant-..."
# or
export OPENAI_API_KEY="sk-..."
```

## Usage

```bash
# Today's changelog (default)
python dev_diary.py

# Different formats
python dev_diary.py -f tweet       # Single tweet
python dev_diary.py -f thread      # Twitter thread
python dev_diary.py -f buildlog    # Developer diary
python dev_diary.py -f linkedin    # LinkedIn post

# Different time ranges
python dev_diary.py --since yesterday
python dev_diary.py --since week
python dev_diary.py --since "2026-01-15"

# Specific repo
python dev_diary.py -r /path/to/repo

# Raw data as JSON
python dev_diary.py --json

# Without AI (uses templates)
python dev_diary.py --no-ai
```

## Examples

### Tweet Output

```
🛠️ Shipped 12 commits today on dev-diary - a CLI that turns git history into social content. #buildinpublic #devlife
```

### Build Log Output

```markdown
# Build Log - 2026-02-02

Started the day by fixing that annoying pagination bug that's been haunting me.
Then dove into the new export feature - users can now export their data as CSV.
Wrapped up with some refactoring on the API layer.

Solid progress. Tomorrow: tackle the notification system.
```

### Thread Output

```
1/ 🧵 Today's build log #buildinpublic

2/ Shipped 12 commits touching 8 files. Big focus on the export system.

3/ Key wins:
• CSV export now works
• Fixed pagination edge case
• Cleaned up API responses

4/ Keep building. Keep shipping. 🚀
```

## Options

| Flag | Description |
|------|-------------|
| `-f, --format` | Output format: changelog, buildlog, tweet, thread, linkedin |
| `-s, --since` | Time period: today, yesterday, week, or date string |
| `-r, --repo` | Path to git repository |
| `--json` | Output raw commit data as JSON |
| `--no-ai` | Skip AI, use template-based output |

## Workflow Ideas

### Daily Build Log

```bash
# Add to your evening routine
alias buildlog='python ~/dev-diary/dev_diary.py -f buildlog'
```

### Auto-tweet Progress

```bash
# Pipe to clipboard
python dev_diary.py -f tweet | pbcopy
```

### Weekly Changelog

```bash
python dev_diary.py --since week -f changelog > CHANGELOG.md
```

## Built With

- Python 3.10+
- Anthropic Claude / OpenAI GPT (optional)
- Git

## License

MIT

---

Built with AI. Part of the Daily AI App challenge.

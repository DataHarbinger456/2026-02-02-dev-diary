#!/usr/bin/env python3
"""
dev-diary: Turn your git commits into a daily build log + social content

Inspired by the "build in public" movement - automatically generate
changelogs, build logs, and social posts from your git history.
"""

import argparse
import subprocess
import os
import json
from datetime import datetime, timedelta
from typing import Optional
import sys

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


def get_git_commits(since: str = "today", repo_path: str = ".") -> list[dict]:
    """Get git commits since a specific time."""

    # Convert 'today' to actual date
    if since == "today":
        since_date = datetime.now().strftime("%Y-%m-%d 00:00:00")
    elif since == "yesterday":
        since_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d 00:00:00")
    elif since == "week":
        since_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d 00:00:00")
    else:
        since_date = since

    # Get commits with details
    cmd = [
        "git", "-C", repo_path, "log",
        f"--since={since_date}",
        "--pretty=format:%H|%s|%an|%ai",
        "--no-merges"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        commits = []

        for line in result.stdout.strip().split("\n"):
            if line:
                parts = line.split("|")
                if len(parts) >= 4:
                    commits.append({
                        "hash": parts[0][:8],
                        "message": parts[1],
                        "author": parts[2],
                        "date": parts[3]
                    })

        return commits
    except subprocess.CalledProcessError:
        return []


def get_files_changed(since: str = "today", repo_path: str = ".") -> list[str]:
    """Get files changed since a specific time."""

    if since == "today":
        since_date = datetime.now().strftime("%Y-%m-%d 00:00:00")
    elif since == "yesterday":
        since_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d 00:00:00")
    elif since == "week":
        since_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d 00:00:00")
    else:
        since_date = since

    cmd = [
        "git", "-C", repo_path, "log",
        f"--since={since_date}",
        "--name-only",
        "--pretty=format:",
        "--no-merges"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        files = set()
        for line in result.stdout.strip().split("\n"):
            if line.strip():
                files.add(line.strip())
        return sorted(list(files))
    except subprocess.CalledProcessError:
        return []


def get_repo_name(repo_path: str = ".") -> str:
    """Get the repository name."""
    cmd = ["git", "-C", repo_path, "remote", "get-url", "origin"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        url = result.stdout.strip()
        # Extract repo name from URL
        if url.endswith(".git"):
            url = url[:-4]
        return url.split("/")[-1]
    except subprocess.CalledProcessError:
        return os.path.basename(os.path.abspath(repo_path))


def generate_ai_summary(commits: list[dict], files: list[str], format_type: str = "changelog") -> str:
    """Use AI to generate a summary of the work done."""

    # Build context
    commit_text = "\n".join([f"- {c['message']}" for c in commits])
    files_text = "\n".join([f"- {f}" for f in files[:30]])  # Limit files

    prompts = {
        "changelog": f"""Generate a concise changelog from these git commits. Group related changes and use clear categories (Added, Changed, Fixed, etc.):

Commits:
{commit_text}

Files changed:
{files_text}

Output a clean markdown changelog.""",

        "buildlog": f"""Generate a "build log" style summary of today's development work. Make it personal and narrative, like a developer's journal entry:

Commits:
{commit_text}

Files changed:
{files_text}

Write 2-3 paragraphs summarizing what was built/fixed/improved.""",

        "tweet": f"""Generate a tweet (max 280 chars) about today's dev work. Make it engaging and use the #buildinpublic vibe:

Commits:
{commit_text}

Keep it punchy and real. Include 1-2 relevant hashtags.""",

        "thread": f"""Generate a Twitter thread (3-5 tweets) about today's dev work. Make it educational and engaging:

Commits:
{commit_text}

Files changed:
{files_text}

Format as numbered tweets. Include #buildinpublic in the first tweet.""",

        "linkedin": f"""Generate a LinkedIn post about today's development progress. Professional but authentic:

Commits:
{commit_text}

Make it insightful, not braggy. 150-200 words."""
    }

    prompt = prompts.get(format_type, prompts["changelog"])

    # Try Anthropic first
    if HAS_ANTHROPIC and os.getenv("ANTHROPIC_API_KEY"):
        try:
            client = anthropic.Anthropic()
            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as e:
            print(f"Anthropic error: {e}", file=sys.stderr)

    # Try OpenAI
    if HAS_OPENAI and os.getenv("OPENAI_API_KEY"):
        try:
            client = openai.OpenAI()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1024
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI error: {e}", file=sys.stderr)

    # Fallback: generate simple summary without AI
    return generate_simple_summary(commits, files, format_type)


def generate_simple_summary(commits: list[dict], files: list[str], format_type: str) -> str:
    """Generate a simple summary without AI."""

    if format_type == "tweet":
        if commits:
            return f"🛠️ Today's progress: {len(commits)} commits, {len(files)} files changed. Building in public! #buildinpublic #devlife"
        return "📝 Quiet day on the code front. Planning the next moves. #buildinpublic"

    elif format_type == "thread":
        lines = ["1/ 🧵 Today's build log #buildinpublic\n"]
        lines.append(f"2/ Shipped {len(commits)} commits touching {len(files)} files\n")

        if commits:
            highlights = commits[:3]
            lines.append("3/ Key changes:\n" + "\n".join([f"• {c['message']}" for c in highlights]))

        lines.append(f"\n4/ Keep building. Keep shipping. 🚀")
        return "\n\n".join(lines)

    elif format_type == "buildlog":
        lines = [f"# Build Log - {datetime.now().strftime('%Y-%m-%d')}\n"]
        lines.append(f"**{len(commits)} commits** across **{len(files)} files**\n")

        if commits:
            lines.append("## Changes\n")
            for c in commits:
                lines.append(f"- {c['message']} (`{c['hash']}`)")

        return "\n".join(lines)

    else:  # changelog
        lines = [f"# Changelog - {datetime.now().strftime('%Y-%m-%d')}\n"]

        if commits:
            lines.append("## Changes\n")
            for c in commits:
                lines.append(f"- {c['message']}")

        if files:
            lines.append(f"\n## Files Modified ({len(files)})\n")
            for f in files[:20]:
                lines.append(f"- `{f}`")
            if len(files) > 20:
                lines.append(f"- ... and {len(files) - 20} more")

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Turn your git commits into a daily build log + social content",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  dev-diary                      # Today's changelog
  dev-diary -f tweet             # Tweet about today's work
  dev-diary -f thread            # Twitter thread
  dev-diary -f buildlog          # Developer diary style
  dev-diary -f linkedin          # LinkedIn post
  dev-diary --since yesterday    # Yesterday's work
  dev-diary --since week         # Past week
  dev-diary -r /path/to/repo     # Specific repo
  dev-diary --json               # Output as JSON
        """
    )

    parser.add_argument(
        "-f", "--format",
        choices=["changelog", "buildlog", "tweet", "thread", "linkedin"],
        default="changelog",
        help="Output format (default: changelog)"
    )

    parser.add_argument(
        "-s", "--since",
        default="today",
        help="Time period: today, yesterday, week, or date string (default: today)"
    )

    parser.add_argument(
        "-r", "--repo",
        default=".",
        help="Path to git repository (default: current directory)"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw data as JSON"
    )

    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Skip AI generation, use simple templates"
    )

    args = parser.parse_args()

    # Gather data
    commits = get_git_commits(args.since, args.repo)
    files = get_files_changed(args.since, args.repo)
    repo_name = get_repo_name(args.repo)

    if args.json:
        output = {
            "repo": repo_name,
            "since": args.since,
            "commits": commits,
            "files_changed": files,
            "stats": {
                "total_commits": len(commits),
                "total_files": len(files)
            }
        }
        print(json.dumps(output, indent=2))
        return

    if not commits:
        print(f"No commits found since {args.since}")
        return

    # Generate output
    print(f"\n📓 {repo_name} | {args.since}\n")
    print("-" * 40)

    if args.no_ai:
        summary = generate_simple_summary(commits, files, args.format)
    else:
        summary = generate_ai_summary(commits, files, args.format)

    print(summary)
    print("\n" + "-" * 40)
    print(f"📊 {len(commits)} commits | {len(files)} files changed")


if __name__ == "__main__":
    main()

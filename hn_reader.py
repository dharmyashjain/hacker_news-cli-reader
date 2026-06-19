# Hacker News CLI Reader
# Scrapes top stories from Hacker News using the official Firebase API
# and displays them in a clean Rich table. Supports opening stories in browser.
#
# Install: pip install requests rich beautifulsoup4
# Usage:   python hn_reader.py
#          python hn_reader.py --top 20

import requests
import argparse
import webbrowser
from rich.console import Console
from rich.table import Table
from rich import box

HN_URL = "https://hacker-news.firebaseio.com/v0"
console = Console()

def get_top_stories(n=10):
    # Fetch the top story IDs from HN's public Firebase API
    ids = requests.get(f"{HN_URL}/topstories.json").json()[:n]
    stories = []
    console.print(f"[dim]Fetching {n} stories...[/dim]")
    for story_id in ids:
        # Fetch each story's details individually
        item = requests.get(f"{HN_URL}/item/{story_id}.json").json()
        if item and item.get("type") == "story":
            stories.append({
                "title": item.get("title", "No title"),
                "score": item.get("score", 0),
                "by": item.get("by", "unknown"),
                "url": item.get("url", f"https://news.ycombinator.com/item?id={story_id}"),
                "comments": item.get("descendants", 0),
            })
    return stories

def display(stories):
    # Build a Rich table for a clean terminal display
    table = Table(box=box.SIMPLE_HEAD, show_lines=False)
    table.add_column("#", style="dim", width=3)
    table.add_column("Score", width=6)
    table.add_column("Title", min_width=40)
    table.add_column("By", width=14, style="dim")
    table.add_column("Comments", width=9, justify="right")

    for i, s in enumerate(stories, 1):
        table.add_row(
            str(i),
            f"[green]{s['score']}[/green]",
            s["title"],
            s["by"],
            str(s["comments"])
        )
    console.print(table)
    return stories

def main():
    parser = argparse.ArgumentParser(description="Hacker News CLI Reader")
    parser.add_argument("--top", type=int, default=10, help="Number of stories to fetch")
    parser.add_argument("--open", type=int, help="Open story number in browser")
    args = parser.parse_args()

    stories = display(get_top_stories(args.top))

    # Let the user pick a story to open in their browser
    if args.open and 1 <= args.open <= len(stories):
        url = stories[args.open - 1]["url"]
        console.print(f"[dim]Opening: {url}[/dim]")
        webbrowser.open(url)
    else:
        choice = console.input("[dim]Enter story number to open (or Enter to quit): [/dim]")
        if choice.isdigit() and 1 <= int(choice) <= len(stories):
            webbrowser.open(stories[int(choice) - 1]["url"])

if __name__ == "__main__":
    main()

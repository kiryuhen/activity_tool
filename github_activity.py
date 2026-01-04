import sys
import json
from urllib import request, error
from datetime import datetime

GITHUB_API_URL = 'https://api.github.com/users/{username}/events'

def fetch_user_events(username: str):
    url = GITHUB_API_URL.format(username=username)
    req = request.Request(
        url,
        headers={'User-Agent':"github-activity-cli-py"}
    )
    try:
        with request.urlopen(req, timeout=10) as resp:
            status = resp.status
            if status != 200:
                raise RuntimeError(f'GitHub API returned status {status}')
            raw_data = resp.read()
            events = json.loads(raw_data.decode('utf-8'))
            return events
    except error.HTTPError as e:
        if e.code == 404:
            print(f'User {username} not found on Github')
        else:
            print(f'HTTP error: {e.code} {e.reason}')
        sys.exit()
    except error.URLError as e:
        print(f'Network error: {e.reason}')
        sys.exit()
    except json.JSONDecodeError:
        print('Failed to decode JSON from Github')
        sys.exit()

def format_datetime(dt_str: str) -> str:
    try:
        dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        return  dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return dt_str

def format_event_basic(event: dict) -> str:
    event_type = event.get('type', "UnknownEvent")
    repo_name = event.get('repo', {}).get('name', 'unknown/repo')
    created_at = format_datetime(event.get('created_at', ""))
    return f'{created_at} - {event_type} on {repo_name}'

def main():
    if len(sys.argv) != 2:
        print('Usage: python github_activity.py <github_username>')
        sys.exit()

    username = sys.argv[1]

    print(f'Fetching recent activity for: {username} ...')
    events = fetch_user_events(username)

    if not events:
        print('No recent activity found')
        return

    print('Recent activity:')
    for event in events[:10]:
        print("- " + format_event_basic(event))

if __name__ == '__main__':
    main()
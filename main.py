import json
import os
from datetime import date, datetime, timedelta

DATA_FILE = "data.json"

MOOD_SCORES = {
    "happy": 5,
    "good": 4,
    "okay": 3,
    "sad": 2,
    "stressed": 1,
    "angry": 1
}

VALID_MOODS = list(MOOD_SCORES.keys())


# -------------------- Helpers --------------------
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_today_str():
    return date.today().isoformat()  # "YYYY-MM-DD"


def parse_date(d):
    return datetime.strptime(d, "%Y-%m-%d").date()


def input_choice(prompt, choices):
    """choices: list of strings"""
    while True:
        ans = input(prompt).strip().lower()
        if ans in choices:
            return ans
        print(f"Invalid choice. Options: {', '.join(choices)}")


def input_int(prompt, min_val=None, max_val=None):
    while True:
        s = input(prompt).strip()
        if not s.isdigit():
            print("Please enter a number.")
            continue
        v = int(s)
        if min_val is not None and v < min_val:
            print(f"Enter >= {min_val}")
            continue
        if max_val is not None and v > max_val:
            print(f"Enter <= {max_val}")
            continue
        return v


# -------------------- Core Features --------------------
def add_or_update_entry(data):
    clear_screen()
    print("=== Add Today's Mood ===\n")

    today = get_today_str()
    if today in data:
        print(f"You already logged today ({today}). This will UPDATE it.\n")

    print("Available moods:", ", ".join(VALID_MOODS))
    mood = input_choice("Enter mood: ", VALID_MOODS)

    note = input("Short note (optional): ").strip()

    entry = {
        "mood": mood,
        "score": MOOD_SCORES[mood],
        "note": note
    }
    data[today] = entry
    save_data(data)

    print("\nSaved ✅")
    input("\nPress Enter to continue...")


def show_today(data):
    clear_screen()
    print("=== Today's Entry ===\n")
    today = get_today_str()
    entry = data.get(today)

    if not entry:
        print("No entry for today yet.")
    else:
        print(f"Date : {today}")
        print(f"Mood : {entry['mood']} (score {entry['score']})")
        print(f"Note : {entry['note'] if entry['note'] else '-'}")

    input("\nPress Enter to continue...")


def get_last_n_days_dates(n):
    """Returns list of date objects from today backwards n days inclusive"""
    today = date.today()
    return [today - timedelta(days=i) for i in range(n)]


def weekly_summary(data, days=7):
    clear_screen()
    print(f"=== Last {days} Days Summary ===\n")

    # Build date list (today backwards)
    dates = get_last_n_days_dates(days)
    date_strs = [d.isoformat() for d in dates]

    entries = []
    for ds in date_strs:
        if ds in data:
            entries.append((ds, data[ds]))

    if not entries:
        print("No entries found in this period.")
        input("\nPress Enter to continue...")
        return

    # Count moods
    mood_counts = {}
    total_score = 0

    for ds, e in entries:
        mood = e["mood"]
        mood_counts[mood] = mood_counts.get(mood, 0) + 1
        total_score += e["score"]

    avg_score = total_score / len(entries)

    # Print daily logs
    print("Daily logs:")
    for ds in sorted([x[0] for x in entries]):
        e = data[ds]
        print(f" - {ds}: {e['mood']} (score {e['score']})")

    # Most common mood
    most_common_mood = max(mood_counts, key=mood_counts.get)

    print("\nStats:")
    print(f"Logged days      : {len(entries)}/{days}")
    print(f"Average score    : {avg_score:.2f}/5")
    print(f"Most common mood : {most_common_mood}")

    print("\nMood counts:")
    for mood, cnt in sorted(mood_counts.items(), key=lambda x: (-x[1], x[0])):
        print(f" - {mood}: {cnt}")

    input("\nPress Enter to continue...")


def calculate_streak(data):
    """Streak = consecutive days ending today with entries"""
    if not data:
        return 0

    streak = 0
    current = date.today()

    while True:
        ds = current.isoformat()
        if ds in data:
            streak += 1
            current = current - timedelta(days=1)
        else:
            break
    return streak


def longest_streak(data):
    """Find longest consecutive-day streak in all logged dates"""
    if not data:
        return 0

    # Sort all dates
    all_dates = sorted(parse_date(d) for d in data.keys())
    best = 1
    cur = 1

    for i in range(1, len(all_dates)):
        if all_dates[i] == all_dates[i - 1] + timedelta(days=1):
            cur += 1
            best = max(best, cur)
        else:
            cur = 1

    return best


def show_streaks(data):
    clear_screen()
    print("=== Streak Tracker ===\n")
    current = calculate_streak(data)
    best = longest_streak(data) if data else 0

    print(f"Current streak : {current} day(s) 🔥")
    print(f"Best streak    : {best} day(s) ⭐")

    input("\nPress Enter to continue...")


def delete_entry(data):
    clear_screen()
    print("=== Delete an Entry ===\n")
    if not data:
        print("No data to delete.")
        input("\nPress Enter to continue...")
        return

    print("Tip: Date format is YYYY-MM-DD (example: 2025-12-19)\n")
    d = input("Enter date to delete: ").strip()

    if d in data:
        del data[d]
        save_data(data)
        print("Deleted ✅")
    else:
        print("No entry found for that date.")

    input("\nPress Enter to continue...")


# -------------------- App Loop --------------------
def main():
    data = load_data()

    while True:
        clear_screen()
        print("╔══════════════════════════════════════╗")
        print("║     AI Mood Journal + Streak Tracker  ║")
        print("╚══════════════════════════════════════╝")
        print("\n1) Add / Update today's mood")
        print("2) View today's entry")
        print("3) Weekly summary (7 days)")
        print("4) Streak tracker")
        print("5) Delete an entry")
        print("6) Exit\n")

        choice = input_int("Choose (1-6): ", 1, 6)

        if choice == 1:
            add_or_update_entry(data)
            data = load_data()
        elif choice == 2:
            show_today(data)
        elif choice == 3:
            weekly_summary(data, days=7)
        elif choice == 4:
            show_streaks(data)
        elif choice == 5:
            delete_entry(data)
            data = load_data()
        elif choice == 6:
            clear_screen()
            print("Bye 👋 Keep showing up for yourself.")
            break


if __name__ == "__main__":
    main()

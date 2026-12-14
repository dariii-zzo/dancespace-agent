import csv
import json

def export_journal():
    events = []
    try:
        with open("saved_requests.jsonl", "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    event = json.loads(line)
                    events.append(event)
    except FileNotFoundError:
        print("Журнал обращений не найден.")
        return

    if not events:
        print("Журнал обращений пуст.")
        return

    fieldnames = [
        "case_id",
        "timestamp",
        "user_text",
        "category",
        "activity",
        "processing_time",
        "prev_hash",
        "hash"
    ]

    with open("journal.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(events)

    print(f"Экспортировано записей: {len(events)}")
    print("Файл journal.csv успешно создан.")


if __name__ == "__main__":
    export_journal()
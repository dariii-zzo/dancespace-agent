import json
from datetime import datetime


# ЗАПИСЬ СОБЫТИЯ В ЖУРНАЛ

def log_event(user_text, category, result):
    event = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "user_text": user_text,
        "category": category,
        "result": result
    }

    with open("saved_requests.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps(event, ensure_ascii=False) + "\n")

# ФОРМИРОВАНИЕ ОТЧЁТА

def get_report():
    events = []

    try:
        with open("saved_requests.jsonl", "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    events.append(json.loads(line))
    except FileNotFoundError:
        return "Журнал обращений пока не создан."

    if not events:
        return "Журнал обращений пока пуст."

    total = len(events)

    knowledge_answers = 0
    fallback_answers = 0
    escalations = 0

    categories = {}

    for event in events:
        if event["result"] == "Ответ из базы знаний":
            knowledge_answers += 1
        elif event["result"] == "Резервный ответ":
            fallback_answers += 1
        elif event["result"] == "Обращение передано ответственному сотруднику":
            escalations += 1

        category = event["category"]
        categories[category] = categories.get(category, 0) + 1

    report = (
        "ОТЧЁТ DANCESPACE\n"
        f"Всего обращений: {total}\n"
        f"Ответов из базы знаний: {knowledge_answers}\n"
        f"Резервных ответов: {fallback_answers}\n"
        f"Передач ответственному сотруднику: {escalations}\n"
        "\nПОПУЛЯРНЫЕ КАТЕГОРИИ:\n"
    )

    for category, count in categories.items():
        report += f"{category}: {count}\n"

    return report

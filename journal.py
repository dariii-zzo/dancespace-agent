import json
from datetime import datetime
import uuid
import hashlib

# ЗАПИСЬ СОБЫТИЯ В ЖУРНАЛ

def log_event(user_text, category, activity, processing_time):
    prev_hash = "0" * 64
    try:
        with open("saved_requests.jsonl", "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file if line.strip()]
        if lines:
            last_event = json.loads(lines[-1])
            prev_hash = last_event["hash"]
    except FileNotFoundError:
        pass

    event = {
        "case_id": uuid.uuid4().hex,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "user_text": user_text,
        "category": category,
        "activity": activity,
        "processing_time": processing_time,
        "prev_hash": prev_hash
    }

    # ВЫЧИСЛЕНИЕ SHA-256
    event_data = json.dumps(
        event,
        ensure_ascii=False,
        sort_keys=True
    )
    event_hash = hashlib.sha256(
        event_data.encode("utf-8")
    ).hexdigest()
    event["hash"] = event_hash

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
    ai_answers = 0
    fallback_answers = 0
    escalations = 0

    categories = {}

    for event in events:
        activity = event.get("activity", event.get("result", ""))

        if activity == "Ответ из базы знаний":
            knowledge_answers += 1
        elif activity == "Ответ от ИИ":
            ai_answers += 1
        elif activity == "Резервный ответ":
            fallback_answers += 1
        elif activity == "Обращение передано ответственному сотруднику":
            escalations += 1

        category = event["category"]
        categories[category] = categories.get(category, 0) + 1

    sam_answers = knowledge_answers + fallback_answers + ai_answers
    prozent = round((sam_answers/total)*100, 2)

    report = (
        "ОТЧЁТ DANCESPACE\n"
        f"Всего обращений: {total}\n"
        f"Ответов из базы знаний: {knowledge_answers}\n"
        f"Ответов от ИИ: {ai_answers}\n"
        f"Резервных ответов: {fallback_answers}\n"
        f"Передач ответственному сотруднику: {escalations}\n"
        f"Процент самостоятельных ответов: {prozent}\n"
        "\nПОПУЛЯРНЫЕ КАТЕГОРИИ:\n"
    )

    for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        report += f"{category}: {count}\n"

    return report

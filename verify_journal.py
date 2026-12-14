import json
import hashlib

def verify_journal():
    previous_hash = "0" * 64
    count = 0
    try:
        with open("saved_requests.jsonl", "r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                count += 1
                event = json.loads(line)

                # Проверка связи с предыдущей записью
                if event["prev_hash"] != previous_hash:
                    print(f"Ошибка связи в записи №{count}")
                    return False

                # Получение данных без собственного хэша
                event_data = {
                    key: value
                    for key, value in event.items()
                    if key != "hash"
                }

                # Повторное вычисление хэша
                event_json = json.dumps(
                    event_data,
                    ensure_ascii=False,
                    sort_keys=True
                )

                calculated_hash = hashlib.sha256(
                    event_json.encode("utf-8")
                ).hexdigest()

                # Сравнение хэшей
                if calculated_hash != event["hash"]:
                    print(f"Ошибка хэша в записи №{count}")
                    return False

                previous_hash = event["hash"]

    except FileNotFoundError:
        print("Журнал обращений не найден.")
        return False

    if count == 0:
        print("Журнал обращений пуст.")
        return False

    print(f"Проверено записей: {count}")
    print("Хэш-цепочка целая. Изменений не обнаружено.")

    return True


if __name__ == "__main__":
    verify_journal()
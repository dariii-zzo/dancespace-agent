import csv


def analyze_journal():
    processing_times = []
    knowledge_base_times = []
    ai_times = []
    human_transfer_times = []

    try:
        with open("journal.csv", "r", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for event in reader:
                if not event["processing_time"]:
                    continue

                processing_time = float(event["processing_time"])
                processing_times.append(processing_time)

                if event["activity"] == "Ответ из базы знаний":
                    knowledge_base_times.append(processing_time)

                elif event["activity"] == "Ответ от ИИ":
                    ai_times.append(processing_time)

                elif event["activity"] == "Обращение передано ответственному сотруднику":
                    human_transfer_times.append(processing_time)

    except FileNotFoundError:
        print("Файл journal.csv не найден.")
        return

    if not processing_times:
        print("Нет данных для анализа.")
        return

    print("=" * 40)
    print("АНАЛИЗ ЖУРНАЛА DANCESPACE")
    print("=" * 40)

    print("Количество обращений:", len(processing_times))
    print("Среднее время обработки:",
          round(sum(processing_times) / len(processing_times), 4), "сек.")

    if knowledge_base_times:
        print("Среднее время ответа из базы знаний:",
              round(sum(knowledge_base_times) / len(knowledge_base_times), 4), "сек.")

    if ai_times:
        print("Среднее время ответа ИИ:",
              round(sum(ai_times) / len(ai_times), 4), "сек.")

    if human_transfer_times:
        print("Среднее время передачи человеку:",
              round(sum(human_transfer_times) / len(human_transfer_times), 4), "сек.")


if __name__ == "__main__":
    analyze_journal()
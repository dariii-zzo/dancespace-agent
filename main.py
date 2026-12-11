from knowledge_base import (
    knowledge_base,
    fallback_answer,
    style_descriptions,
    schedule
)
from journal import log_event, get_report
import time
from ai_assistant import get_ai_answer

#ПОДГОТОВКА ТЕКСТА
def normalize_text(user_text):
    return user_text.lower().replace("ё", "е").replace("—", "-").strip()


# ПРОВЕРКА НЕОБХОДИМОСТИ ПЕРЕДАЧИ ВОПРОСА ЧЕЛОВЕКУ

def check_escalation(user_text):
    normalized_text = normalize_text(user_text)
    escalation_rules = [
        {
            "keywords": [
                "соревнование",
                "соревнования",
                "соревнованиях",
                "конкурс",
                "конкурсы",
                "конкурсе",
                "конкурсах",
                "турнир",
                "турнире",
                "турниры",
                "турнирах",
                "чемпионат",
                "чемпионате"
            ],
            "message": (
                "Вопрос об участии в соревнованиях нужно "
                "согласовать с тренером DANCESPACE."
            )
        },
        {
            "keywords": [
                "выступить",
                "выступление",
                "мероприятие",
                "концерт",
                "фестиваль"
            ],
            "message": (
                "По вопросам выступлений на мероприятиях "
                "обратись к организатору DANCESPACE."
            )
        },
        {
            "keywords": [
                "пропустил",
                "пропустила",
                "отработать занятие",
                "перенести занятие",
                "сменить группу"
            ],
            "message": (
                "Для решения индивидуального вопроса "
                "обратись к организатору DANCESPACE."
            )
        }
    ]

    for rule in escalation_rules:
        for keyword in rule["keywords"]:
            if keyword in normalized_text:
                return rule["message"]

    return None


# ПОИСК ТАНЦЕВАЛЬНОГО НАПРАВЛЕНИЯ
def find_style(user_text):
    normalized_text = normalize_text(user_text)

    style_aliases = {
        "Hip-hop": [
            "hip-hop",
            "hip hop",
            "хип-хоп",
            "хип хоп",
            "хипхоп",
            "хип-хопу",
            "хип-хопом",
            "хип-хопе",
            "хип-хопа"
        ],

        "K-pop": [
            "k-pop",
            "k pop",
            "к-поп",
            "к поп",
            "кпоп",
            "кей-поп",
            "кей поп",
            "кейпоп"
        ],

        "Jazz-funk": [
            "jazz-funk",
            "jazz funk",
            "джаз-фанк",
            "джаз фанк",
            "джазфанк",
            "джаз-фанку",
            "джаз-фанком",
            "джаз-фанке",
            "джаз-фанка"
        ],

        "Dancehall": [
            "dancehall",
            "dance hall",
            "дансхолл",
            "данс-холл",
            "данс холл",
            "дансхоллу",
            "дансхоллом",
            "дансхолле"
        ],

        "Contemporary": [
            "contemporary",
            "contemporary dance",
            "контемпорари",
            "контемп",
            "контемпу",
            "контемпом",
            "контемпе",
            "контемпа"
        ]
    }

    for style, aliases in style_aliases.items():
        for alias in aliases:
            if alias in normalized_text:
                return style

    return None

# ПОИСК РАСПИСАНИЯ ОТДЕЛЬНОГО НАПРАВЛЕНИЯ

def get_style_schedule(style):
    lessons = []

    for day, trainings in schedule.items():
        for training in trainings:
            if training["style"] == style:
                lessons.append(f"{day.lower()}, {training['time']}")

    if not lessons:
        return "Расписание для этого направления пока не найдено."

    return f"{style} — " + "; ".join(lessons) + "."


#ПОИСК ОТВЕТА В БАЗЕ ЗНАНИЙ
def get_answer(user_text):
    normalized_text = normalize_text(user_text)

    # Проверяем, спрашивает ли пользователь о направлении
    style = find_style(user_text)

    schedule_questions = [
        "расписание",
        "когда",
        "в какие дни",
        "дни занятий",
        "время тренировок",
        "когда проходят занятия",
        "когда проходят тренировки",
        "занятия по",
        "тренировки по"
    ]

    if style and any(word in normalized_text for word in schedule_questions):
        return get_style_schedule(style), "Расписание"

    style_questions = [
        "расскажи",
        "что такое",
        "описание",
        "про направление",
        "про танец",
        "в чём суть"
    ]

    if style and (
        any(word in normalized_text for word in style_questions)
        or normalized_text in [
            "hip-hop", "hip hop", "хип-хоп", "хип хоп",
            "k-pop", "kpop", "кей-поп", "кей поп",
            "jazz-funk", "jazz funk", "джаз-фанк", "джаз фанк",
            "dancehall", "дансхолл",
            "contemporary", "контемпорари"
        ]
    ):
        return style_descriptions[style], "Направления"

    # Ищем совпадения с ключевыми словами
    best_answer = None
    best_category = None
    best_score = 0

    for item in knowledge_base:
        score = 0

        for keyword in item["keywords"]:
            normalized_keyword = normalize_text(keyword)

            if normalized_keyword in normalized_text:
                score += len(normalized_keyword)

        if score > best_score:
            best_score = score
            best_answer = item["answer"]
            best_category = item["category"]

    if best_answer is not None:
        return best_answer, best_category

    return fallback_answer, "Не определена"


# ЗАПУСК ПРОГРАММЫ

def main():
    print("=" * 45)
    print("ДОБРО ПОЖАЛОВАТЬ В DANCESPACE!")
    print("=" * 45)
    print("Я виртуальный администратор танцевального клуба.")
    print("Задавай вопросы о занятиях, тренерах и расписании.")
    print("Для завершения работы введи: выход")

    while True:
        print()
        user_text = input("Ты: ")

        if normalize_text(user_text) in ["выход", "стоп", "quit", "exit"]:
            print("DANCESPACE: До встречи! Ждём тебя на занятиях!")
            break

        if normalize_text(user_text) == "/report":
            print(get_report())
            continue

        start_time = time.perf_counter()

        escalation_message = check_escalation(user_text)

        if escalation_message:
            processing_time = round(
                time.perf_counter() - start_time, 4
            )

            log_event(
                user_text,
                "Передача человеку",
                "Обращение передано ответственному сотруднику",
                processing_time
            )

            print("DANCESPACE:", escalation_message)
            continue

        answer, category = get_answer(user_text)

        if answer == fallback_answer:
            try:
                answer = get_ai_answer(user_text)
                category = "ИИ-ответ"
                result = "Ответ от ИИ"

            except Exception:
                answer = fallback_answer
                category = "Не определена"
                result = "Резервный ответ"

        else:
            result = "Ответ из базы знаний"

        processing_time = round(
            time.perf_counter() - start_time, 4
        )

        log_event(
            user_text,
            category,
            result,
            processing_time
        )

        print("DANCESPACE:", answer)


if __name__ == "__main__":
    main()

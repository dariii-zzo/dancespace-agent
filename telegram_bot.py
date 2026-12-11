import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from main import get_answer, check_escalation
from journal import log_event

import time

from knowledge_base import fallback_answer
from ai_assistant import get_ai_answer

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    start_time = time.perf_counter()

    escalation_answer = check_escalation(user_text)

    if escalation_answer:
        answer = escalation_answer
        category = "Передача человеку"
        result = "Обращение передано ответственному сотруднику"

    else:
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

    await update.message.reply_text(answer)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я виртуальный администратор DANCESPACE! 💃\n"
        "Задавай вопросы о танцевальных направлениях, "
        "расписании, тренерах и занятиях."
    )

def main():
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        print("Ошибка: токен Telegram не найден.")
        return

    application = Application.builder().token(token).build()

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Telegram-бот DANCESPACE запущен!")

    application.run_polling()


if __name__ == "__main__":
    main()
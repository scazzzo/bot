from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import re
from datetime import datetime
import json
import os

TOKEN = "8345750386:AAGMwzwiuIbZz4w2-B3JyCu7L4qYwEnhWjs"
DATA_FILE = "data.json"

# --- загрузка/сохранение данных ---
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("time_shift", 0), data.get("last_update", None)
    return 0, None

def save_data(time_shift, last_update):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "time_shift": time_shift,
            "last_update": last_update
        }, f, ensure_ascii=False, indent=2)

def reset_data():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)

# --- начальные данные ---
time_shift, last_update = load_data()

# --- склонение слова "час" ---
def hours_word(n: int) -> str:
    n = abs(n)
    if 11 <= n % 100 <= 14:
        return "часов"
    last_digit = n % 10
    if last_digit == 1:
        return "час"
    elif 2 <= last_digit <= 4:
        return "часа"
    else:
        return "часов"

# --- команды ---
async def add_hours(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global time_shift, last_update
    if not context.args:
        await update.message.reply_text("Формат: /add +n или /add -n")
        return
    
    match = re.match(r"^([+-]?\d+)$", context.args[0])
    if match:
        n = int(match.group(1))
        time_shift += n
        last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_data(time_shift, last_update)
        await update.message.reply_text(
            f"Добавлено {n} {hours_word(n)}. Всего провели вместе: {time_shift} {hours_word(time_shift)}."
        )
    else:
        await update.message.reply_text("Неверный формат. Используй /add +n или /add -n.")

async def show_last(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global last_update, time_shift
    if last_update:
        await update.message.reply_text(
            f"Последнее изменение: {last_update}\n"
            f"Текущий сдвиг: {time_shift} {hours_word(time_shift)}."
        )
    else:
        await update.message.reply_text("Изменений ещё не было.")

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global time_shift, last_update
    time_shift = 0
    last_update = None
    reset_data()
    await update.message.reply_text("Сдвиг обнулён, данные удалены ✅")

def main():
    app = Application.builder().token(TOKEN).build()

    # обработчики команд
    app.add_handler(CommandHandler("add", add_hours))
    app.add_handler(CommandHandler("last", show_last))
    app.add_handler(CommandHandler("reset", reset))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
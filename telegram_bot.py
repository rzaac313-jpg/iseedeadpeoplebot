import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler
from datetime import datetime
import re
from urllib.parse import quote

# Настройка логирования
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Токен бота
TOKEN = "8387971998:AAHDpJSATeaLvc-op6KXd6U0fRT1L391KJk"

# Словарь адресов корпусов БГМУ
BUILDINGS = {
    '1': 'проспект Дзержинского, 83, Минск',
    '15': 'проспект Дзержинского, 83, корпус 15, Минск',
    '4': 'улица Ленинградская, 6, Минск',
    '3': 'улица Петра Бровки, 3, корпус 3, Минск',
}

# Координаты корпусов для маршрутов (из вашего предыдущего сообщения)
BUILDINGS_COORDS = {
    '1': (53.860901, 27.485196),  # проспект Дзержинского, 83
    '15': (53.861660, 27.486705),  # проспект Дзержинского, 83, корпус 15
    '4': (53.894708, 27.550440),  # улица Ленинградская, 6
    '3': (53.915841, 27.598518),  # улица Петра Бровки, 3
}

# Словарь групп по курсам
GROUPS = {
    '1': ['1101', '1102'],
    '2': ['2101', '2102'],
    '3': ['3101', '3102'],
    '4': ['4101', '4102'],
    '5': ['5101', '5102'],
    '6': ['6101', '6102'],
}

# Словарь для перевода дней недели на русский
DAYS_RU = {
    "monday": "Понедельник",
    "tuesday": "Вторник",
    "wednesday": "Среда",
    "thursday": "Четверг",
    "friday": "Пятница",
    "saturday": "Суббота",
    "sunday": "Воскресенье"
}

# Расписание с местами
SCHEDULES = {
    "1": {
        "1101": {
            "monday": [
                "8:00-9:25: Мед.и биофизика (корпус 1)",
                "9:40-11:05: Физическая культура (корпус 15)",
                "13:00-14:25: Бел.язык (корпус 3)",
                "14:40-16:05: Мед.химия (корпус 4)"
            ],
            "tuesday": [
                "8:00-9:25: Первая помощь (корпус 15)",
                "13:00-15:15: Анатомия человека (корпус 3)",
                "16:20-17:45: Латинский язык (корпус 1)"
            ],
            "wednesday": [
                "8:00-10:15: Биомед.этика (корпус 4)",
                "11:10-12:35: Бел.язык (корпус 1)",
                "13:15-15:30: Биомед.этика (корпус 15)",
                "16:00-18:15: Анатомия человека (корпус 3)"
            ],
            "thursday": [
                "8:00-9:25: Мед.химия (корпус 4)",
                "11:20-12:45: Первая помощь (корпус 15)",
                "13:05-15:20: Анатомия человека (корпус 1)",
                "16:20-17:45: Латинский язык (корпус 3)"
            ],
            "friday": [
                "8:00-9:25: Первая помощь (корпус 15)",
                "9:35-11:00: Мед.и биофизика (корпус 1)",
                "13:00-14:25: ОЭ - на конкретные даты: 27.10, 03.11, 10.11, 17.11 (корпус 4)",
                "14:55-16:20: ОТ (корпус 3)"
            ],
            "saturday": [],
            "sunday": []
        },
        "1102": {
            "monday": [
                "8:00-9:25: Мед.и биофизика (корпус 1)",
                "9:40-11:05: Физическая культура (корпус 15)",
                "13:00-14:25: Бел.язык (корпус 3)",
                "14:40-16:05: Мед.химия (корпус 4)"
            ],
            "tuesday": [
                "8:00-9:25: Анатомия человека (корпус 3)",
                "13:00-15:15: Первая помощь (корпус 15)",
                "16:20-17:45: Латинский язык (корпус 1)"
            ],
            "wednesday": [
                "8:00-10:15: Биомед.этика (корпус 4)",
                "11:10-12:35: Бел.язык (корпус 1)",
                "13:15-15:30: Анатомия человека (корпус 3)",
                "16:00-18:15: Мед.химия (корпус 15)"
            ],
            "thursday": [
                "8:00-9:25: Мед.химия (корпус 4)",
                "11:20-12:45: Первая помощь (корпус 15)",
                "13:05-15:20: Анатомия человека (корпус 1)",
                "16:20-17:45: Латинский язык (корпус 3)"
            ],
            "friday": [
                "8:00-9:25: Первая помощь (корпус 15)",
                "9:35-11:00: Мед.и биофизика (корпус 1)",
                "13:00-14:25: ОЭ - на конкретные даты: 27.10, 03.11, 10.11, 17.11 (корпус 4)",
                "14:55-16:20: ОТ (корпус 3)"
            ],
            "saturday": [],
            "sunday": []
        }
    },
    "2": {
        "2101": {
            "monday": ["8:00-9:25: Медицинский уход и манипуляционная техника (корпус 1)",
                       "9:40-11:05: Социология здоровья (корпус 15)"],
            "tuesday": ["8:00-9:25: История медицины (корпус 3)", "13:00-15:15: Нормальная физиология (корпус 4)"],
            "wednesday": ["8:00-10:15: Физическая культура (корпус 1)",
                          "11:10-12:35: Специальная военная подготовка (корпус 15)"],
            "thursday": ["8:00-9:25: Биологическая химия (корпус 3)",
                         "13:05-15:20: Биомедицинская статистика (корпус 4)"],
            "friday": ["8:00-9:25: Медицина катастроф (корпус 1)", "9:35-11:00: Патологическая физиология (корпус 15)"],
            "saturday": [],
            "sunday": []
        },
        "2102": {
            "monday": ["8:00-9:25: Медицинский уход и манипуляционная техника (корпус 1)",
                       "9:40-11:05: Социология здоровья (корпус 15)"],
            "tuesday": ["8:00-9:25: История медицины (корпус 3)", "13:00-15:15: Нормальная физиология (корпус 4)"],
            "wednesday": ["8:00-10:15: Физическая культура (корпус 1)",
                          "11:10-12:35: Специальная военная подготовка (корпус 15)"],
            "thursday": ["8:00-9:25: Биологическая химия (корпус 3)",
                         "13:05-15:20: Биомедицинская статистика (корпус 4)"],
            "friday": ["8:00-9:25: Медицина катастроф (корпус 1)", "9:35-11:00: Патологическая физиология (корпус 15)"],
            "saturday": [],
            "sunday": []
        }
    },
    "3": {
        "3101": {
            "monday": ["8:00-9:25: Валеология (корпус 1)",
                       "9:40-11:05: Иностранный язык: профессиональная лексика (корпус 15)"],
            "tuesday": ["8:00-9:25: Фармакология (корпус 3)", "13:00-15:15: Внутренние болезни (корпус 4)"],
            "wednesday": ["8:00-10:15: Общая хирургия (корпус 1)",
                          "11:10-12:35: Медицинская микробиология (корпус 15)"],
            "thursday": ["8:00-9:25: Военная гигиена (корпус 3)", "13:05-15:20: Общая эпидемиология (корпус 4)"],
            "friday": ["8:00-9:25: Гигиена организаций здравоохранения (корпус 1)",
                       "9:35-11:00: Клиническая лабораторная диагностика (корпус 15)"],
            "saturday": [],
            "sunday": []
        },
        "3102": {
            "monday": ["8:00-9:25: Валеология (корпус 1)",
                       "9:40-11:05: Иностранный язык: профессиональная лексика (корпус 15)"],
            "tuesday": ["8:00-9:25: Фармакология (корпус 3)", "13:00-15:15: Внутренние болезни (корпус 4)"],
            "wednesday": ["8:00-10:15: Общая хирургия (корпус 1)",
                          "11:10-12:35: Медицинская микробиология (корпус 15)"],
            "thursday": ["8:00-9:25: Военная гигиена (корпус 3)", "13:05-15:20: Общая эпидемиология (корпус 4)"],
            "friday": ["8:00-9:25: Гигиена организаций здравоохранения (корпус 1)",
                       "9:35-11:00: Клиническая лабораторная диагностика (корпус 15)"],
            "saturday": [],
            "sunday": []
        }
    },
    "4": {
        "4101": {
            "monday": ["8:00-9:25: Промышленная гигиена (корпус 1)", "9:40-11:05: Экологическая медицина (корпус 15)"],
            "tuesday": ["8:00-9:25: Дерматовенерология (корпус 3)",
                        "13:00-15:15: Детские инфекционные болезни (корпус 4)"],
            "wednesday": ["8:00-10:15: Инфекционные болезни (корпус 1)",
                          "11:10-12:35: Гигиена факторов среды проживания (корпус 15)"],
            "thursday": ["8:00-9:25: Основы гигиены детей и подростков (корпус 3)",
                         "13:05-15:20: Фтизиопульмонология (корпус 4)"],
            "friday": ["8:00-9:25: Эпидемиология кишечных инфекций (корпус 1)",
                       "9:35-11:00: Физическая культура (корпус 15)"],
            "saturday": [],
            "sunday": []
        },
        "4102": {
            "monday": ["8:00-9:25: Промышленная гигиена (корпус 1)", "9:40-11:05: Экологическая медицина (корпус 15)"],
            "tuesday": ["8:00-9:25: Дерматовенерология (корпус 3)",
                        "13:00-15:15: Детские инфекционные болезни (корпус 4)"],
            "wednesday": ["8:00-10:15: Инфекционные болезни (корпус 1)",
                          "11:10-12:35: Гигиена факторов среды проживания (корпус 15)"],
            "thursday": ["8:00-9:25: Основы гигиены детей и подростков (корпус 3)",
                         "13:05-15:20: Фтизиопульмонология (корпус 4)"],
            "friday": ["8:00-9:25: Эпидемиология кишечных инфекций (корпус 1)",
                       "9:35-11:00: Физическая культура (корпус 15)"],
            "saturday": [],
            "sunday": []
        }
    },
    "5": {
        "5101": {
            "monday": ["8:00-9:25: Травматология и ортопедия (корпус 1)",
                       "9:40-11:05: Клиническая фармакология (корпус 15)"],
            "tuesday": ["8:00-9:25: Гигиена детей организованных коллективов (корпус 3)",
                        "13:00-15:15: Гигиена питания (корпус 4)"],
            "wednesday": ["8:00-10:15: Общественное здоровье (корпус 1)",
                          "11:10-12:35: Государственный санитарный надзор (корпус 15)"],
            "thursday": ["8:00-9:25: Эпидемиологическая диагностика (корпус 3)",
                         "13:05-15:20: Система инфекционного контроля (корпус 4)"],
            "friday": ["8:00-9:25: Промышленная токсикология (корпус 1)",
                       "9:35-11:00: Физическая культура (корпус 15)"],
            "saturday": [],
            "sunday": []
        },
        "5102": {
            "monday": ["8:00-9:25: Травматология и ортопедия (корпус 1)",
                       "9:40-11:05: Клиническая фармакология (корпус 15)"],
            "tuesday": ["8:00-9:25: Гигиена детей организованных коллективов (корпус 3)",
                        "13:00-15:15: Гигиена питания (корпус 4)"],
            "wednesday": ["8:00-10:15: Общественное здоровье (корпус 1)",
                          "11:10-12:35: Государственный санитарный надзор (корпус 15)"],
            "thursday": ["8:00-9:25: Эпидемиологическая диагностика (корпус 3)",
                         "13:05-15:20: Система инфекционного контроля (корпус 4)"],
            "friday": ["8:00-9:25: Промышленная токсикология (корпус 1)",
                       "9:35-11:00: Физическая культура (корпус 15)"],
            "saturday": [],
            "sunday": []
        }
    },
    "6": {
        "6101": {
            "monday": ["8:00-9:25: Преддипломная практика (корпус 1)",
                       "9:40-11:05: Подготовка к госэкзаменам (корпус 15)"],
            "tuesday": ["8:00-9:25: Государственный экзамен (корпус 3)",
                        "13:00-15:15: Подготовка к защите диплома (корпус 4)"],
            "wednesday": [],
            "thursday": [],
            "friday": [],
            "saturday": [],
            "sunday": []
        },
        "6102": {
            "monday": ["8:00-9:25: Преддипломная практика (корпус 1)",
                       "9:40-11:05: Подготовка к госэкзаменам (корпус 15)"],
            "tuesday": ["8:00-9:25: Государственный экзамен (корпус 3)",
                        "13:00-15:15: Подготовка к защите диплома (корпус 4)"],
            "wednesday": [],
            "thursday": [],
            "friday": [],
            "saturday": [],
            "sunday": []
        }
    }
}


# Парсинг номера корпуса
def parse_building(class_str):
    match = re.search(r'корпус (\d+)', class_str, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


# Генерация ссылки на Яндекс.Карты с маршрутом
def get_transition_time(prev_build, curr_build):
    if not prev_build or not curr_build or prev_build == curr_build:
        return None
    origin_coords = BUILDINGS_COORDS.get(prev_build)
    dest_coords = BUILDINGS_COORDS.get(curr_build)
    if not origin_coords or not dest_coords:
        return None
    origin_lat, origin_lon = origin_coords
    dest_lat, dest_lon = dest_coords
    url = f"https://yandex.by/maps/157/minsk/?ll={origin_lon}%2C{origin_lat}&mode=routes&rtext={origin_lat}%2C{origin_lon}~{dest_lat}%2C{dest_lon}&rtt=mt&ruri=~&z=14"
    return url


# Обработчик /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = [
        [
            InlineKeyboardButton("1 курс", callback_data="course_1"),
            InlineKeyboardButton("2 курс", callback_data="course_2"),
            InlineKeyboardButton("3 курс", callback_data="course_3")
        ],
        [
            InlineKeyboardButton("4 курс", callback_data="course_4"),
            InlineKeyboardButton("5 курс", callback_data="course_5"),
            InlineKeyboardButton("6 курс", callback_data="course_6")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"Привет, {user.first_name}! 👋\n"
        "Я бот для расписания пар БГМУ.\n"
        "Выбери свой курс из списка ниже:\n",
        reply_markup=reply_markup
    )


# Обработчик выбора курса
async def set_course(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    course = query.data.split("_")[1]
    context.user_data["course"] = course
    groups = GROUPS.get(course, [])
    if not groups:
        await query.edit_message_text(f"Для {course}-го курса группы не найдены. Попробуй другой курс.")
        return
    keyboard = [[InlineKeyboardButton(group, callback_data=group) for group in groups]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        f"Курс {course} выбран. Теперь выбери номер своей группы:\n",
        reply_markup=reply_markup
    )


# Обработчик выбора группы
async def set_group(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    group_number = query.data
    course = context.user_data.get("course")
    if not course or group_number not in GROUPS.get(course, []):
        await query.edit_message_text(f"Группа {group_number} не найдена для выбранного курса.")
        return
    if course not in SCHEDULES or group_number not in SCHEDULES[course]:
        await query.edit_message_text(f"Расписание для группы {group_number} не найдено.")
        return
    context.user_data["group"] = group_number
    await query.edit_message_text(f"Группа {group_number} (курс {course}) выбрана. Используй /schedule или /week.")


# Обработчик кнопки "Посмотреть маршрут"
async def show_routes(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    course, group_number, day = query.data.split("_")[1:4]
    classes = SCHEDULES[course][group_number].get(day, [])
    if not classes:
        await query.message.reply_text(f"Для группы {group_number} на {DAYS_RU[day]} пар нет.")
        return

    routes_text = f"Маршруты для группы {group_number} на {DAYS_RU[day]}:\n\n"
    prev_build = None
    for i, class_str in enumerate(classes):
        curr_build = parse_building(class_str)
        if i > 0 and prev_build and curr_build and prev_build != curr_build:
            map_url = get_transition_time(prev_build, curr_build)
            if map_url:
                time_slot = class_str.split(": ")[0]
                routes_text += f"{i}. {time_slot}: Маршрут {BUILDINGS[prev_build]} → {BUILDINGS[curr_build]}\n{map_url}\n\n"
        prev_build = curr_build

    if routes_text == f"Маршруты для группы {group_number} на {DAYS_RU[day]}:\n\n":
        routes_text = f"Для группы {group_number} на {DAYS_RU[day]} нет маршрутов между корпусами."

    await query.message.reply_text(routes_text)


# Обработчик /schedule
async def schedule(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if "group" not in context.user_data or "course" not in context.user_data:
        await update.message.reply_text("Сначала выбери курс и группу с помощью /start.")
        return
    group_number = context.user_data["group"]
    course = context.user_data["course"]
    today = datetime.now().strftime("%A").lower()
    today_ru = DAYS_RU.get(today, today.capitalize())
    today_schedule = SCHEDULES[course][group_number].get(today, [])

    if today_schedule:
        schedule_text = f"📅 Расписание для группы {group_number} на сегодня ({today_ru}):\n\n"
        for class_str in today_schedule:
            curr_build = parse_building(class_str)
            location = f" (корпус {curr_build}, {BUILDINGS.get(curr_build)})" if curr_build else " (место не указано)"
            schedule_text += f"{class_str}{location}\n"

        # Добавляем кнопку "Посмотреть маршрут", если есть пары
        keyboard = [
            [InlineKeyboardButton("Посмотреть маршрут", callback_data=f"route_{course}_{group_number}_{today}")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(schedule_text, reply_markup=reply_markup)
    else:
        schedule_text = f"🎉 Для группы {group_number} сегодня ({today_ru}) пар нет!"
        await update.message.reply_text(schedule_text)


# Обработчик /week
async def week_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if "group" not in context.user_data or "course" not in context.user_data:
        await update.message.reply_text("Сначала выбери курс и группу с помощью /start.")
        return
    group_number = context.user_data["group"]
    course = context.user_data["course"]
    schedule_text = f"📅 Расписание для группы {group_number} на неделю:\n\n"
    keyboard = []

    for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]:
        day_ru = DAYS_RU.get(day, day.capitalize())
        classes = SCHEDULES[course][group_number].get(day, [])
        schedule_text += f"{day_ru}:\n"
        if classes:
            for class_str in classes:
                curr_build = parse_building(class_str)
                location = f" (корпус {curr_build}, {BUILDINGS.get(curr_build)})" if curr_build else " (место не указано)"
                schedule_text += f"{class_str}{location}\n"
            # Добавляем кнопку "Посмотреть маршрут" для дня с парами
            keyboard.append(
                [InlineKeyboardButton(f"Маршруты на {day_ru}", callback_data=f"route_{course}_{group_number}_{day}")])
        else:
            schedule_text += "Нет пар\n"
        schedule_text += "\n"

    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    await update.message.reply_text(schedule_text, reply_markup=reply_markup)


# Обработчик ошибок
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(f"Update {update} caused error {context.error}")


def main() -> None:
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("schedule", schedule))
    application.add_handler(CommandHandler("week", week_schedule))
    application.add_handler(CallbackQueryHandler(set_course, pattern="^course_[1-6]$"))
    application.add_handler(CallbackQueryHandler(set_group, pattern="^[0-9]{4}$"))
    application.add_handler(CallbackQueryHandler(show_routes, pattern="^route_"))
    application.add_error_handler(error_handler)
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
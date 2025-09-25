from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
import asyncio

router = Router()

# -------------------------
# Состояние пользователей
# -------------------------
user_progress = {}  # user_id: {"current_question": int, "correct_answers": int, "attempts": int}

# -------------------------
# Вопросы теста
# -------------------------
questions = [
    {
        "question": "💰 <b>Предположим, тебе пришла зарплата</b> — что ты сделаешь <b><i>сразу</i></b>? 🔮"
,
        "options": [
            "Спрячу под подушку!🔮",
            "Cразу отложу 10% 💰",
            "Зарплата? Пф.деньги — лишь бумага! ✨",
            "Попрошу кошку решить 🐾"
        ],
        "correct": 1
    },
    {
        "question": "🎨 <b>Предположим, ты решил освоить новое хобби или профессию</b>. "
"Как ты <b><i>реагируешь на первый результат</i></b>? 🔮",
        "options": [
            "Говорю всем, что появился новый гений ✨",
            "Сразу сдаюсь — вдруг слишком сложно ⚡",
            "Я прогрессирую, но путь ещё велик 🔮",
            "Начну с понедельника — и всё получится 🪄"
        ],
        "correct": 2
    },
{
    "question": "💰 <b>Что является первым шагом к здоровым отношениям с деньгами?</b> 🔮",
    "options": [
        "Купить большую копилку! 🐷",
        "Направить энергию в поток ✨",
        "Составить список трат 📜",  # ✅ правильный
        "Попросить у дядюшки 🪄"
    ],
    "correct": 2
},
{
    "question": "💰 <b>Зачем откладывать 10% от дохода сразу?</b> 🔮",
    "options": [
        "Чтоб потом найти их в зимней куртке 🧥",
        "Так делают богатые — надо повторять 💰",
        "Это вклад в будущее 📜",   # ✅ правильный
        "Чтобы было, что тратить ✨"
    ],
    "correct": 2
},
{
    "question":  "⚔️ <b>Какая стратегия помогает эффективно действовать в споре?</b> 🔮",
    "options": [
        "Начать рассказывать анекдоты",
        "Оглушить всех криком 📢",
        "Дослушать и предложить другой путь 🗝️",
        "Развернуться и уйти 🚪"
    ],
    "correct": 2  # вариант 3 — правильный
},{
    "question": "🗣️ <b>Что помогает проявиться в беседе и почувствовать прилив энергии?</b> ✨",
    "options": [
        "Искренний интерес к собеседнику ❤️",
        "Три чашки эспрессо подряд ☕☕☕",
        "Подготовить заранее 50 умных цитат 📜",
        "Все вокруг — твой фан-клуб 🌟"
    ],
    "correct": 0
},



]

# -------------------------
# Отправка вопроса
# -------------------------
async def send_question(message, user_id: int):
    q_idx = user_progress[user_id]["current_question"]
    question = questions[q_idx]["question"]
    options = questions[q_idx]["options"]

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=opt, callback_data=f"answer_{i}")] for i, opt in enumerate(options)]
    )

    user_progress[user_id]["attempts"] = 2
    await message.answer(question, reply_markup=keyboard, parse_mode="HTML")

# -------------------------
# Обработчик перехода к тесту после блока знаний
# -------------------------
@router.callback_query(F.data == "next_part")
async def knowledge_test_intro(callback: CallbackQuery):
    caption = (
        "📜 Отлично! Ты прошёл все карточки знаний.\n\n"
        "Теперь пришло время проверить, насколько ты усвоил материал. "
        "Готов? Нажми кнопку ниже, и мы начнем тест!"
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Готов, начать тест", callback_data="start_test")]
        ]
    )

    await callback.message.answer(caption, reply_markup=keyboard)
    await callback.answer()

# -------------------------
# Начало теста
# -------------------------
@router.callback_query(F.data == "start_test")
async def start_test(callback: CallbackQuery):
    user_id = callback.from_user.id
    user_progress[user_id] = {"current_question": 0, "correct_answers": 0, "attempts": 2}
    await send_question(callback.message, user_id)
    await callback.answer()

# -------------------------
# Обработка ответов
# -------------------------
@router.callback_query(lambda c: c.data.startswith("answer_"))
async def handle_answer(callback: CallbackQuery):
    user_id = callback.from_user.id
    if user_id not in user_progress:
        await callback.answer("Сначала запусти тест.", show_alert=True)
        return

    selected = int(callback.data.split("_")[1])
    progress = user_progress[user_id]

    q_idx = progress["current_question"]
    correct = questions[q_idx]["correct"]

    if selected == correct:
        progress["correct_answers"] += 1
        await callback.message.answer("✔️ <b>Верно!</b> \nТы всё правильно понял, идём дальше.", parse_mode="HTML")
        progress["current_question"] += 1
        await callback.answer()
        await asyncio.sleep(1)
    else:
        progress["attempts"] -= 1
        if progress["attempts"] > 0:
            await callback.message.answer("❌ Даже мудрейшие ошибаются.\n <b>Ещё 1 попытка.</b>", parse_mode="HTML")
            await callback.answer()
            return
        else:
            await callback.message.answer(
                f"❌ А говорят в одну реку не войти дважды...\n"
                f"Правильный ответ: <b>{questions[q_idx]['options'][correct]}</b>",
                parse_mode="HTML"
            )
            progress["current_question"] += 1
            await callback.answer()
            await asyncio.sleep(1)

    # Проверка на конец теста
    if progress["current_question"] < len(questions):
        await send_question(callback.message, user_id)
    else:
        await finish_quiz(callback.message, user_id)

# -------------------------
# Завершение теста
# -------------------------

from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton

async def finish_quiz(message, user_id):
    score = user_progress[user_id]["correct_answers"]
    total = len(questions)

    caption = (
        f"✨ <b>Поздравляю тебя, дорогой друг!</b>\n"
        f"Ты прошёл <b><i>тернистый путь обучения</i></b> и твой результат — <b>{score}/{total}</b> 🏆\n\n"
        "Это заслуживает <b><i>уважения и награды</i></b> 🌟.\n\n"
        "<b>Меркурий благосклонен к тебе</b> ✨, поэтому покажи это послание служителю моего алтаря.\n"
        "Он принесёт тебе всё необходимое для <b><i>ритуала исполнения желаний</i></b> 🔮.\n\n"
        "Скажи, когда будешь <b><i>готов</i></b> 🗝️."
    )
    photo = FSInputFile("media/photo/4(2).jpg")

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔥 Я готов к ритуалу", callback_data="start_ritual")]
        ]
    )

    # отправляем фото с подписью
    await message.answer_photo(photo=photo, caption=caption, parse_mode="HTML", reply_markup=keyboard)

    # очищаем состояние пользователя
    del user_progress[user_id]



@router.callback_query(F.data == "start_ritual")
async def start_ritual(callback: CallbackQuery):
    # Путь к фото ритуала
    photo = FSInputFile("media/photo/fire.jpg")

    # Текст ритуала с дополнениями
    caption = (
        "🔥 <b>Огонь — живая энергия, источник силы, идущий изнутри</b>.\n\n"
        "✨ <b>Результат приходит со временем</b>. Суть ритуала — в <b><i>преодолении трудностей</i></b>, "
        "в способности заглянуть внутрь себя и понять, что <b><i>действительно важно</i></b>.\n\n"
        "🕯 Когда ты окунёшься вглубь своей души и всё осознаешь, <b>увидь то, что хочешь видеть</b> 🔮. "
        "Путь огня откроет дороги от всех страхов и <b>избавит от предрассудков</b>, "
        "<b>осветит путь для новых знаний</b> ✨.\n\n"
        "💫 <b>Этот живой огонь — огонь победы, знания и жизни</b>. Стань им, позволь ему вести тебя, "
        "наполняя энергией, вдохновением и внутренней силой 🔥."

    )

    # Кнопка завершения ритуала
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔥 Я завершил(а) ритуал", callback_data="ritual_done")]
        ]
    )

    await callback.message.answer_photo(
        photo=photo,
        caption=caption,
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await callback.answer()

@router.callback_query(F.data == "ritual_done")
async def finish_ritual(callback: CallbackQuery):
    caption = (
         "✨ Теперь, дорогой друг, я уверен, ты чувствуешь благодарность и полон сил.\n\n"
        "🔥 Перед тобой светит этот огонь. <b>Иди к нему и сам будь им.</b>\n\n"
        "💫 <b>Я верю в тебя.</b>\n\n"
        "🏛 <b>И отныне ты дорогой друг и наш гость в Мандрагоре.</b> Здесь всегда происходит настоящая магия.\n\n"
        "📜 Чтобы быть в курсе всех событий, подписывайся на наш канал:\n"
        "<b>t.me/mandragoracafe</b>\n\n"
        "🙏 <b>И да прибудут с тобой Боги!</b>"
    )

    await callback.message.answer(caption, parse_mode="HTML")
    await callback.answer()

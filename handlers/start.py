from aiogram import Router, F
from aiogram.types import FSInputFile, Message
from aiogram.filters import CommandStart
from keyboards.main import get_start_keyboard

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    photo = FSInputFile('media/photo/start.jpg')
    caption = (
         "🌟 <b>Приветствую тебя, путник</b> возле моего алтаря в <b>Мандрагоре</b>!\n\n"
    "Это поистине чудесное место, чтобы отдохнуть после долгой дороги, "
    "обрести <b>новые силы</b> и обогатиться <b>духовно</b>.\n"
    "Здесь можно даже поговорить с <b>оракулами</b> 🔮, прямо как в Дельфах!\n\n"
    "А я — <b>Меркурий</b>, алхимическая ртуть, без которой невозможно стать <b>золотом</b> "
    "и обрести <b>философский камень</b> 💎.\n"
    "Я знаю многое: <b>искусство торговли</b>, <b>счёта</b> и <b>ораторское искусство</b>.\n"
    "Также я <b>предвижу будущее</b> и <b>провожу души в подземное царство</b>...\n\n"
    "Уверен, мы найдём общий язык, и после обретения тобой моей мудрости все дела пойдут в гору! ⛰️\n\n"
    "<b>Готов ли ты отправиться в путь вместе со мной?</b>"
    )

    # Next Button

    await message.answer_photo(photo, caption=caption, parse_mode='HTML', reply_markup=get_start_keyboard())
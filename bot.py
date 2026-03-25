import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ChatMemberStatus, ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
    ReplyKeyboardRemove,
)
from aiogram.client.default import DefaultBotProperties

TOKEN = "8748262864:AAEM0Nwo3A2sg49GPjKbsyfov36CnkovvC4"
CHANNEL_USERNAME = "@Surxondaryo_HET"
CHANNEL_URL = "https://t.me/Surxondaryo_HET"
ADMIN_ID = 5293927967

logging.basicConfig(level=logging.INFO)

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher(storage=MemoryStorage())


class AppealState(StatesGroup):
    choosing_language = State()
    waiting_for_phone = State()
    waiting_for_rules_accept = State()
    waiting_for_full_name = State()
    waiting_for_appeal_text = State()


def language_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇺🇿 O'zbekcha"), KeyboardButton(text="🇷🇺 Русский")]
        ],
        resize_keyboard=True
    )


def phone_kb(lang: str) -> ReplyKeyboardMarkup:
    if lang == "ru":
        text = "📱 Отправить номер телефона"
    else:
        text = "📱 Telefon raqamini yuborish"

    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=text, request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )


def subscribe_kb(lang: str) -> InlineKeyboardMarkup:
    if lang == "ru":
        channel_text = "📢 Подписаться на канал"
        check_text = "✅ Проверить"
    else:
        channel_text = "📢 Kanalga obuna bo'lish"
        check_text = "✅ Tekshirish"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=channel_text, url=CHANNEL_URL)],
            [InlineKeyboardButton(text=check_text, callback_data="check_sub")]
        ]
    )


def rules_kb(lang: str) -> InlineKeyboardMarkup:
    if lang == "ru":
        text = "✅ Принимаю"
    else:
        text = "✅ Qabul qilaman"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=text, callback_data="accept_rules")]
        ]
    )


def restart_kb(lang: str) -> ReplyKeyboardMarkup:
    if lang == "ru":
        again = "🔁 Новое обращение"
    else:
        again = "🔁 Qayta murojaat"

    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=again)]],
        resize_keyboard=True
    )


def get_text(lang: str, key: str) -> str:
    texts = {
        "uz": {
            "start": "Assalomu alaykum!\n\nTilni tanlang:",
            "subscribe": "❗ Iltimos, avval kanalga obuna bo‘ling.",
            "sub_ok": "✅ Rahmat. Endi telefon raqamingizni yuboring.",
            "ask_phone": "📱 Iltimos, telefon raqamingizni yuboring.",
            "rules": (
                "📜 <b>Botdan foydalanish qoidalari</b>\n\n"
                "1. Shaxsiy ma’lumotlarni qayta ishlashga rozilik: botdan foydalanishni boshlagan foydalanuvchi "
                "o‘z shaxsiy ma’lumotlarini maxfiylik siyosatiga muvofiq qayta ishlashga avtomatik ravishda rozilik beradi.\n\n"
                "2. Behayo so‘zlarni taqiqlash: foydalanuvchilar bot bilan muloqot qilishda behayo so‘z va iboralarni "
                "ishlatmaslik majburiyatini oladilar.\n\n"
                "3. Odob-axloq qoidalariga rioya qilish: foydalanuvchilar umumiy qabul qilingan odob-axloq "
                "me’yorlariga rioya qilishlari kerak.\n\n"
                "4. Noqonuniy harakatlarga taqiq: amaldagi qonunchilikka zid harakatlar taqiqlanadi.\n\n"
                "5. O‘z harakatlari uchun javobgarlik: foydalanuvchilar botdan foydalanishda o‘z harakatlari uchun javobgardirlar."
            ),
            "ask_name": "👤 Iltimos, ism va familiyangizni kiriting.",
            "ask_appeal": "📝 Endi murojaatingizni yozib yuboring.",
            "accepted": "✅ Murojaatingiz qabul qilindi.\n\n👤 Admin bilan bog‘lanish:\n@Surxondaryo_Het_muloqot",
            "not_subscribed": "❌ Siz hali kanalga obuna bo‘lmagansiz.",
            "need_contact": "❗ Iltimos, pastdagi tugma orqali telefon raqamingizni yuboring.",
            "again": "📱 Yangi murojaat uchun telefon raqamingizni yuboring.",
        },
        "ru": {
            "start": "Здравствуйте!\n\nВыберите язык:",
            "subscribe": "❗ Пожалуйста, сначала подпишитесь на канал.",
            "sub_ok": "✅ Спасибо. Теперь отправьте свой номер телефона.",
            "ask_phone": "📱 Пожалуйста, отправьте свой номер телефона.",
            "rules": (
                "📜 <b>Правила использования бота</b>\n\n"
                "1. Начиная пользоваться ботом, пользователь автоматически соглашается на обработку персональных данных.\n\n"
                "2. Запрещается использовать нецензурные слова и выражения.\n\n"
                "3. Необходимо соблюдать нормы этики и уважительно относиться к другим.\n\n"
                "4. Запрещены действия, противоречащие законодательству.\n\n"
                "5. Пользователь несёт ответственность за свои действия."
            ),
            "ask_name": "👤 Пожалуйста, введите имя и фамилию.",
            "ask_appeal": "📝 Теперь напишите ваше обращение.",
            "accepted": "✅ Ваше обращение принято.\n\n👤 Связь с администратором:\n@Surxondaryo_Het_muloqot",
            "not_subscribed": "❌ Вы ещё не подписаны на канал.",
            "need_contact": "❗ Пожалуйста, отправьте номер телефона кнопкой ниже.",
            "again": "📱 Для нового обращения отправьте номер телефона.",
        }
    }
    return texts[lang][key]


async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in {
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        }
    except Exception as e:
        logging.error(f"Subscription check error: {e}")
        return False


@dp.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(AppealState.choosing_language)
    await message.answer(get_text("uz", "start"), reply_markup=language_kb())


@dp.message(AppealState.choosing_language, F.text == "🇺🇿 O'zbekcha")
async def choose_uz(message: Message, state: FSMContext):
    await state.update_data(lang="uz")
    await message.answer(
        get_text("uz", "subscribe"),
        reply_markup=subscribe_kb("uz")
    )


@dp.message(AppealState.choosing_language, F.text == "🇷🇺 Русский")
async def choose_ru(message: Message, state: FSMContext):
    await state.update_data(lang="ru")
    await message.answer(
        get_text("ru", "subscribe"),
        reply_markup=subscribe_kb("ru")
    )


@dp.callback_query(F.data == "check_sub")
async def check_sub_callback(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    if await check_subscription(call.from_user.id):
        await state.set_state(AppealState.waiting_for_phone)
        await call.message.answer(
            get_text(lang, "sub_ok"),
            reply_markup=phone_kb(lang)
        )
        await call.answer()
    else:
        await call.answer(get_text(lang, "not_subscribed"), show_alert=True)


@dp.message(AppealState.waiting_for_phone, F.contact)
async def contact_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    await state.update_data(phone=message.contact.phone_number)
    await state.set_state(AppealState.waiting_for_rules_accept)

    await message.answer(
        get_text(lang, "rules"),
        reply_markup=rules_kb(lang)
    )


@dp.message(AppealState.waiting_for_phone)
async def wrong_phone_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await message.answer(get_text(lang, "need_contact"), reply_markup=phone_kb(lang))


@dp.callback_query(F.data == "accept_rules")
async def accept_rules_handler(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    await state.set_state(AppealState.waiting_for_full_name)
    await call.message.answer(
        get_text(lang, "ask_name"),
        reply_markup=ReplyKeyboardRemove()
    )
    await call.answer()


@dp.message(AppealState.waiting_for_full_name)
async def full_name_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    await state.update_data(full_name=message.text.strip())
    await state.set_state(AppealState.waiting_for_appeal_text)

    await message.answer(get_text(lang, "ask_appeal"))


@dp.message(AppealState.waiting_for_appeal_text)
async def appeal_text_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    full_name = data.get("full_name", "Noma'lum")
    phone = data.get("phone", "Noma'lum")
    appeal_text = message.text.strip()
    user_id = message.from_user.id
    username = message.from_user.username or "yo‘q"

    lang_name = "O'zbekcha" if lang == "uz" else "Русский"

    admin_text = (
        f"📩 <b>Yangi murojaat</b>\n\n"
        f"👤 <b>Ism familiya:</b> {full_name}\n"
        f"📞 <b>Telefon:</b> {phone}\n"
        f"🌐 <b>Til:</b> {lang_name}\n"
        f"🆔 <b>Telegram ID:</b> {user_id}\n"
        f"👤 <b>Username:</b> @{username}\n\n"
        f"📝 <b>Murojaat:</b>\n{appeal_text}"
    )

    await bot.send_message(ADMIN_ID, admin_text)

    await message.answer(
        get_text(lang, "accepted"),
        reply_markup=restart_kb(lang)
    )

    await state.set_state(AppealState.waiting_for_phone)


@dp.message(F.text == "🔁 Qayta murojaat")
async def repeat_uz(message: Message, state: FSMContext):
    await state.update_data(lang="uz")
    await state.set_state(AppealState.waiting_for_phone)
    await message.answer(get_text("uz", "again"), reply_markup=phone_kb("uz"))


@dp.message(F.text == "🔁 Новое обращение")
async def repeat_ru(message: Message, state: FSMContext):
    await state.update_data(lang="ru")
    await state.set_state(AppealState.waiting_for_phone)
    await message.answer(get_text("ru", "again"), reply_markup=phone_kb("ru"))


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
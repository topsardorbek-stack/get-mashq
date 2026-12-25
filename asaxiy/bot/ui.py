"""Telegram tugmalari va callback IDni ajratish."""

from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder


def menyu_tugmalari():

        tugmalar = InlineKeyboardBuilder()

        tugmalar.button(
            text="📚 Kategoriyalar",
            callback_data="kategoriyalar"
        )

        tugmalar.button(
            text="🔍 Qidiruv",
            callback_data="qidiruv"
        )

        tugmalar.button(
            text="🛒 Savat",
            callback_data="savat"
        )

        tugmalar.button(
            text="❤️ Sevimlilar",
            callback_data="sevimlilar"
        )

        tugmalar.button(
            text="📦 Buyurtmalarim",
            callback_data="buyurtmalarim"
        )

        tugmalar.button(
            text="👤 Profilim",
            callback_data="profil"
        )

        tugmalar.button(
            text="🔥 Aksiyalar",
            callback_data="aksiyalar"
        )

        tugmalar.button(
            text="📞 Bog‘lanish",
            callback_data="boglanish"
        )

        tugmalar.adjust(2)

        return tugmalar.as_markup()

async def menyuni_korsat(message: Message) -> None:
    await message.answer(
        "🏪 Asaxiy internet-do‘koniga xush kelibsiz!\n\n"
        "🛍 Mahsulotlarni tanlang va buyurtma bering.\n\n"
        "👇 Kerakli bo‘limni tanlang:",
        reply_markup=menyu_tugmalari()
    )

def callback_id(data: str | None) -> int | None:
    try:
        qiymat = int((data or "").split(":", 1)[1])
    except (IndexError, ValueError):
        return None
    return qiymat if qiymat > 0 else None

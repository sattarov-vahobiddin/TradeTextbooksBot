from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.filters import CommandStart

import database as db
from keyboards import courses_keyboard

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    await db.add_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username or "",
        full_name=message.from_user.full_name or ""
    )

    courses = await db.get_all_courses()

    if not courses:
        await message.answer(
            "👋 Xush kelibsiz!\n\n"
            "Hozirda hech qanday kurs mavjud emas.\n"
            "Tez orada yangi kurslar qo'shiladi! 🔜",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    await message.answer(
        "👋 <b>Xush kelibsiz!</b>\n\n"
        "📈 <b>Trading kurslarimiz</b> bilan professional savdogar bo'ling!\n\n"
        "Quyidagi kurslardan birini tanlang 👇",
        parse_mode="HTML",
        reply_markup=courses_keyboard(courses)
    )


@router.message(F.text.startswith("📚 "))
async def show_course_by_name(message: Message, bot: Bot):
    course_name = message.text.replace("📚 ", "").strip()

    # Kurs nomiga qarab topamiz
    courses = await db.get_all_courses()
    course = next((c for c in courses if c[1] == course_name), None)

    if not course:
        await message.answer("❌ Kurs topilmadi. Iltimos qaytadan tanlang.")
        return

    course_id = course[0]
    lessons = await db.get_lessons_by_course(course_id)

    if not lessons:
        await message.answer(
            f"📚 <b>{course[1]}</b>\n\n"
            "Hozirda bu kursda darsliklar mavjud emas.\n"
            "Tez orada qo'shiladi! 🔜",
            parse_mode="HTML"
        )
        return

    await message.answer(
        f"📚 <b>{course[1]}</b>\n\n"
        f"Jami <b>{len(lessons)}</b> ta darslik mavjud.\n"
        "Darsliklar ketma-ket yuboriladi... ⏳",
        parse_mode="HTML"
    )

    # Barcha darsliklarni ketma-ket yuborish
    for idx, lesson in enumerate(lessons, 1):
        lesson_id, title, file_id, file_type, order_num = lesson
        caption = f"📖 <b>{title}</b>" if title else f"📖 <b>Dars #{idx}</b>"

        try:
            if file_type == "video":
                await message.answer_video(
                    video=file_id,
                    caption=f"{caption}\n\n📚 Kurs: {course[1]}",
                    parse_mode="HTML"
                )
            elif file_type == "document":
                await message.answer_document(
                    document=file_id,
                    caption=f"{caption}\n\n📚 Kurs: {course[1]}",
                    parse_mode="HTML"
                )
        except Exception as e:
            await message.answer(f"❌ {idx}-dars yuborishda xatolik: {e}")

    await message.answer(
        f"✅ <b>{course[1]}</b> kursi barcha darsliklari yuborildi!\n\n"
        "Boshqa kurs tanlash uchun quyidagi tugmalardan foydalaning 👇",
        parse_mode="HTML"
    )

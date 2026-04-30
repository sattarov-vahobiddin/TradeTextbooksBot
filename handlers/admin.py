from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import database as db
from config import ADMIN_IDS
from keyboards import (
    admin_main_keyboard,
    admin_courses_keyboard,
    admin_course_detail_keyboard,
    confirm_delete_keyboard,
    finish_upload_keyboard
)

router = Router()

# ───────────── FSM HOLATLARI ─────────────

class AddCourse(StatesGroup):
    waiting_name = State()
    waiting_files = State()

class Broadcast(StatesGroup):
    waiting_message = State()

class Advertisement(StatesGroup):
    waiting_post = State()

# ───────────── ADMIN FILTRI ─────────────

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

# ───────────── ADMIN PANELI ─────────────

@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    await message.answer(
        "👑 <b>Admin Panel</b>\n\nXush kelibsiz, Admin!",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard()
    )

# ───────────── STATISTIKA ─────────────

@router.message(F.text == "📊 Statistika")
async def statistics(message: Message):
    if not is_admin(message.from_user.id):
        return

    users_count = await db.get_users_count()
    daily_active = await db.get_daily_active_count()
    courses_count = await db.get_courses_count()
    lessons_count = await db.get_lessons_count()

    text = (
        "📊 <b>Bot Statistikasi</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👥 Foydalanuvchilar soni: <b>{users_count}</b>\n"
        f"🟢 Kunlik aktivlar: <b>{daily_active}</b>\n"
        f"📚 Kurslar soni: <b>{courses_count}</b>\n"
        f"🎬 Darsliklar soni: <b>{lessons_count}</b>\n"
        "━━━━━━━━━━━━━━━━━━"
    )
    await message.answer(text, parse_mode="HTML")

# ───────────── BARCHAGA XABAR ─────────────

@router.message(F.text == "📢 Barchaga xabar")
async def broadcast_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer(
        "📢 <b>Barchaga xabar yuborish</b>\n\n"
        "Yubormoqchi bo'lgan xabaringizni yozing yoki media yuboring:\n\n"
        "<i>Bekor qilish uchun /cancel</i>",
        parse_mode="HTML"
    )
    await state.set_state(Broadcast.waiting_message)

# /cancel — Broadcast holatida (BIRINCHI bo'lishi shart!)
@router.message(Broadcast.waiting_message, Command("cancel"))
async def broadcast_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Xabar yuborish bekor qilindi.", reply_markup=admin_main_keyboard())

@router.message(Broadcast.waiting_message)
async def broadcast_send(message: Message, state: FSMContext):
    await state.clear()
    user_ids = await db.get_all_user_ids()
    # Adminning o'zini ro'yxatdan chiqaramiz
    user_ids = [uid for uid in user_ids if uid != message.from_user.id]
    success = 0
    fail = 0

    await message.answer(f"⏳ {len(user_ids)} ta foydalanuvchiga yuborilmoqda...")

    for uid in user_ids:
        try:
            await message.copy_to(uid)
            success += 1
        except Exception:
            fail += 1

    await message.answer(
        f"✅ Xabar yuborildi!\n\n"
        f"✔️ Muvaffaqiyatli: {success}\n"
        f"❌ Yuborilmadi: {fail}"
    )

# ───────────── REKLAMA/POST ─────────────

@router.message(F.text == "📣 Reklama/Post")
async def advert_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer(
        "📣 <b>Reklama/Post yuborish</b>\n\n"
        "Reklama xabarini yuboring (rasm, video, matn — barchasi bo'lishi mumkin):\n\n"
        "<i>Bekor qilish uchun /cancel</i>",
        parse_mode="HTML"
    )
    await state.set_state(Advertisement.waiting_post)

# /cancel — Advertisement holatida (BIRINCHI bo'lishi shart!)
@router.message(Advertisement.waiting_post, Command("cancel"))
async def advert_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Reklama yuborish bekor qilindi.", reply_markup=admin_main_keyboard())

@router.message(Advertisement.waiting_post)
async def advert_send(message: Message, state: FSMContext):
    await state.clear()
    user_ids = await db.get_all_user_ids()
    # Adminning o'zini ro'yxatdan chiqaramiz
    user_ids = [uid for uid in user_ids if uid != message.from_user.id]
    success = 0
    fail = 0

    await message.answer(f"⏳ Reklama {len(user_ids)} ta foydalanuvchiga yuborilmoqda...")

    for uid in user_ids:
        try:
            await message.copy_to(uid)
            success += 1
        except Exception:
            fail += 1

    await message.answer(
        f"✅ Reklama yuborildi!\n\n"
        f"✔️ Muvaffaqiyatli: {success}\n"
        f"❌ Yuborilmadi: {fail}"
    )

# ───────────── KURS QO'SHISH ─────────────

@router.message(F.text == "➕ Kurs qo'shish")
async def add_course_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer(
        "➕ <b>Yangi kurs qo'shish</b>\n\n"
        "Kurs nomini kiriting:\n"
        "<i>Masalan: Aziz Halikov</i>\n\n"
        "<i>Bekor qilish uchun /cancel</i>",
        parse_mode="HTML"
    )
    await state.set_state(AddCourse.waiting_name)

# /cancel — Kurs nomi kutilayotganda
@router.message(AddCourse.waiting_name, Command("cancel"))
async def add_course_name_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Kurs qo'shish bekor qilindi.", reply_markup=admin_main_keyboard())

@router.message(AddCourse.waiting_name)
async def add_course_name(message: Message, state: FSMContext):
    course_name = message.text.strip()
    course_id = await db.add_course(name=course_name)
    await state.update_data(course_id=course_id, course_name=course_name, order_num=0)

    await message.answer(
        f"✅ <b>«{course_name}»</b> kursi yaratildi!\n\n"
        "Endi kursga darsliklarni yuboring:\n"
        "🎬 Video yoki 📄 Fayl (PDF, kitob) yuborishingiz mumkin\n\n"
        "Barcha darsliklarni yuborip bo'lgach 👇 tugmani bosing:",
        parse_mode="HTML",
        reply_markup=finish_upload_keyboard()
    )
    await state.set_state(AddCourse.waiting_files)

# /cancel — Fayllar yuklanayotganda
@router.message(AddCourse.waiting_files, Command("cancel"))
async def add_course_files_cancel(message: Message, state: FSMContext):
    data = await state.get_data()
    course_id = data.get("course_id")
    course_name = data.get("course_name", "Kurs")
    order_num = data.get("order_num", 0)
    await state.clear()

    if order_num == 0 and course_id:
        # Hech narsa yuklanmagan bo'lsa kursni ham o'chiramiz
        await db.delete_course(course_id)
        await message.answer(
            f"❌ Kurs qo'shish bekor qilindi.\n«{course_name}» kursi o'chirildi.",
            reply_markup=admin_main_keyboard()
        )
    else:
        await message.answer(
            f"⚠️ Kurs qo'shish to'xtatildi.\n"
            f"«{course_name}» kursi {order_num} ta darslik bilan saqlandi.",
            reply_markup=admin_main_keyboard()
        )

@router.message(AddCourse.waiting_files, F.video)
async def add_lesson_video(message: Message, state: FSMContext):
    data = await state.get_data()
    course_id = data["course_id"]
    order_num = data.get("order_num", 0) + 1

    file_id = message.video.file_id
    title = message.caption or f"Video dars #{order_num}"

    await db.add_lesson(
        course_id=course_id,
        file_id=file_id,
        file_type="video",
        title=title,
        order_num=order_num
    )
    await state.update_data(order_num=order_num)
    await message.answer(
        f"✅ <b>{order_num}-dars</b> qo'shildi: {title}\n\n"
        "Keyingi darsni yuboring yoki yakunlang 👇",
        parse_mode="HTML",
        reply_markup=finish_upload_keyboard()
    )

@router.message(AddCourse.waiting_files, F.document)
async def add_lesson_document(message: Message, state: FSMContext):
    data = await state.get_data()
    course_id = data["course_id"]
    order_num = data.get("order_num", 0) + 1

    file_id = message.document.file_id
    title = message.caption or message.document.file_name or f"Fayl #{order_num}"

    await db.add_lesson(
        course_id=course_id,
        file_id=file_id,
        file_type="document",
        title=title,
        order_num=order_num
    )
    await state.update_data(order_num=order_num)
    await message.answer(
        f"✅ <b>{order_num}-fayl</b> qo'shildi: {title}\n\n"
        "Keyingi darsni yuboring yoki yakunlang 👇",
        parse_mode="HTML",
        reply_markup=finish_upload_keyboard()
    )

@router.callback_query(F.data == "finish_upload")
async def finish_upload(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    course_name = data.get("course_name", "Kurs")
    order_num = data.get("order_num", 0)
    await state.clear()

    await callback.message.edit_text(
        f"🎉 <b>«{course_name}»</b> kursi muvaffaqiyatli joylashtirildi!\n\n"
        f"📁 Jami {order_num} ta darslik qo'shildi.\n\n"
        "Foydalanuvchilar endi bu kursni ko'rishi mumkin ✅",
        parse_mode="HTML"
    )

# ───────────── KURSLAR RO'YXATI ─────────────

@router.message(F.text == "📋 Kurslar ro'yxati")
async def courses_list(message: Message):
    if not is_admin(message.from_user.id):
        return
    courses = await db.get_all_courses()
    if not courses:
        await message.answer("📋 Hozirda kurslar mavjud emas.")
        return
    await message.answer(
        "📋 <b>Mavjud kurslar:</b>\n\nKurs ustiga bosib batafsil ko'ring:",
        parse_mode="HTML",
        reply_markup=admin_courses_keyboard(courses)
    )

@router.callback_query(F.data == "admin_courses_list")
async def admin_courses_list_cb(callback: CallbackQuery):
    courses = await db.get_all_courses()
    if not courses:
        await callback.message.edit_text("📋 Hozirda kurslar mavjud emas.")
        return
    await callback.message.edit_text(
        "📋 <b>Mavjud kurslar:</b>\n\nKurs ustiga bosib batafsil ko'ring:",
        parse_mode="HTML",
        reply_markup=admin_courses_keyboard(courses)
    )

@router.callback_query(F.data.startswith("admin_course_"))
async def admin_course_detail(callback: CallbackQuery):
    course_id = int(callback.data.split("_")[2])
    course = await db.get_course_by_id(course_id)
    if not course:
        await callback.answer("Kurs topilmadi!", show_alert=True)
        return

    lessons = await db.get_lessons_by_course(course_id)
    text = (
        f"📚 <b>{course[1]}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"📁 Darsliklar soni: {len(lessons)} ta\n"
        f"━━━━━━━━━━━━━━━━\n"
    )
    if not lessons:
        text += "Bu kursda hali darslik yo'q."

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=admin_course_detail_keyboard(course_id, lessons)
    )

# ───────────── O'CHIRISH ─────────────

@router.callback_query(F.data.startswith("del_course_"))
async def confirm_del_course(callback: CallbackQuery):
    course_id = int(callback.data.split("_")[2])
    course = await db.get_course_by_id(course_id)
    if not course:
        await callback.answer("Kurs topilmadi!", show_alert=True)
        return
    await callback.message.edit_text(
        f"⚠️ <b>«{course[1]}»</b> kursini barcha darsliklar bilan o'chirmoqchimisiz?",
        parse_mode="HTML",
        reply_markup=confirm_delete_keyboard("course", course_id)
    )

@router.callback_query(F.data.startswith("del_lesson_"))
async def confirm_del_lesson(callback: CallbackQuery):
    parts = callback.data.split("_")
    lesson_id = int(parts[2])
    course_id = int(parts[3])
    lesson = await db.get_lesson_by_id(lesson_id)
    if not lesson:
        await callback.answer("Darslik topilmadi!", show_alert=True)
        return
    await callback.message.edit_text(
        f"⚠️ <b>«{lesson[2] or 'Darslik'}»</b>ni o'chirmoqchimisiz?",
        parse_mode="HTML",
        reply_markup=confirm_delete_keyboard(f"lesson_{course_id}", lesson_id)
    )

@router.callback_query(F.data.startswith("confirm_del_"))
async def do_delete(callback: CallbackQuery):
    parts = callback.data.split("_")
    target = parts[2]

    if target == "course":
        course_id = int(parts[3])
        course = await db.get_course_by_id(course_id)
        name = course[1] if course else "Kurs"
        await db.delete_course(course_id)
        await callback.answer(f"✅ «{name}» o'chirildi!", show_alert=True)
        courses = await db.get_all_courses()
        if not courses:
            await callback.message.edit_text("📋 Hozirda kurslar mavjud emas.")
        else:
            await callback.message.edit_text(
                "📋 <b>Mavjud kurslar:</b>",
                parse_mode="HTML",
                reply_markup=admin_courses_keyboard(courses)
            )

    elif target == "lesson":
        course_id = int(parts[3])
        lesson_id = int(parts[4])
        await db.delete_lesson(lesson_id)
        await callback.answer("✅ Darslik o'chirildi!", show_alert=True)

        course = await db.get_course_by_id(course_id)
        lessons = await db.get_lessons_by_course(course_id)
        text = (
            f"📚 <b>{course[1]}</b>\n"
            f"📁 Darsliklar soni: {len(lessons)} ta\n"
        )
        await callback.message.edit_text(
            text,
            parse_mode="HTML",
            reply_markup=admin_course_detail_keyboard(course_id, lessons)
        )

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    await callback.message.delete()

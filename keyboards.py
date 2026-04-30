from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton
)

# ───────────── FOYDALANUVCHI KLAVIATURALARI ─────────────

def courses_keyboard(courses: list) -> ReplyKeyboardMarkup:
    """Kurslar ro'yxati - foydalanuvchi panelida (reply keyboard)"""
    buttons = []
    for course in courses:
        course_id, name, _ = course
        buttons.append([KeyboardButton(text=f"📚 {name}")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

# ───────────── ADMIN KLAVIATURALARI ─────────────

def admin_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Statistika")],
            [KeyboardButton(text="📢 Barchaga xabar"), KeyboardButton(text="📣 Reklama/Post")],
            [KeyboardButton(text="➕ Kurs qo'shish"), KeyboardButton(text="📋 Kurslar ro'yxati")],
        ],
        resize_keyboard=True
    )

def admin_courses_keyboard(courses: list) -> InlineKeyboardMarkup:
    """Admin uchun kurslar ro'yxati"""
    buttons = []
    for course in courses:
        course_id, name, _ = course
        buttons.append([
            InlineKeyboardButton(
                text=f"📚 {name}",
                callback_data=f"admin_course_{course_id}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_course_detail_keyboard(course_id: int, lessons: list) -> InlineKeyboardMarkup:
    """Admin kurs ichidagi darslar + o'chirish tugmalari"""
    buttons = []
    for lesson in lessons:
        lesson_id, title, _, file_type, order_num = lesson
        icon = "🎬" if file_type == "video" else "📄"
        label = title if title else f"{icon} Dars #{order_num}"
        buttons.append([
            InlineKeyboardButton(
                text=f"{icon} {label}",
                callback_data=f"view_lesson_{lesson_id}"
            ),
            InlineKeyboardButton(
                text="🗑",
                callback_data=f"del_lesson_{lesson_id}_{course_id}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text="🗑 Kursni o'chirish", callback_data=f"del_course_{course_id}")
    ])
    buttons.append([
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_courses_list")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def confirm_delete_keyboard(target: str, target_id) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha, o'chir", callback_data=f"confirm_del_{target}_{target_id}"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data="admin_courses_list")
        ]
    ])

def finish_upload_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Joylashni yakunlash", callback_data="finish_upload")
    ]])

from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from typing import List, Dict, TypedDict


class ButtonInfoDict(TypedDict):
    button_name: str
    button_callback: str


def get_service_buttons():
    builder = InlineKeyboardBuilder()
    builder.button(text="Download Receipts 🧾", callback_data="download_receipts")
    builder.button(text="Download Results 📄", callback_data="download_results")
    builder.button(text="Get Result Summary 🧾", callback_data="result_summary")
    builder.button(text="Download Courses 📄", callback_data="download_courses")
    builder.button(text="Download_Biodata 🧾", callback_data="download_biodata")
    builder.button(text="Download Admission Forms 📄", callback_data="admission_forms")
    builder.button(text="Pay for Fee Block", callback_data="pay_fee_block")
    builder.button(text="Register Your Courses", callback_data="course_registration")
    builder.adjust(2)
    return builder.as_markup()


def create_button(text: str, callback_data: str):
    builder = InlineKeyboardBuilder()
    builder.button(text=text, callback_data=callback_data)
    return builder.as_markup()


def get_university_buttons(marketer: bool = False):
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Federal University Of Otueke",
        callback_data="university:FUO" if not marketer else "marketer_university:FUO",
    )
    builder.button(
        text="Rivers State University Of Science and Technology",
        callback_data="university:RSU" if not marketer else "marketer_university:RSU",
    )
    builder.adjust(2)
    return builder.as_markup()


def get_edit_university_buttons():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Federal University Of Otueke", callback_data="edit-university:FUO"
    )
    builder.button(
        text="Rivers State University Of Science and Technology",
        callback_data="edit-university:RSU",
    )
    builder.adjust(2)
    return builder.as_markup()


def get_access_buttons():
    builder = InlineKeyboardBuilder()
    builder.button(text="Signup", callback_data="signup:marketer")
    builder.button(text="Login", callback_data="marketer_login")
    builder.adjust(2)
    return builder.as_markup()


def get_withdraw_refresh_buttons(gain_made: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="Withdraw", callback_data=f"withdraw:{gain_made}")
    builder.button(text="Refresh", callback_data="refresh_users")
    builder.adjust(2)
    return builder.as_markup()


def confirm_retry_buttons(gain_made: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="Confirm Pay", callback_data=f"confirm")
    builder.button(text="Edit Details", callback_data=f"withdraw:{gain_made}")
    builder.adjust(2)
    return builder.as_markup()


async def build_payment_buttons(button_infos: List[ButtonInfoDict]):
    builder = InlineKeyboardBuilder()
    for button_info in button_infos:
        builder.button(
            text=button_info["button_name"],
            callback_data=button_info["button_callback"],
        )
    builder.adjust(2)
    return builder.as_markup()


async def edit_login_buttons():
    edit_button_info: List[ButtonInfoDict] = [
        {"button_name": "Confirm Details", "button_callback": "edit-details:confirm"},
        {"button_name": "Edit Details", "button_callback": "edit-details:edit"},
    ]
    edit_buttons = await build_payment_buttons(edit_button_info)
    return edit_buttons


async def edit_choice_buttons():
    edit_choice_info: List[ButtonInfoDict] = [
        {
            "button_name": "Edit University",
            "button_callback": "profile_edit:university",
        },
        {"button_name": "Edit Username", "button_callback": "profile_edit:username"},
        {"button_name": "Edit Password", "button_callback": "profile_edit:password"},
        {"button_name": "Edit Level", "button_callback": "profile_edit:level"},
    ]
    edit_choice_buttons = await build_payment_buttons(edit_choice_info)
    return edit_choice_buttons


async def confirm_edit_more_buttons():
    confirm_edit_more_info: List[ButtonInfoDict] = [
        {
            "button_name": "Confirm",
            "button_callback": "confirm-details",
        },
        {
            "button_name": "Edit More",
            "button_callback": "edit-details:edit",
        },
    ]
    confirm_edit_more_buttons = await build_payment_buttons(confirm_edit_more_info)
    return confirm_edit_more_buttons


async def admin_services_buttons():
    button_info: List[ButtonInfoDict] = [
        {"button_name": "Get All Users", "button_callback": "admin:get_all_users"},
        {
            "button_name": "Get All Paid Users",
            "button_callback": "admin:get_paid_users",
        },
        {
            "button_name": "Get All Marketers",
            "button_callback": "admin:get_all_marketers",
        },
        {
            "button_name": "Get Highest Referrer",
            "button_callback": "admin:get_highest_referer",
        },
        {
            "button_name": "Get Profitable Referrer",
            "button_callback": "admin:get_profitable_referer",
        },
        {
            "button_name": "Get University With Highest Users",
            "button_callback": "admin:get_users_university",
        },
    ]
    admin_service_btns = await build_payment_buttons(button_infos=button_info)
    return admin_service_btns


async def build_check_buttons(
    courses: Dict[str, str | None], selected: set[str] = set([])
):
    builder = InlineKeyboardBuilder()
    for course_id, course_data in courses.items():
        builder.button(
            text=f"{"✅" if course_id in selected else "🔲"} {course_data}",
            callback_data=f"toggle:{course_id}",
        )
    builder.button(text="Done ➡", callback_data="done")
    builder.adjust(1)
    return builder.as_markup()


async def confirm_cancel_course_chosen():
    builder = InlineKeyboardBuilder()
    builder.button(text="Confirm Courses", callback_data="confirm-course:yes")
    builder.button(text="Edit Courses", callback_data="confirm-course:no")
    builder.adjust(2)
    return builder.as_markup()


async def confirm_course_registration():
    builder = InlineKeyboardBuilder()
    builder.button(text="Confirm ✅", callback_data="confirm-reg:yes")
    builder.button(text="Cancel ❌", callback_data="confirm-reg:no")
    builder.adjust(2)
    return builder.as_markup()

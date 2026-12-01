from aiogram import F, Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder

from Data.constants import USEFUL_MATERIALS_BUTTONS

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


async def make_keyboard_for_handler():
    """
    Make keyboard for this specific handler
    :return: specific keyboard
    """
    logger.debug("Making keyboard for useful materials handler!")
    useful_materials_keyboard = InlineKeyboardBuilder()
    for button in USEFUL_MATERIALS_BUTTONS:
        try:
            useful_materials_keyboard.button(text=button[0], url=button[2])
        except IndexError:
            useful_materials_keyboard.button(text=button[0], callback_data=button[1])
    useful_materials_keyboard.adjust(1)
    useful_materials_keyboard = await insert_back_button(kb=useful_materials_keyboard)
    useful_materials_keyboard.adjust(1)
    logger.success("Made keyboard to useful materials handler!")
    return useful_materials_keyboard


@router.callback_query(F.data == "useful_materials")
async def show_useful_materials(call: types.CallbackQuery):
    """
    Showing all useful materials
    :param call: user callback query object
    :return: None
    """
    kb = await make_keyboard_for_handler()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    await call.message.answer("Наша подборка полезных материалов", reply_markup=kb.as_markup(resize_keyboard=True))

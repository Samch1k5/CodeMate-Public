from aiogram import F, Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums.parse_mode import ParseMode

from Data.constants import RECOMENDATIONS_LINKS_BUTTONS

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


async def make_keyboard_for_handler():
    """
    Make keyboard for this specific handler
    :return: specific keyboard
    """
    logger.debug("Making keyboard for recomendations handler")
    recomendations_keyboard = InlineKeyboardBuilder()
    for button in RECOMENDATIONS_LINKS_BUTTONS:
        recomendations_keyboard.button(text=button[0], url=button[1])
    recomendations_keyboard.adjust(1)
    recomendations_keyboard = await insert_back_button(recomendations_keyboard, callback_data="useful_materials")
    recomendations_keyboard.adjust(1)
    logger.success("Made keyboard to recomendations handler!")
    return recomendations_keyboard


@router.callback_query(F.data == 'recomendations')
async def show_list_of_articles(call: types.CallbackQuery):
    """
    Show list of articles about programming tips
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested recommendation articles, handling")
    kb = await make_keyboard_for_handler()
    await call.message.answer(
        f"В этой категории вы сможете посмотреть все статьи с нашими советами и рекомендациями по поводу разработки, "
        f"ведении проектов и всем связанным с IT сферой\n\n"
        f"Конечно на начале нашего проекта с этим ботом статей будет мало, "
        f"но мы будем стараться пополнять его регулярно!",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))

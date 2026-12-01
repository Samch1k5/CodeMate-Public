from aiogram import F, Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums.parse_mode import ParseMode

from Data.constants import CODE_OPTIMISATION_GUIDES

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


async def make_keyboard_for_handler():
    """
    Make keyboard for this specific handler
    :return: specific keyboard
    """
    logger.debug("Making keyboard for optimisation handler")
    guides_keyboard = InlineKeyboardBuilder()
    for button in CODE_OPTIMISATION_GUIDES:
        guides_keyboard.button(text=button[0], url=button[1])
    guides_keyboard.adjust(1)
    guides_keyboard = await insert_back_button(guides_keyboard, callback_data="useful_materials")
    guides_keyboard.adjust(1)
    logger.success("Made keyboard for optimisation guides handler")
    return guides_keyboard


@router.callback_query(F.data == 'optimisation_guides')
async def show_list_of_articles(call: types.CallbackQuery):
    """
    Show list of articles about optimisation tips
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested optimisation guides, handling")
    kb = await make_keyboard_for_handler()
    await call.message.answer(
        f"Приветствую в эксклюзивной подборке советов и гайдов по оптимизации кода, данная подборка будет регулярно "
        f"обновляться и дополняться новыми советами и рассуждениями на определенные темы оптимизации\n\n"
        f"Подборка представляет собой серию из коротких статей где обсуждаются те или иные варианты оптимизации кода\n"
        f"Каждая часть статьи небольшая, чтобы вы успели все проанализировать и не нагружать себя информацией, "
        f"а только после того как вы осознали предыдущую информацию, переходить к следующей части",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))

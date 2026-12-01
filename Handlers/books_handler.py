from aiogram import F, Router, types
from aiogram.utils.markdown import hbold
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums.parse_mode import ParseMode
from aiogram.types import FSInputFile

from loguru import logger

from Data.constants import BOOKS_CATEGORIES_BUTTONS, BOOKS_FILES

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

router = Router()


async def make_keyboard_for_handler():
    """
    Make keyboard for this specific handler
    :return: specific keyboard
    """
    logger.debug("Making keyboard to books handler")
    books_keyboard = InlineKeyboardBuilder()
    for button in BOOKS_CATEGORIES_BUTTONS:
        books_keyboard.button(text=button[0], callback_data=button[1])
    books_keyboard.adjust(1)
    books_keyboard = await insert_back_button(books_keyboard, callback_data="useful_materials")
    books_keyboard.adjust(1)
    logger.success("Made keyboard to books handler!")
    return books_keyboard


@router.callback_query(F.data == 'books')
async def show_list_of_categories(call: types.CallbackQuery):
    """
    Show user list of book categories
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested books library, handling")
    kb = await make_keyboard_for_handler()
    await call.message.answer(
        f"Добро пожаловать в нашу библиотеку где собраны {hbold('лучшие')} по нашему мнению книги!\n"
        f"Выберите {hbold('язык программирования')}, который вы хотите изучить по книге\n"
        f"Не удивляйтесь если книг немного, просто мы выбираем самые лучшие :), в будущем список будет пополняться",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))


@router.callback_query(F.data.startswith('books_category'))
async def show_books(call: types.CallbackQuery):
    """
    Show user books of the specific category
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    logger.debug(f"Sending {call.from_user.id} {call.data.split(':')[-1]} books")
    kb = await insert_back_button()
    book_key = call.data.split(':')[-1]
    await call.message.answer(f'Отправляю топ книг по: {book_key.upper()}')
    for link in BOOKS_FILES.get(book_key, []):
        await call.message.answer(link)
    await call.message.answer(f'Назад?',
                              reply_markup=kb.as_markup(resize_keyboard=True))

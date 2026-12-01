from aiogram import F, Router, types
from aiogram.enums.parse_mode import ParseMode
from aiogram.fsm.context import FSMContext

from Data.states import Searcher

from Utils.other import insert_back_button, formatting_msg_for_searcher
from Utils.get_data import search_error_solutions
from Utils.database_manager import DatabaseManager

router = Router()


@router.callback_query(F.data == 'searcher')
async def ask_for_programming_problem(call: types.CallbackQuery, state: FSMContext):
    """
    Ask user for his specific problem to handle it
    :param call: user callback query object
    :param state: FSM state object
    :return: None
    """
    await call.message.delete()
    kb = await insert_back_button()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    await call.message.answer(
        f"Это умный поисковик который постарается найти решение вашей проблемы в коде, "
        f"бот автоматом просмотрит все популярные форумы и сайты и составит репорт с найденными резуьтатами, "
        f"в конце репорта будет также объяснение ошибки от нейросети\n"
        f"введите вашу ошибку\n\n"
        f"Примеры:\n"
        f"TypeError как решить?\n"
        f"Compilation errors in c#?",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))
    await state.set_state(Searcher.problem)


@router.message(Searcher.problem)
async def handle_problem(message: types.Message):
    """
    Search this problem on habr to handle it
    :param message: user message object
    :return: None
    """
    kb = await insert_back_button()
    msg = await message.answer(f'Ищу...')
    english_results = await search_error_solutions(message.text)
    russian_results = await search_error_solutions(message.text, lang="ru")
    formated_text = await formatting_msg_for_searcher((english_results, russian_results), message.text)
    await msg.edit_text(f'Вот что мне удалось найти:\n\n{str(formated_text)}',
                        reply_markup=kb.as_markup(resize_keyboard=True),
                        parse_mode="Markdown")

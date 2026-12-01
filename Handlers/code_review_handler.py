from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext

from Data.states import CodeReview

from Utils.other import insert_back_button
from Utils.gemini import Gemini
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


@router.callback_query(F.data == 'code_review')
async def ask_for_the_code(call: types.CallbackQuery, state: FSMContext):
    """
    Ask user to get his code for proper function working
    :param call: user callback query object
    :param state: FSM state object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested code review function, handling")
    kb = await insert_back_button()
    await call.message.answer(
        f"Хорошо, отправь кусок кода который ты хочешь улучшить и оптимизировать, "
        f"я все сделаю и скину тебе исправленный код :)",
        reply_markup=kb.as_markup(resize_keyboard=True))
    await state.set_state(CodeReview.code)


@router.message(CodeReview.code)
async def optimize_the_code(message: types.Message, state: FSMContext):
    """
    Optimizing given code
    :param message: user message object
    :param state: FSM state object
    :return: None
    """
    kb = await insert_back_button()
    logger.debug(f"Sending {message.from_user.id} code to gemini...")
    await message.answer("Я думаю...")
    answer = await Gemini().code_optimize(code=message.text)
    await message.answer(f"Вот как можно, по моему мнению, улучшить и оптимизировать код:\n\n{answer}",
                         reply_markup=kb.as_markup(resize_keyboard=True), parse_mode="Markdown")
    await state.clear()

from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext

from Data.states import Mentor

from Utils.other import insert_back_button
from Utils.gemini import Gemini
from Utils.translator import EasyGoogleTranslateAsync
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()
translator = EasyGoogleTranslateAsync()


@router.callback_query(F.data == 'codemate_mentor')
async def ask_for_the_problem(call: types.CallbackQuery, state: FSMContext):
    """
    Ask user for his specific problem in learning programming
    :param call: user callback query object
    :param state: FSM state object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested mentor mode, handling")
    kb = await insert_back_button()
    await call.message.answer(
        f"Привет, это ранняя версия режима преподавателя, так как я сам еще учусь :)\n"
        f"Тем не менее, я готов помочь и разобрать твои проблемы и рассказать что ты можешь сделать, "
        f"чтобы улучшить свои навыки! Но для этого мне надо чтобы ты максимально подробно описал свои проблемы в той "
        f"или иной сфере IT и программирования, я их разберу и помогу тебе!",
        reply_markup=kb.as_markup(resize_keyboard=True))
    await state.set_state(Mentor.problem)


@router.message(Mentor.problem)
async def advise_something(message: types.Message, state: FSMContext):
    """
    Advise something user with gemini
    :param message: user message object
    :param state: FSM state object
    :return: None
    """
    kb = await insert_back_button()
    logger.debug(f"Sending {message.from_user.id} problem to gemini")
    await message.answer("Я думаю...")
    answer = await Gemini().teach(problem=message.text)
    answer = await translator.translate(text_to_translate=answer, target_language="ru")
    await message.answer(f"Итак, я подумал, вот мои советы:\n\n{answer}",
                         reply_markup=kb.as_markup(resize_keyboard=True), parse_mode="Markdown")
    await state.clear()

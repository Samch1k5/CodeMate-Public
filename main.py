# TODO Make design for messages
# TODO Make an exclusive course(Oh, this is a big one, i'll make it later)

import asyncio
import aiofiles
import os
import datetime

from aiogram import Dispatcher, types, F
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.filters import CommandStart, CommandObject
from aiogram.utils.markdown import hbold, hcode
from aiogram.enums.parse_mode import ParseMode
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.utils.deep_linking import decode_payload
from aiogram.fsm.context import FSMContext

from rich import pretty

from loguru import logger

from Data.constants import BOT, SUPPORT_CONTACTS
from Data.config_reader import config
from Data.constants import (ADMIN_TEXT,
                            ADMIN_BUTTONS,
                            MAIN_BUTTONS_WITHOUT_SUB,
                            MAIN_BUTTONS_WITH_SUB,
                            MAIN_TEXT_WITH_SUB,
                            MAIN_TEXT_WITHOUT_SUB,
                            CLAUDE_STANDARD_SYSTEM_PROMPT)
from Data.states import GeminiState

from Utils.gemini import Gemini
from Utils.database_manager import DatabaseManager
from Utils.other import insert_back_button

from Handlers import (
    books_handler,
    recomendations_handler,
    videos_handler,
    optimisation_guides_handler,
    referal_program,
    courses_handler,
    useful_materials_handler,
    subscription_handler,
    code_review_handler,
    teaching_handler,
    stats_handler,
    searcher_handler
)

log_file = open(datetime.datetime.today().strftime("%m%d%Y") + ".log", "w")
log_file.close()
logger.add(datetime.datetime.today().strftime("%m%d%Y") + ".log")
logger.debug("Initializing CodeMate...")

pretty.install()
memory = MemoryStorage()
dispatcher = Dispatcher(storage=memory)
main_keyboard_without_sub = InlineKeyboardBuilder()
main_keyboard_with_sub = InlineKeyboardBuilder()
main_admin_keyboard = InlineKeyboardBuilder()
logger.debug("Preparing keyboards...")
for button in MAIN_BUTTONS_WITHOUT_SUB:
    try:
        main_keyboard_without_sub.button(text=button[0], url=button[2])
    except IndexError:
        main_keyboard_without_sub.button(text=button[0], callback_data=button[1])
for button in MAIN_BUTTONS_WITH_SUB:
    try:
        main_keyboard_with_sub.button(text=button[0], url=button[2])
    except IndexError:
        main_keyboard_with_sub.button(text=button[0], callback_data=button[1])
for button in ADMIN_BUTTONS:
    try:
        main_admin_keyboard.button(text=button[0], url=button[2])
    except IndexError:
        main_admin_keyboard.button(text=button[0], callback_data=button[1])
main_keyboard_without_sub.adjust(1)
main_keyboard_with_sub.adjust(1)
main_admin_keyboard.adjust(1)
dispatcher.include_routers(
    books_handler.router,
    recomendations_handler.router,
    videos_handler.router,
    courses_handler.router,
    subscription_handler.router,
    searcher_handler.router,
    useful_materials_handler.router,
    optimisation_guides_handler.router,
    code_review_handler.router,
    referal_program.router,
    stats_handler.router,
    teaching_handler.router
)
db_manager = DatabaseManager()


@dispatcher.message(CommandStart(deep_link=True))
async def starting_with_ref_link(message: types.Message, command: CommandObject):
    """
    Bot starting function
    :param message: user message object
    :param command: user command object
    :return: None
    """
    args = command.args
    referal_id = decode_payload(args)
    logger.info(f"{message.from_user.id} sent start command to the bot, handling")
    user_info = await db_manager.get_user_info(user_id=message.from_user.id)
    if user_info:
        sub = True if user_info[2] == 1 else False
        sub_date = user_info[3]
        if sub:
            current_date = datetime.datetime.today()
            sub_date = sub_date.split("/")
            sub_datetime = datetime.datetime(int(sub_date[2]), int(sub_date[1]), int(sub_date[0]))
            if current_date >= sub_datetime:
                sub = False
                await db_manager.set_subscription_false(user_id=message.from_user.id)
                await message.answer("У тебя закончилась подписка! Для ее продления нажми на соответствующую "
                                     "кнопку")
    else:
        try:
            result_of_adding = await db_manager.add_new_user_to_the_database(user_id=message.from_user.id,
                                                                             is_ref=True,
                                                                             referal_user_id=int(referal_id))
            result = await db_manager.update_ref_users_count(int(referal_id))
            if not result:
                logger.warning(f"Something went wrong during updating ref users count")
            if result_of_adding is False:
                raise Exception("Received error from database manager while adding new user")
        except Exception as e:
            logger.warning(e)
        sub = False
    await message.answer(text=MAIN_TEXT_WITHOUT_SUB if not sub else MAIN_TEXT_WITH_SUB,
                               parse_mode=ParseMode.HTML,
                               reply_markup=main_keyboard_with_sub.as_markup(resize_keyboard=True)
                               if sub
                               else main_keyboard_without_sub.as_markup(resize_keyboard=True))


@dispatcher.message(CommandStart())
async def starting(message: types.Message, state: FSMContext):
    """
    Bot starting function
    :param message: user message object
    :param state: state object to store data
    :return: None
    """
    logger.info(f"{message.from_user.id} sent start command to the bot, handling")
    user_info = await db_manager.get_user_info(user_id=message.from_user.id)
    if user_info:
        sub = True if user_info[2] == 1 else False
        sub_date = user_info[3]
        if sub:
            current_date = datetime.datetime.today()
            sub_date = sub_date.split("/")
            sub_datetime = datetime.datetime(int(sub_date[2]), int(sub_date[1]), int(sub_date[0]))
            if current_date >= sub_datetime:
                sub = False
                await db_manager.set_subscription_false(user_id=message.from_user.id)
                await message.answer("У тебя закончилась подписка! Для ее продления нажми на соответствующую "
                                     "кнопку")
    else:
        try:
            result_of_adding = await db_manager.add_new_user_to_the_database(message.from_user.id)
            if result_of_adding is False:
                raise Exception("Received error from database manager while adding new user")
        except Exception as e:
            logger.warning(e)
        sub = False
    admin = config.admin_id is not None and message.from_user.id == config.admin_id
    if not admin:
        await message.answer(text=MAIN_TEXT_WITHOUT_SUB if not sub else MAIN_TEXT_WITH_SUB,
                                   parse_mode=ParseMode.HTML,
                                   reply_markup=main_keyboard_with_sub.as_markup(resize_keyboard=True)
                                   if sub
                                   else main_keyboard_without_sub.as_markup(resize_keyboard=True))
    else:
        await message.answer(text=ADMIN_TEXT,
                                   parse_mode=ParseMode.HTML,
                                   reply_markup=main_admin_keyboard.as_markup(resize_keyboard=True))
    await state.clear()


@dispatcher.callback_query(F.data == 'back')
async def starting(call: types.CallbackQuery, state: FSMContext):
    """
    Bot starting function
    :param call: user callback query object
    :return: None
    """
    logger.info(f"{call.from_user.id} uses back button to go to the menu, handling")
    user_info = await db_manager.get_user_info(user_id=call.from_user.id)
    await call.message.delete()
    if user_info:
        sub = True if user_info[2] == 1 else False
        sub_date = user_info[3]
        if sub:
            current_date = datetime.datetime.today()
            sub_date = sub_date.split("/")
            sub_datetime = datetime.datetime(int(sub_date[2]), int(sub_date[1]), int(sub_date[0]))
            if current_date >= sub_datetime:
                sub = False
                await db_manager.set_subscription_false(user_id=call.from_user.id)
                await call.message.answer("У тебя закончилась подписка! Для ее продления нажми на соответствующую "
                                          "кнопку")
    else:
        try:
            result_of_adding = await db_manager.add_new_user_to_the_database(call.from_user.id)
            if result_of_adding is False:
                raise Exception("Received error from database manager while adding new user")
        except Exception as e:
            logger.warning(e)
        sub = False
    admin = config.admin_id is not None and call.from_user.id == config.admin_id
    if not admin:
        await call.message.answer(text=MAIN_TEXT_WITHOUT_SUB if not sub else MAIN_TEXT_WITH_SUB,
                                        parse_mode=ParseMode.HTML,
                                        reply_markup=main_keyboard_with_sub.as_markup(resize_keyboard=True)
                                        if sub
                                        else main_keyboard_without_sub.as_markup(resize_keyboard=True))
    else:
        await call.message.answer(text=ADMIN_TEXT,
                                        parse_mode=ParseMode.HTML,
                                        reply_markup=main_admin_keyboard.as_markup(resize_keyboard=True))
    await state.clear()


@dispatcher.callback_query(F.data == 'support')
async def support_contacts(call: types.CallbackQuery):
    """
    Sending support contacts
    :param call: user callback query object
    :return: None
    """
    kb = await insert_back_button()
    await call.message.delete()
    logger.info(f"User {call.from_user.id} requested support contacts")
    msg = ""
    for contact in SUPPORT_CONTACTS:
        msg += f"{contact[0]}({contact[1]}): {contact[2]}\n"
    if not msg:
        msg = "Контакты поддержки не настроены."
    await call.message.answer(msg, reply_markup=kb.as_markup(resize_keyboard=True))


@dispatcher.callback_query(F.data == 'paid_functions')
async def show_list_of_paid_functions(call: types.CallbackQuery):
    """
    Sending support contacts
    :param call: user callback query object
    :return: None
    """
    kb = InlineKeyboardBuilder()
    kb.button(text='💸КУПИТЬ ПОДПИСКУ', callback_data='sub')
    kb = await insert_back_button(kb)
    logger.info(f"User {call.from_user.id} requested to see paid functions list")
    msg = (
        f"Конечно, бесплатная версия дает много материалов и функций для программистов и новичков, "
        f"но если вы купите подписку, вы буквально будете использовать {hbold('CodeMate на 200%')}\n\n"
        f"{hcode('1. Функция улучшения и оптимизации своего кода')}\n"
        f"{hcode('2. Подборка оригинальных идей для пет-проектов, которые вы не найдете нигде')}\n"
        f"{hcode('3. Подборка интересных задач для каждого условного уровня программиста')}\n"
        f"{hcode('4. Эксклюзивная подборка гайдов по оптимизации вашего кода на разных языках')}\n"
        f"{hcode('5. Написание популярных концепций в программировании, на которых стоят большие и знаменитые приложения')}\n"
        f"{hcode('6. Функция ментора CodeMate, который укажет на ваши ошибки в IT и как их можно решить, в целом - помощь в вашем пути')}\n"
        f"{hcode('7. Разжеванная и реальная информация о карьерных возможностях программиста в разных странах на данный момент')}\n"
        f"{hcode('8. Постоянные обновления уже существующих функций которые описаны выше, а также добавление новых функций!')}\n\n"
        f"{hbold('На данный момент планируется добавить интеграцию IDE и редакторов кода в бота, вы сможете управлять вашими проектами и анализировать код прямо через бота!')}\n\n"
    )
    await call.message.answer(msg, reply_markup=kb.as_markup(resize_keyboard=True), parse_mode=ParseMode.HTML)


@dispatcher.callback_query(F.data == 'gemini_info')
async def show_list_of_paid_functions(call: types.CallbackQuery, state: FSMContext):
    """
    Sending info about neural network
    :param call: user callback query object
    :param state: state object to store data
    :return: None
    """
    kb = await insert_back_button()
    logger.info(f"User {call.from_user.id} requested to see gemini info")
    await call.message.answer("Отправьте ваш запрос нейросети, "
                              "он ответит вам сразу же)", reply_markup=kb.as_markup(resize_keyboard=True))
    await state.set_state(GeminiState.prompt)


@dispatcher.message(GeminiState.prompt)
async def answer_question(message: types.Message):
    """
    Answer user question with gemini
    :param message: user message object
    :return: None
    """
    # user_info = await db_manager.get_user_info(user_id=message.from_user.id)
    kb = await insert_back_button()
    await db_manager.add_count_to_function("gemini")
    # if user_info:
    #     sub = True if user_info[2] == 1 else False
    # else:
    #     sub = False
    logger.info("User requested an AI response")
    # if sub:
    await message.answer("CodeMate думает...")
    answer = await Gemini().ask(prompt=message.text, system_prompt=CLAUDE_STANDARD_SYSTEM_PROMPT, language="ru")
    await message.answer(answer, reply_markup=kb.as_markup(resize_keyboard=True), parse_mode="Markdown")
    # else:
    #     await message.answer("Функция нейросети в CodeMate неактивна, так как у вас не куплена подписка, извините",
    #                          reply_markup=kb.as_markup(resize_keyboard=True))


@dispatcher.callback_query(F.data == "sponsorship")
async def sponsorship_info(call: types.CallbackQuery):
    kb = await insert_back_button()
    logger.debug("User request to see sponsorship info")
    await call.message.answer("Предложения по развитию проекта можно отправлять через GitHub.", reply_markup=kb.as_markup())


if __name__ == '__main__':
    async def main():
        logger.success("CodeMate initialized!")
        await db_manager.initialize()
        await dispatcher.start_polling(BOT, skip_updates=False)


    asyncio.run(main())

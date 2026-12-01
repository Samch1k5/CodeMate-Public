import random

from aiogram import F, Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums.parse_mode import ParseMode

from Utils.other import insert_back_button, inflect_with_num
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


@router.callback_query(F.data == 'referal_program')
async def show_referal_information(call: types.CallbackQuery):
    """
    Show list of articles about programming tips
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    logger.debug(f"{call.from_user.id} requested referal program information, handling")
    kb = await insert_back_button()
    db_manager = DatabaseManager()
    user_info = await db_manager.get_user_info(call.from_user.id)
    try:
        form_of_the_word = await inflect_with_num(user_info[5], ("человек", "людей", "человека"))
    except TypeError as e:
        await call.message.answer("Прооизошла ошибка, попробуйте снова")
        logger.warning(f"Can't use user info for {call.from_user.id}: {e}")
        return
    await call.message.answer(
        f"У вас есть возможность получить платную подписку на бота по истечению бета-теста совершенно бесплатно!\n"
        f"Если вы пригласите двух друзей на этот бета-тест, то вы автоматически получите платную подписку по истечению "
        f"бета теста :)\n"
        f"Просим вас не приглашать людей, которые при этом не будут использовать каким либо образом бота, "
        f"не надо приглашать \"мертвую\" аудиторию\n\n"
        f"На данный момент вы пригласили {user_info[5]} {form_of_the_word}\n\n"
        f"Ваша реферальная ссылка: {user_info[6]}\n\n",
        # f"Внимание! Рефералами считаются только те, кто купили подписку, если вы пригласили человека, "
        # f"но счетчик не обновился, значит он не купил подписку",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))
    if int(user_info[5]) >= 2:
        if not bool(user_info[4]):
            logger.info("User get 2 referals, hadnling free subscription")
            await db_manager.set_subscription_true(user_id=call.from_user.id)
            await call.message.answer("Воу! У тебя получилось пригласить двух друзей, поздравляю\n\n"
                                      "Взамен ты получаешь бесплатную подписку на 1 месяц, "
                                      "подписка будет выдана по окончании бета теста, следите за новостями проекта :)",
                                      reply_markup=kb.as_markup(resize_keyboard=True))

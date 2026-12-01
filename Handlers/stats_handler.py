import random

import datetime

from aiogram import F, Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums.parse_mode import ParseMode
from aiogram.utils.markdown import hbold

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

from Data.constants import FUNCTIONS_CALLBACK_LIST
from Data.config_reader import config

from loguru import logger

router = Router()


@router.callback_query(F.data == 'statistic')
async def show_admin_statistics(call: types.CallbackQuery):
    """
    Show list of articles about programming tips
    :param call: user callback query object
    :return: None
    """
    if config.admin_id is None or call.from_user.id != config.admin_id:
        await call.answer("Access denied", show_alert=True)
        return
    await call.message.delete()
    logger.debug(f"{call.from_user.id} requested statistic information, handling")
    msg = await call.message.answer("Загружаю статистику...")
    kb = await insert_back_button()
    db_manager = DatabaseManager()
    stats = await db_manager.count_stats_information()
    await msg.delete()
    function_stats_msg = f""
    function_name_index = 0
    try:
        for function_count in stats[5:]:
            function_name = FUNCTIONS_CALLBACK_LIST[function_name_index]
            function_stats_msg += f"{function_name}: {function_count}\n"
            function_name_index += 1
    except TypeError as e:
        logger.warning(f"There is TypeError with statistic: {e}")
        await call.message.answer("Произошла ошибка в функции статистики",
                                  reply_markup=kb.as_markup(resize_keyboard=True))
        return
    await call.message.answer(f"{hbold('СТАТИСТИКА')}\n\n"
                              f"Активные челы: {stats[0]}\n"
                              f"Нон активные челы: {stats[1]}\n"
                              f"Всего челов: {stats[0] + stats[1]}\n"
                              f"Количество людей которые получат подписку по истечению бета теста: {stats[4]}\n\n"
                              f"{hbold('ИСПОЛЬЗУЕМЫЕ ФУНКЦИИ')}\n\n"
                              f"{function_stats_msg}\n\n"
                              f"{hbold('РЕФЕРАЛЬНАЯ ПРОГРАММА')}\n\n"
                              f"Рефералы: {stats[2]}\n"
                              f"Количество людей которые перешли по реферальным ссылкам: {stats[3]}",
                              parse_mode=ParseMode.HTML,
                              reply_markup=kb.as_markup(resize_keyboard=True))

from __future__ import annotations

from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.utils.deep_linking import create_start_link

from Data.constants import BOT
from Data.constants import CLAUDE_SEARCHER_PROMPT

from Utils.gemini import Gemini

from loguru import logger

import sys

from typing import Tuple


async def formatting_msg_for_searcher(source, error) -> str:
    """
    Format message for searcher "get data" function
    :param source: source message without formatting
    :param error: error message
    :return: result message
    """
    logger.debug("Formatting message for searcher...")
    msg = "Английские ссылки с решениями\n\n"
    for url in source[0]:
        msg += f"{source[0].index(url) + 1}: {url}\n"
    msg += "\n"
    msg += "Русские ссылки с решениями\n\n"
    for url in source[1]:
        msg += f"{source[1].index(url) + 1}: {url}\n"
    msg += "\n"
    gemini = Gemini()
    gemini_answer = await gemini.ask(system_prompt=CLAUDE_SEARCHER_PROMPT, prompt=f"{error}\n\nРасскажи что это за "
                                                                                  f"ошибка и как ее можно решить",
                                     language="ru")
    msg += "Ответ нейросети\n\n"
    msg += f"{gemini_answer}"
    logger.success("Formatted")
    return msg


async def insert_back_button(kb: InlineKeyboardBuilder | None = None,
                             callback_data: str | None = None,
                             text: str | None = None,
                             reply_type: bool | None = False) -> InlineKeyboardBuilder | ReplyKeyboardBuilder:
    """
    Adding back button to the existing keyboard or create empty keyboard with back button
    :param kb: existing keyboard
    :param callback_data: prefered callback data
    :param text: prefered text of the button
    :param reply_type: specify if you want reply keyboard instead of inline keyboard
    :return: InlineKeyboardBuilder or ReplyKeyboardBuilder object
    """
    logger.debug("Inserting back button...")
    if kb:
        kb.button(text=text if text else "🔙Назад", callback_data=callback_data if callback_data else "back")
        kb.adjust(1)
        logger.success("Inserted!")
        return kb
    kb_builder = InlineKeyboardBuilder() if not reply_type else ReplyKeyboardBuilder()
    kb_builder.button(text=text if text else "🔙Назад", callback_data=callback_data if callback_data else "back")
    logger.success("Inserted!")
    return kb_builder


async def create_ref_link(client_telegram_id):
    link = await create_start_link(BOT, str(client_telegram_id), encode=True)

    return link


async def inflect_with_num(
        number: int, forms: Tuple[LiteralString, LiteralString, LiteralString]
) -> str:
    """В русском языке есть особенность, что идущее перед словом число
    может его в корни изменить.
    Например: 1 год, 2 года, 3 года, 4 года, 5 лет. Формы у групп 1,
    2-4, 5-10 отличается. В промежутке с 10 до 20 будут идти именно «лета».
    А после результат будет зависеть от цифры в разряде единиц.
    И так повторяется с каждой сотней.
    Для удобства восприятия назовём группы цифрами:
        1. Для единицы (1).
        2. Единица 0, от 5 до 9 и от 10 до 20 включительно.
        3. Единицы от 2 до 4 включительно.
    Массив forms принимает формы в том же порядке.
    :param number: Число, предшествующее слову
    :param forms: Три заданные формы исчисляемого слова
    :return: resulted form
    """

    units = number % 10
    tens = number % 100 - units
    if tens == 10 or units >= 5 or units == 0:
        needed_form = 1
    elif units > 1:
        needed_form = 2
    else:
        needed_form = 0
    return forms[needed_form]

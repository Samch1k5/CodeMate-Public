from aiogram import F, Router, types
from aiogram.utils.markdown import hpre
from aiogram.enums.parse_mode import ParseMode

from Data.constants import COURSES_LINKS

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


@router.callback_query(F.data == 'courses')
async def show_list_of_courses(call: types.CallbackQuery):
    """
    Show list of courses on every supported language
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested courses list, handling")
    kb = await insert_back_button(callback_data="useful_materials")
    msg = ""
    for language in COURSES_LINKS:
        msg += f'{hpre(str(language).upper())}'
        for link in COURSES_LINKS[language]:
            msg += f"\n{link}"
    await call.message.answer(
        f"Ссылки на самые лучшие и актуальные курсы по разным языкам программирования!\n"
        f"Будьте готовы что некоторые хорошие курсы будут на английском языке\n"
        f"Если вы из РФ, то для покупки курса вам нужен посредник которого вы сможете найти на plati.market, "
        f"но будьте аккуратны! Вас могут обмануть, смотрите на отзывы\n"
        f"Эти курсы действительно могут помочь стать вам профессионалом в той или иной области\n"
        f"Курсы подобраны специально только на Udemy "
        f"потому что мы считаем что там курсы стоят недорого и при этом они весьма содержательные\n\n"
        f"{msg}",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))

from aiogram import F, Router, types
from aiogram.utils.markdown import hbold, hpre
from aiogram.enums.parse_mode import ParseMode

from Data.constants import VIDEOS_LINKS

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

from loguru import logger

router = Router()


@router.callback_query(F.data == 'videos')
async def show_list_of_tutorials(call: types.CallbackQuery):
    """
    Show list of free video tutorials on every supported language
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    db_manager = DatabaseManager()
    await db_manager.add_count_to_function(call.data)
    logger.debug(f"{call.from_user.id} requested list of tutorials, handling")
    kb = await insert_back_button(callback_data="useful_materials")
    msg = ""
    for language in VIDEOS_LINKS:
        msg += f'{hpre(str(language).upper())}'
        for link in VIDEOS_LINKS[language]:
            msg += f"\n{link}"
    await call.message.answer(
        f"Ссылки на туториалы по разным языкам программирования!\n"
        f"Ссылки идут в порядке {hbold('актуальности')}, "
        f"т.е самая первая ссылка в списке это самый новый туториал на данный момент\n"
        f"Да, некоторые туториалы могли устареть, но за то вы получаете эти знания совершенно бесплатно, "
        f"если есть желание получить более актуальные знания перейдите в категорию 'платные курсы'\n\n"
        f"{msg}",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True))

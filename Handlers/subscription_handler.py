from aiogram import F, Router, types
from aiogram.utils.markdown import hbold, hitalic, hcode
from aiogram.enums.parse_mode import ParseMode
from aiogram.types.input_file import FSInputFile
from pathlib import Path

from loguru import logger

from Data.constants import BOT, PRICE
from Data.config_reader import config

from Utils.other import insert_back_button
from Utils.database_manager import DatabaseManager

router = Router()


@router.callback_query(F.data == 'sub')
async def show_subscription_info(call: types.CallbackQuery):
    """
    Show user list of book categories
    :param call: user callback query object
    :return: None
    """
    await call.message.delete()
    logger.debug(f"{call.from_user.id} requested sub info, handling")
    kb = await insert_back_button()
    await call.message.answer(
        f"Пока {hitalic('бесплатная версия CodeMate')} "
        f"уже дает вам тонну функций для изучения и помощи в программировании, "
        f"{hbold('платная версия')} увеличивает возможности CodeMate до 200%!\n\n"
        f"В {hbold('платной версии CodeMate')} вам будут доступны:\n\n"
        f"{hcode('1. Функция улучшения и оптимизации своего кода')}\n"
        f"{hcode('2. Подборка оригинальных идей для пет-проектов, которые вы не найдете нигде')}\n"
        f"{hcode('3. Подборка интересных задач для каждого условного уровня программиста')}\n"
        f"{hcode('4. Эксклюзивная подборка гайдов по оптимизации вашего кода на разных языках')}\n"
        f"{hcode('5. Написание популярных концепций в программировании, на которых стоят большие и знаменитые приложения')}\n"
        f"{hcode('6. Функция ментора CodeMate, который укажет на ваши ошибки в IT и как их можно решить, в целом - помощь в вашем пути')}\n"
        f"{hcode('7. Разжеванная и реальная информация о карьерных возможностях программиста в разных странах на данный момент')}\n"
        f"{hcode('8. Постоянные обновления уже существующих функций которые описаны выше, а также добавление новых функций!')}\n\n"
        f"{hbold('На данный момент планируется добавить интеграцию IDE и редакторов кода в бота, вы сможете управлять вашими проектами и анализировать код прямо через бота!')}\n\n"
        f"Подписка стоит всего {hbold('299₽!')}\n\n"
        f"Подписка не продлевается автоматически.\n"
        f"Покупая подписку вы соглашаетесь с офертой которая будет отправлена ниже",
        parse_mode=ParseMode.HTML,
        reply_markup=kb.as_markup(resize_keyboard=True)
    )
    if not config.offer_path or not Path(config.offer_path).is_file():
        await call.message.answer("Платежи отключены в демонстрационной версии.")
        return
    await call.message.answer_document(document=FSInputFile(path=config.offer_path))
    await BOT.send_invoice(
        call.message.chat.id,
        title="CodeMate Premium",
        description="Подписка на нашего бота, увеличивающая его полезность на 200%!",
        provider_token=config.payment_token.get_secret_value(),
        currency='rub',
        is_flexible=False,
        prices=[PRICE],
        start_parameter='code-mate-premium',
        payload='code-mate-premium'
    )


@router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: types.PreCheckoutQuery):
    valid = (bool(config.offer_path and Path(config.offer_path).is_file())
             and pre_checkout_query.invoice_payload == "code-mate-premium"
             and pre_checkout_query.currency.upper() == "RUB"
             and pre_checkout_query.total_amount == PRICE.amount)
    if valid:
        await pre_checkout_query.answer(ok=True)
    else:
        await pre_checkout_query.answer(ok=False, error_message="Payment is unavailable or invalid.")


@router.message(F.successful_payment)
async def process_successful_payment(message: types.Message):
    payment = message.successful_payment
    if (payment is None or payment.invoice_payload != "code-mate-premium"
            or payment.currency.upper() != "RUB" or payment.total_amount != PRICE.amount):
        return
    kb = await insert_back_button(text="🔙Вернуться в новое меню")
    await message.answer("Теперь ты являешься владельцем CodeMate Premium на месяц, "
                         "мы не подведем!\n\n"
                         "Кстати у тебя там в меню перестройка, проверь новые функции)",
                         reply_markup=kb.as_markup(resize_keyboard=True))
    logger.success(f"User {message.from_user.id} bought subscription for 1 month")
    db_manager = DatabaseManager()
    try:
        result = await db_manager.set_subscription_true(user_id=message.from_user.id)
    except Exception as e:
        result = False
        logger.warning(f"There is error with setting subscription: {e}")
    if not result:
        await message.answer("Произошла некая ошибка при выставлении подписки, не отчаивайтесь, мы вам поможем!\n\n"
                             "Обратитесь к администратору бота.")

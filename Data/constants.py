from aiogram import Bot
from aiogram import types
from aiogram.utils.markdown import hbold

from anthropic import AsyncAnthropic

from Data.config_reader import config

BOT = Bot(token=config.bot_token.get_secret_value())  # Bot object constant

PRICE = types.LabeledPrice(label='CodeMatePremium', amount=29900)

SUPPORT_CONTACTS = []

FUNCTIONS_CALLBACK_LIST = ["code_review", "searcher", "optimisation_guides", "codemate_mentor",
                           "useful_materials", "recomendations",
                           "books", "videos", "courses", "gemini"]

USEFUL_MATERIALS_BUTTONS = [
    ('🛡️КИБЕРБЕЗОПАСНОСТЬ', 'security',
     'https://telegra.ph/Polnoe-Rukovodstvo-po-Kiberbezopasnosti-Sovety-i-Rekomendacii-07-27'),
    ('🤔СОВЕТЫ И РЕКОМЕНДАЦИИ', 'recomendations'),
    ('📚КНИГИ', 'books'),
    ('📹ВИДЕО-ТУТОРИАЛЫ', 'videos'),
    ('🔒ПЛАТНЫЕ КУРСЫ', 'courses'),
    ('🛠️БАЗОВЫЕ КОНЦЕПЦИИ', 'concepts', 'https://telegra.ph/Glavnye-koncepcii-programmirovaniya-01-27'),
    ('⚖️АЛГОРИТМЫ', 'algorithms', 'https://telegra.ph/Algoritmy-v-programmirovanii-kotorye-dolzhen-znat-kazhdyj-01-28'),
    ('👔Карьерные возможности', 'programmer_career',
     'https://telegra.ph/Karernye-vozmozhnosti-programmista-v-nyneshnee-vremya-05-30'),
    ('💰МОНЕТИЗАЦИЯ', 'monetisation', 'https://telegra.ph/KAK-MONETIZIROVAT-PROGRAMMIROVANIE-01-28'),
    ('🧐Популярные концепции', 'progs', 'https://telegra.ph/Razbor-populyarnyh-koncepcij-v-programmirovanii-na-kotoryh-'
                                       'stoyat-znamenitye-prilozheniya-06-01'),
    ('🤓Гайды по оптимизации кода', 'optimisation_guides'),
    ('💡Оригинальные идеи для портфолио', 'pet_projects', 'https://telegra.ph/Originalnye-idei-dlya-pet-proektov-06-01'),
    ('🧠Подборки задач для каждого уровня', 'problems',
     'https://telegra.ph/Podborka-interesnyh-zadach-na-LeetCode-i-CodeWars-dlya-kazhdogo-urovnya-06-01')
]

ADMIN_BUTTONS = [
    ('🔧ТЕХПОДДЕРЖКА', 'support'),
    ('💰ЗАРАБОТОК С ПОМОЩЬЮ БОТА?', 'sponsorship'),
    ('📊СТАТИСТИКА БОТА', 'statistic'),
    ('❓РЕФЕРАЛЬНАЯ ПРОГРАММА', 'referal_program'),
    ('📈Улучшить ваш код', 'code_review'),
    ('💼CodeMate - учитель', 'codemate_mentor'),
    ('🤖Нейросеть', 'gemini_info'),
    ('🔎УМНЫЙ ПОИСКОВИК', 'searcher'),
    ('🧩ПОЛЕЗНЫЕ МАТЕРИАЛЫ', 'useful_materials'),
]

# MAIN_BUTTONS_WITHOUT_SUB = [
#     ('🔧ТЕХПОДДЕРЖКА', 'support'),
#     ('💸КУПИТЬ ПОДПИСКУ', 'sub'),
#     ('❓ПОЛУЧИТЬ ПОДПИСКУ БЕСПЛАТНО', 'referal_program'),
#     ('🛡️СПИСОК ПЛАТНЫХ ФУНКЦИЙ', 'paid_functions'),
#     ('💰МОНЕТИЗАЦИЯ', 'monetisation',
#      'https://telegra.ph/KAK-MONETIZIROVAT-PROGRAMMIROVANIE-01-28'),
#     # ('🔎УМНЫЙ ПОИСКОВИК', 'searcher'),
#     ('🧩ПОЛЕЗНЫЕ МАТЕРИАЛЫ', 'useful_materials'),
#     ('🛠️БАЗОВЫЕ КОНЦЕПЦИИ', 'concepts',
#      'https://telegra.ph/Glavnye-koncepcii-programmirovaniya-01-27'),
#     ('⚖️АЛГОРИТМЫ', 'algorithms',
#      'https://telegra.ph/Algoritmy-v-programmirovanii-kotorye-dolzhen-znat-kazhdyj-01-28')
# ]

MAIN_BUTTONS_WITHOUT_SUB = [
    ('🔧ТЕХПОДДЕРЖКА', 'support'),
    ('💰ЗАРАБОТОК С ПОМОЩЬЮ БОТА?', 'sponsorship'),
    ('❓РЕФЕРАЛЬНАЯ ПРОГРАММА', 'referal_program'),
    ('📈Улучшить ваш код', 'code_review'),
    ('🤓Гайды по оптимизации кода', 'optimisation_guides'),
    ('💼CodeMate - учитель', 'codemate_mentor'),
    ('🔎УМНЫЙ ПОИСКОВИК', 'searcher'),
    ('🤖Нейросеть', 'gemini_info'),
    ('🧩ПОЛЕЗНЫЕ МАТЕРИАЛЫ', 'useful_materials'),
]

MAIN_BUTTONS_WITH_SUB = [
    ('🔧ТЕХПОДДЕРЖКА', 'support'),
    ('📈Улучшить ваш код', 'code_review'),
    ('🤓Гайды по оптимизации кода', 'optimisation_guides'),
    ('💼Превратить CodeMate в персонального преподавателя', 'codemate_mentor'),
    ('🔎УМНЫЙ ПОИСКОВИК', 'searcher'),
    ('🤖Нейросеть', 'gemini_info'),
    ('🧩ПОЛЕЗНЫЕ МАТЕРИАЛЫ', 'useful_materials'),
]

# MAIN_TEXT_WITHOUT_SUB = (f"Приветствую, меня зовут {hbold('CodeMate')}!\n"
#                          f"Я помогу тебе начать {hbold('учиться программированию')}\n"
#                          f"Предоставлю {hbold('полезный софт')} для тебя\n"
#                          f"Дам {hbold('рекомендации и советы')}\n"
#                          f"Помогу {hbold('решать ошибки')} в коде\n"
#                          f"А также покажу способы с помощью которых ты сможешь "
#                          f"{hbold('зарабатывать на своем умении программировать!')}\n"
#                          f"Ниже ты можешь выбрать любой интересный тебе блок\n\n"
#                          f"У тебя не куплена подписка, функции бота урезаны"
#                          )
ADMIN_TEXT = (f"Привет, админ! Это {hbold('CodeMate')}")
MAIN_TEXT_WITHOUT_SUB = (f"Приветствую, меня зовут {hbold('CodeMate')}!\n"
                         f"Я помогу тебе начать {hbold('учиться программированию')}\n"
                         f"Бот находится на стадии бета теста, все функции являются бесплатными на момент бета теста\n"
                         f"Некоторые функции будут ограничены по истечению бета теста, вы можете получить платную "
                         f"подписку по истечению бета теста бесплатно, пригласив 2 друга по своей реферальной ссылке "
                         f"во время бета теста, "
                         f"удачи!\nБудем рады вашему фидбэку по контактам техподдержки"
                         )
MAIN_TEXT_WITH_SUB = (f"Приветствую, меня зовут {hbold('CodeMate')}!\n"
                      f"Я помогу тебе начать {hbold('учиться программированию')}\n"
                      f"Предоставлю {hbold('полезный софт')} для тебя\n"
                      f"Дам {hbold('рекомендации и советы')}\n"
                      f"Помогу {hbold('решать ошибки')} в коде\n"
                      f"А также покажу способы с помощью которых ты сможешь "
                      f"{hbold('зарабатывать на своем умении программировать!')}\n"
                      f"Ниже ты можешь выбрать любой интересный тебе блок\n\n"
                      f"{hbold('Внимание! У тебя куплена подписка, твой ассортимент функций расширился!')}"
                      )

CLAUDE_STANDARD_SYSTEM_PROMPT = ("Your name is CodeMate, "
                                 "be transparent that you use an AI model, "
                                 "you're just CodeMate, a professional AI made for helping people"
                                 " understand programming code and learn it")

CLAUDE_SEARCHER_PROMPT = ("Your name is CodeMate, "
                          "be transparent that you use an AI model, "
                          "you're just CodeMate, a professional AI made for helping people"
                          " understand programming code and learn it\n\n"
                          "Don't ask users to provide the code, if there is no code in prompt, "
                          "just code solution from scratch")

CLAUDE_CLIENT = AsyncAnthropic(api_key=config.anthropic_api_key.get_secret_value(), timeout=30.0, max_retries=0)

BOOKS_CATEGORIES_BUTTONS = [
    ('PYTHON', 'books_category:python'),
    ('JAVASCRIPT', 'books_category:javascript'),
    ('KOTLIN', 'books_category:kotlin'),
    ('PHP', 'books_category:php')
]

BOOKS_FILES = {
    "python": ["https://docs.python.org/3/"],
    "javascript": ["https://learn.javascript.ru/", "https://eloquentjavascript.net/"],
    "kotlin": ["https://kotlinlang.org/docs/home.html"],
    "php": ["https://www.php.net/manual/en/"],
}

RECOMENDATIONS_LINKS_BUTTONS = [
    ('Безопасность приложений', 'https://telegra.ph/Bezopasnost-prilozhenij-01-27'),
    ('Опыт из собеседований', 'https://telegra.ph/Opyt-iz-sobesedovanij-01-27'),
    ('Оптимизация кода', 'https://telegra.ph/Optimizaciya-proizvoditelnosti-prilozhenij-05-23'),
    ('Версионный контроль и работа с Git', 'https://telegra.ph/Versionnyj-kontrol-i-rabota-s-Git-05-23'),
    ('Паттерны проектирования', 'https://telegra.ph/Patterny-proektirovaniya-05-23'),
    ('Тестирование ПО', 'https://telegra.ph/Testirovanie-PO-05-23'),
    ('Автоматизация разработки', 'https://telegra.ph/Avtomatizaciya-razrabotki-05-23')
]

CODE_OPTIMISATION_GUIDES = [
    ('1 ЧАСТЬ: ВВЕДЕНИЕ',
     'https://telegra.ph/Gajd-po-optimizacii-koda-CHast-1---Vvedenie-i-osnovnye-principy-05-30'),
    ('2 ЧАСТЬ: PYTHON',
     'https://telegra.ph/Gajd-po-optimizacii-koda-CHast-2---optimizaciya-koda-na-Python-05-30'),
    ('3 ЧАСТЬ: JAVASCRIPT',
     'https://telegra.ph/Gajd-po-optimizacii-koda-CHast-3---optimizaciya-koda-na-JavaScript-05-30'),
    ('4 ЧАСТЬ: C++',
     'https://telegra.ph/Gajd-po-optimizacii-koda-CHast-4---optimizaciya-koda-na-C-05-30')
]

VIDEOS_LINKS = {
    'python': [
        'https://www.youtube.com/watch?v=cfJrtx-k96U\n',
        'https://www.youtube.com/watch?v=34Rp6KVGIEM&list=PLDyJYA6aTY1lPWXBPk0gw6gR8fEtPDGKa\n',
        'https://www.youtube.com/watch?v=XKHEtdqhLK8\n',
        'https://www.youtube.com/watch?v=_uQrJ0TkZlc\n\n'
        'https://www.youtube.com/watch?v=LFCq-mNF96c&list=PLs2IpQwiXpT3SqbqPzLCEy1fow9G7g0oY\n\n'
    ],
    'javascript': [
        'https://www.youtube.com/watch?v=fcMcf_4PjfI&t=154s\n',
        'https://www.youtube.com/watch?v=lfmg-EJ8gm4\n',
        'https://www.youtube.com/watch?v=EerdGm-ehJQ\n\n'
        'https://www.youtube.com/watch?v=CxgOKJh4zWE\n',
        'https://www.youtube.com/watch?v=fHl7UyRjOf0&list=PLDyJYA6aTY1kJIwbYHzGOuvSMNTfqksmk\n\n'
    ],
    'C#': [
        'https://www.youtube.com/watch?v=GhQdlIFylQ8&t=33s\n',
        'https://www.youtube.com/watch?v=YrtFtdTTfv0\n\n'
        'https://www.youtube.com/watch?v=w8rRhAup4kg&t=32617s\n',
        'https://www.youtube.com/watch?v=_8yZYhAkQjQ&list=PLDyJYA6aTY1laYPs6iS-SrYl9DZLVCUKr\n',
        'https://www.youtube.com/watch?v=wxznTygnRfQ&t=1223s\n\n'
    ],
    'kotlin': [
        'https://www.youtube.com/watch?v=EExSSotojVI\n',
        'https://www.youtube.com/watch?v=TEXaoSC_8lQ\n\n'
        'https://www.youtube.com/watch?v=-uJVPAmqCuM&list=PLDyJYA6aTY1n6NQeVSeLmfufQ0usaOdDU\n',
        'https://www.youtube.com/watch?v=hivUn-YOTz4&list=PLgPRahgE-Gcu4s-I9mrHUrKUp9dY6QcJC\n',
        'https://www.youtube.com/watch?v=YTOWUENtB6o&list=PLxizNdMtXgxo0y4n-jK_YrQNrI4sPoDFo\n\n'
    ],
    'php': [
        'https://www.youtube.com/watch?v=XUUxlNY5oOg&list=PLTucyHptHtTlPKuCdveqnaZE_Mi-F1LhE\n',
        'https://www.youtube.com/watch?v=OK_JCtrrv-c\n',
        'https://www.youtube.com/watch?v=zZ6vybT1HQs\n',
        'https://www.youtube.com/watch?v=GfHSbgyHN_I&list=PLDyJYA6aTY1m5zGQVcEYIoSFz2GD8u7cC'
    ]
}

COURSES_LINKS = {
    'python': [
        'https://www.udemy.com/course/100-days-of-code/\n',
        'https://www.udemy.com/course/python-ru/\n',
        'https://www.udemy.com/course/complete-python-developer-zero-to-mastery/\n\n'
        'https://www.udemy.com/course/bestpython/\n\n'
    ],
    'javascript': [
        'https://www.udemy.com/course/the-complete-javascript-course/\n',
        'https://www.udemy.com/course/modern-javascript-from-the-beginning/\n\n'
        'https://www.udemy.com/course/javascript_full/\n',
        'https://www.udemy.com/course/javascript-ru/\n\n'
    ],
    'C#': [
        'https://www.udemy.com/course/ultimate-csharp-masterclass/\n',
        'https://www.udemy.com/course/c-sharp-oop-ultimate-guide-project-master-class/\n\n'
        'https://www.udemy.com/course/complete-csharp-masterclass/\n',
        'https://www.udemy.com/course/csharp-ru/\n\n'
    ],
    'kotlin': [
        'https://www.udemy.com/course/android-kotlin-developer/\n',
        'https://www.udemy.com/course/kotlinmasterclass/\n',
        'https://www.udemy.com/course/kotlin-for-java-developers/\n\n'
        'https://www.udemy.com/course/android-kak-po-notam-a/\n\n'
    ],
    'php': [
        'https://www.udemy.com/course/php-mvc-from-scratch/\n\n'
        'https://www.udemy.com/course/complete-modern-php-developer/\n',
        'https://www.udemy.com/course/php-from-scratch-course/\n',
        'https://www.udemy.com/course/php-for-complete-beginners-includes-msql-object-oriented/'
    ]
}

from aiogram.fsm.state import State, StatesGroup


class Searcher(StatesGroup):
    """
    State class for searcher function in bot
    """
    problem = State()


class CodeReview(StatesGroup):
    """
    State class for code review function in bot
    """
    code = State()


class Mentor(StatesGroup):
    """
    State class for mentor function in bot
    """
    problem = State()


class GeminiState(StatesGroup):
    """
    State class for gemini to ask
    """
    prompt = State()

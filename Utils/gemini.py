import asyncio

from anthropic import APITimeoutError, APIConnectionError
from loguru import logger


from Data.constants import CLAUDE_STANDARD_SYSTEM_PROMPT, CLAUDE_CLIENT
from Data.config_reader import config



class Gemini:
    """
    Gemini class with every needed function to handle it easily
    """

    def __init__(self):
        """
        Gemini object initialization
        """
        logger.success("Initializing Gemini")
        self._model = config.claude_model
        self._sleep_seconds_before_retry_ask = 0.5

    async def ask(self, system_prompt: str, prompt: str | list, retries: int = 2, language: str | None = None) -> str:
        """Make a bounded Claude request, preserving the original prompt."""
        if isinstance(prompt, list):
            prompt = "\\n".join(str(part) for part in prompt)
        if language:
            system_prompt += f"\nRespond in language {language}, preserving source code verbatim."
        attempts = min(max(retries, 0), 2) + 1
        for attempt in range(attempts):
            try:
                response = await asyncio.wait_for(
                    CLAUDE_CLIENT.messages.create(
                        model=self._model, max_tokens=1000, temperature=0, system=system_prompt,
                        messages=[{"role": "user", "content": prompt}],
                    ), timeout=30.0,
                )
                return response.content[0].text
            except (asyncio.TimeoutError, APITimeoutError, APIConnectionError) as error:
                logger.warning("Claude request timed out (attempt {}/{})", attempt + 1, attempts)
                if attempt + 1 == attempts:
                    logger.error("Claude request exhausted retries: {}", error.__class__.__name__)
                    return "The AI service timed out. Please try again later."
                await asyncio.sleep(self._sleep_seconds_before_retry_ask * (attempt + 1))
            except Exception as error:
                logger.exception("Claude request failed: {}", error.__class__.__name__)
                return "The AI service is temporarily unavailable."
        return "The AI service is temporarily unavailable."

    async def code_optimize(self, code: str) -> str:
        """
        Short function to ask gemini to optimize and advance iven code
        :param code: code that you want to handle
        :return: gemini answer
        """
        prompt = ("You need to advance and optimize the code i will provide below, "
                  "in answer you need to return the code, nothing else, no opening or closing words, just code, "
                  f"here is the source:\n\n{code}")
        logger.debug("Requesting gemini code optimisation")
        return await self.ask(prompt=prompt, system_prompt=CLAUDE_STANDARD_SYSTEM_PROMPT, language="en")

    async def teach(self, problem: str) -> str:
        """
        Short function to ask gemini to handle user problem with learning programming
        :param problem: user problem
        :return: gemini answer
        """
        prompt = ("You need to help this student with his problems in programming, he will provide his problems below, "
                  "Make a detailed help message that will "
                  "inform him what he should do in this situation to improve his skills, "
                  f"so, here's the problem:\n\n{problem}")
        logger.debug("Requesting gemini teachingi")
        return await self.ask(prompt=prompt, system_prompt=CLAUDE_STANDARD_SYSTEM_PROMPT, language="ru")

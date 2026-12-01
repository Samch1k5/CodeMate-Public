import asyncio

import aiosqlite

import datetime

from loguru import logger

from dateutil.relativedelta import relativedelta

from Utils.other import create_ref_link

from Data.constants import FUNCTIONS_CALLBACK_LIST


class DatabaseManager:
    def __init__(self, db_name: str | None = "database.db"):
        """
        Class initialisation

        :param db_name: path to the database

        :return: None
        """
        self.db_name = db_name
        logger.success("DatabaseManager initialized")

    async def initialize(self) -> None:
        """Create the local schema and seed the feature counters on first run."""
        await self._execute_query(
            """CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                last_active TEXT NOT NULL,
                sub INTEGER NOT NULL DEFAULT 0,
                sub_date_expires TEXT,
                beta_test_sub INTEGER NOT NULL DEFAULT 0,
                ref_users INTEGER NOT NULL DEFAULT 0,
                ref_link TEXT,
                is_ref_user INTEGER NOT NULL DEFAULT 0,
                referal_user_id TEXT
            )"""
        )
        await self._execute_query(
            """CREATE TABLE IF NOT EXISTS functions (
                function_name TEXT PRIMARY KEY,
                count_of_using INTEGER NOT NULL DEFAULT 0
            )"""
        )
        for function_name in FUNCTIONS_CALLBACK_LIST:
            await self._execute_query(
                "INSERT INTO functions(function_name, count_of_using) "
                "SELECT ?, 0 WHERE NOT EXISTS "
                "(SELECT 1 FROM functions WHERE function_name = ?)",
                (function_name, function_name),
            )

    async def _execute_query(self, query: str, parameters: tuple = ()) -> list[tuple] | bool:
        """
        Executes query and returns result or None if error occurred

        :param query: SQL query to execute
        :param *args: arguments for query

        :return: result of query execution
        """
        result = []
        async with aiosqlite.connect(self.db_name) as db:
            try:
                async with db.execute(query, parameters) as cursor:
                    async for row in cursor:
                        result.append(row)
                    await db.commit()
                logger.success(f"{query} received success!")
            except Exception as e:
                logger.error(f"Error while executing query: {e.__class__.__name__} {e}")
                logger.error(f"Query: {query}")
                return False
            return result

    async def add_count_to_function(self, function_name: str) -> bool:
        """
        Add +1 using count to the specific function
        :param function_name: name of the specific function
        :return: result of query execution
        """
        logger.debug(f"Adding +1 count to the {function_name} function")
        result = await self._execute_query("UPDATE functions SET count_of_using = count_of_using + 1 WHERE function_name = ?", (function_name,))
        logger.info(f"Adding +1 count to the {function_name} function "
                    f"result is {True if result is not False else False}")
        return result

    async def custom_query(self, query: str, *args) -> list[tuple] | bool:
        """
        Shorted version of _execute_query function

        :param query: SQL query to execute
        :param args: arguments for query

        :return: result of query execution
        """
        logger.debug(f"Custom {query} query executing...")
        return await self._execute_query(query, args)

    async def get_table_info(self, table_name: str, *args) -> list[tuple] | bool:
        """
        Get specific table info

        :param table_name: specific table name
        :param args: arguments for query

        :return: list of rows in table
        """
        logger.debug(f"Getting {table_name} table info")
        if table_name not in {"users", "functions"}:
            raise ValueError(f"Unsupported table: {table_name}")
        result = await self._execute_query(f"SELECT * FROM {table_name};", args)
        logger.info(f"Getting {table_name} table info result is {True if result is not False else False}")
        return result

    async def get_user_info(self, user_id: int) -> tuple | bool:
        """
        Get specific user info

        :param user_id: user telegram id

        :return: tuple with user information
        """
        logger.debug(f"Getting {user_id} user information from the database")
        result = await self._execute_query("SELECT * FROM users WHERE telegram_id = ?", (int(user_id),))
        logger.info(f"Getting {user_id} user information result is {True if result is not False else False}")
        try:
            if len(result[0]) == 9:
                return result[0]
            else:
                return False
        except IndexError:
            return False
        except TypeError:
            return False

    async def add_new_user_to_the_database(self, user_id: int, is_ref: bool | None = False,
                                           referal_user_id: int | None = None) -> bool:
        """
        Add new user to the main database

        :param user_id: user telegram id
        :param is_ref: bool to check if user from some referal
        :param referal_user_id: referal_user id if user is from some referal, if not then None

        :return: True if success and False if opposite
        """
        logger.debug(f"Adding user {user_id} to the database")
        is_exist = await self.get_user_info(user_id)
        if not is_exist:
            referal_link = await create_ref_link(user_id)
            current_date = datetime.datetime.today()
            result = await self._execute_query(
                "INSERT INTO users(telegram_id, last_active, sub, sub_date_expires, beta_test_sub, "
                "ref_users, ref_link, is_ref_user, referal_user_id) VALUES (?, ?, 0, 'None', 0, 0, ?, ?, ?)",
                (int(user_id), current_date.strftime("%d/%m/%Y"), referal_link, int(bool(is_ref)),
                 "None" if referal_user_id is None else int(referal_user_id)),
            )
            logger.info(f"Adding user {user_id} result is {True if result is not False else False}")
            return True if result is not False else False
        else:
            logger.warning(f"User {user_id} already exists, quitting!")
            logger.info(f"Adding user {user_id} result is {False}")
            return False

    async def count_stats_information(self) -> list | bool:
        """
        Get stats information
        :return: info list
        """
        logger.debug("Calculating stats")
        try:
            count_of_non_active_users = await self._execute_query(query=
                                                                  f"SELECT COUNT(*) FROM users WHERE DATE(substr(last_active, 7, 4) || '-' || substr(last_active, 4, 2) || '-' || substr(last_active, 1, 2)) < DATE('now', '-3 days')")
            count_of_active_users = await self._execute_query(query=
                                                              f"SELECT COUNT(*) FROM users WHERE DATE(substr(last_active, 7, 4) || '-' || substr(last_active, 4, 2) || '-' || substr(last_active, 1, 2)) >= DATE('now', '-3 days')")
            count_of_ref_users = await self._execute_query(query=
                                                           f"SELECT COUNT(*) FROM users WHERE is_ref_user = 1")
            count_of_referals = await self._execute_query(query=
                                                          f"SELECT COUNT(*) FROM users WHERE ref_users > 0")
            count_of_beta_subs = await self._execute_query(query=
                                                           f"SELECT COUNT(*) FROM users WHERE beta_test_sub = 1")
            count_of_functions_using = await self.count_functions_stats()
        except Exception as e:
            logger.error(f"There is error with stats calculating: {e}")
            return False
        try:
            if count_of_functions_using:
                result = [count_of_active_users[0][0], count_of_non_active_users[0][0], count_of_referals[0][0],
                          count_of_ref_users[0][0], count_of_beta_subs[0][0]]
                for function_count in count_of_functions_using:
                    result.append(function_count)
                return result
        except Exception as e:
            logger.error(f"There is error with stats information: {e}")
            return False

    async def count_functions_stats(self) -> list | bool:
        logger.debug("Calculating functions using count stats")
        result = []
        try:
            for function_name in FUNCTIONS_CALLBACK_LIST:
                count = await self._execute_query("SELECT count_of_using FROM functions WHERE function_name = ?", (function_name,))
                result.append(count[0][0])
        except Exception as e:
            logger.error(f"There is error with function stats information: {e}")
            return False
        return result

    async def set_subscription_true(self, user_id: int) -> bool:
        """
        Setting subscription active to True for specific user

        :param user_id: user telegram id

        :return: True if success and False if opposite
        """
        logger.debug(f"Setting beta-test subscription for user {user_id} to True")
        # current_date = datetime.datetime.today()
        # date_after_month = current_date + relativedelta(months=1)
        # user_data = await self.get_user_info(user_id=user_id)
        # is_ref = bool(user_data[5])
        result = await self._execute_query("UPDATE users SET beta_test_sub = 1 WHERE telegram_id = ?", (int(user_id),))
        # if is_ref:
        #     result = await self._update_ref_users_count(int(user_data[6]))
        #     if not result:
        #         logger.warning(f"Something went wrong during updating ref users count")
        logger.info(f"Setting beta-test premium subscription for "
                    f"{user_id} result is {True if result is not False else False}")
        return True if result is not False else False

    async def set_subscription_false(self, user_id: int) -> bool:
        """
        Setting subscription active to False for specific user

        :param user_id: user telegram id

        :return: True if success and False if opposite
        """
        logger.debug(f"Setting subscription for user {user_id} to False")
        result = await self._execute_query("UPDATE users SET sub = 0, sub_date_expires = 'None' WHERE telegram_id = ?", (int(user_id),))
        logger.info(f"Unsetting premium subscription for {user_id} result is {True if result is not False else False}")
        return True if result is not False else False

    async def update_ref_users_count(self, user_id: int) -> bool:
        """
        Set +1 count to ref users of specific referal
        :param user_id: referal user telegram id
        :return: True if success and False if opposite
        """
        logger.debug(f"Updating ref users count for {user_id}")
        result = await self._execute_query("UPDATE users SET ref_users = ref_users + 1 WHERE telegram_id = ?", (int(user_id),))
        logger.info(f"Updating ref users count for {user_id} result is {True if result is not False else False}")
        return True if result is not False else False


async def main():
    database_manager = DatabaseManager(db_name="../database.db")
    table_info = await database_manager.get_table_info("users")
    print(table_info)

if __name__ == "__main__":
    db_manager = DatabaseManager()
    asyncio.run(main())

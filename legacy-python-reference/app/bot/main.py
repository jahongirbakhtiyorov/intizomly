"""Local development: run the bot with long polling (python -m app.bot.main)."""
import asyncio

from app.bot.instance import dp, get_bot


async def main() -> None:
    bot = get_bot()
    await bot.delete_webhook()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

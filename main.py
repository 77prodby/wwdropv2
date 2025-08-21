import os
import asyncio
from aiohttp import web
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("TELEGRAM_TOKEN")
PORT = int(os.getenv("PORT", 3000))

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я работаю 24/7 через Replit + UptimeRobot ✅")

async def cmd_ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("pong")

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.text:
        await update.message.reply_text(f"Ты сказал: {update.message.text}")

async def build_bot_app():
    if not TOKEN:
        raise RuntimeError("Переменная окружения TELEGRAM_TOKEN не задана")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("ping", cmd_ping))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    await app.initialize()
    await app.start()
    return app

async def health(request):
    return web.Response(text="ok")

async def on_startup(web_app: web.Application):
    web_app['tg_app'] = await build_bot_app()

async def on_cleanup(web_app: web.Application):
    tg_app = web_app['tg_app']
    await tg_app.stop()
    await tg_app.shutdown()

def main():
    web_app = web.Application()
    web_app.add_routes([web.get("/", health), web.get("/healthz", health)])
    web_app.on_startup.append(on_startup)
    web_app.on_cleanup.append(on_cleanup)
    web.run_app(web_app, port=PORT)

if __name__ == "__main__":
    main()

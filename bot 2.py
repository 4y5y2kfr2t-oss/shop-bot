import json
import logging
import os
import sqlite3
from pathlib import Path

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, ContextTypes
)

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "bot.db"
PRODUCTS_PATH = BASE_DIR / "products.json"
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "xiaous888")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)

def load_products():
    if not PRODUCTS_PATH.exists():
        return []
    try:
        data = json.loads(PRODUCTS_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        log.exception("Could not read products.json")
        return []

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                first_seen TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def register_user(user):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO users (telegram_id, username) VALUES (?, ?) "
            "ON CONFLICT(telegram_id) DO UPDATE SET username=excluded.username",
            (user.id, user.username or "")
        )

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💰 价格查询", callback_data="prices")],
        [InlineKeyboardButton("📦 仓库库存查询", callback_data="stock")],
        [InlineKeyboardButton("💳 充值说明", callback_data="recharge_info")],
        [InlineKeyboardButton("🎧 联系客服", url=f"https://t.me/{SUPPORT_USERNAME}")],
        [InlineKeyboardButton("👤 我的账户", callback_data="account")],
    ])

def product_text(product, show_stock=True):
    name = str(product.get("name", "未命名商品"))
    price = str(product.get("price", "请联系客服"))
    stock = product.get("stock", "未提供")
    status = str(product.get("status", "在售"))
    lines = [f"**{name}**", f"价格：{price}", f"状态：{status}"]
    if show_stock:
        lines.append(f"库存：{stock}")
    return "\n".join(lines)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update.effective_user)
    await update.message.reply_text(
        "欢迎使用信息查询机器人。\n请选择下方功能：",
        reply_markup=main_keyboard()
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update.effective_user)
    await update.message.reply_text("主菜单：", reply_markup=main_keyboard())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    register_user(query.from_user)
    products = load_products()

    if query.data == "prices":
        if not products:
            text = "目前暂无可展示的商品资料，请联系客服咨询。"
        else:
            text = "💰 价格信息\n\n" + "\n\n".join(
                product_text(p, show_stock=False) for p in products
            )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=main_keyboard())

    elif query.data == "stock":
        if not products:
            text = "目前暂无库存资料，请联系客服咨询。"
        else:
            text = "📦 库存信息（只读）\n\n" + "\n\n".join(
                product_text(p, show_stock=True) for p in products
            )
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=main_keyboard())

    elif query.data == "recharge_info":
        text = (
            "💳 充值咨询\n\n"
            "本页面仅提供客服咨询入口，不接收付款、不处理充值或余额入账。\n"
            f"如有账户或付款方面的问题，请联系 @{SUPPORT_USERNAME}。"
        )
        await query.edit_message_text(text, reply_markup=main_keyboard())

    elif query.data == "account":
        user = query.from_user
        username = f"@{user.username}" if user.username else "未设置"
        text = (
            "👤 账户信息\n\n"
            f"Telegram ID：{user.id}\n"
            f"用户名：{username}\n\n"
            "此机器人不保存资金余额或付款记录。"
        )
        await query.edit_message_text(text, reply_markup=main_keyboard())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "使用 /start 打开主菜单。\n如需帮助，请联系客服。",
        reply_markup=main_keyboard()
    )

def main():
    if not BOT_TOKEN:
        raise SystemExit("请先设置环境变量 BOT_TOKEN。")
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(on_button))
    log.info("Bot is running.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

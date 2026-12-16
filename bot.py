import re
from telegram import Update, ChatPermissions
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "9058592625:AAF32-k_6Euk00MqYQCd1xoP6la6wAF0VEg"

RULES_TEXT = (
    "📜 قوانين قروب مسابقة التعلم عبر اللعب:\n"
    "1. يُمنع إرسال الروابط أو معرفات القنوات أو الحسابات (للمشرفين فقط).\n"
    "2. يُمنع إعادة التوجيه من القنوات أو الرسائل العشوائية (السبام).\n"
    "3. الالتزام بموضوع المسابقة واحترام جميع الأعضاء."
)

URL_PATTERN = re.compile(r"(https?://\S+|www\.\S+|t\.me/\S+)", re.IGNORECASE)
USERNAME_PATTERN = re.compile(r"@\w+")


async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    chat = update.effective_chat
    user = update.effective_user
    if not chat or not user or chat.type == "private":
        return False
    member = await context.bot.get_chat_member(chat.id, user.id)
    return member.status in ("administrator", "creator")


async def rules_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(RULES_TEXT)


async def lockchat_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_admin(update, context):
        return
    chat = update.effective_chat
    locked_permissions = ChatPermissions(can_send_messages=False)
    await context.bot.set_chat_permissions(chat_id=chat.id, permissions=locked_permissions)
    if update.message:
        await update.message.reply_text("🔒 تم قفل الشات مؤقتاً (متاح للمشرفين فقط).")


async def openchat_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await is_admin(update, context):
        return
    chat = update.effective_chat
    open_permissions = ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
        can_change_info=False,
        can_invite_users=True,
        can_pin_messages=False,
    )
    await context.bot.set_chat_permissions(chat_id=chat.id, permissions=open_permissions)
    if update.message:
        await update.message.reply_text("🔓 تم فتح الشات للأعضاء.")


async def moderate_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not update.effective_chat or update.effective_chat.type == "private":
        return
    if await is_admin(update, context):
        return

    text = msg.text or msg.caption or ""
    has_forward = msg.forward_origin is not None
    has_url = bool(URL_PATTERN.search(text))
    has_username = bool(USERNAME_PATTERN.search(text))

    if has_forward or has_url or has_username:
        await msg.delete()


def main() -> None:
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("rules", rules_command))
    app.add_handler(CommandHandler("lockchat", lockchat_command))
    app.add_handler(CommandHandler("openchat", openchat_command))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, moderate_messages))
    app.run_polling()


if __name__ == "__main__":
    main()

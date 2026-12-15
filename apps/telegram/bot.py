"""Telegram interface for PMA; drafts only, no publishing."""
import logging, os
from html import escape
import httpx
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log=logging.getLogger("pma")
TOKEN=os.getenv("TELEGRAM_BOT_TOKEN","").strip()
ALLOWED={x.strip() for x in os.getenv("ALLOWED_TELEGRAM_USER_IDS","").split(",") if x.strip()}
MODE=os.getenv("PMA_MODE","n8n").lower()
N8N=os.getenv("N8N_WEBHOOK_URL","http://n8n:5678/webhook/pma-idea")
API=os.getenv("PMA_API_URL","http://127.0.0.1:8000")
TIMEOUT=float(os.getenv("BOT_REQUEST_TIMEOUT_SECONDS","90"))

def authorized(update):
    user=update.effective_user
    return bool(user and str(user.id) in ALLOWED)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=update.effective_user.id if update.effective_user else "unknown"
    if not authorized(update):
        await update.message.reply_text(f"PMA access is not enabled. Your Telegram user ID is {uid}. Add it to ALLOWED_TELEGRAM_USER_IDS in .env and restart."); return
    await update.message.reply_text("Welcome to PMA. Send a thought, discovery, experiment or product update. I will create X, Facebook and TikTok drafts. Nothing is published automatically.\n\nUse /idea <your thought> or send any text.")

def render(result):
    c=result["content"]
    out=["🧠 <b>PMA content package</b>",f"<b>Topic:</b> {escape(str(c.get('topic','')))}",f"<b>Angle:</b> {escape(str(c.get('content_angle','')))}","\n<b>X drafts</b>"]
    out += [f"<b>{i}.</b> {escape(str(x))}" for i,x in enumerate(c.get("x_posts",[]),1)]
    out += ["\n<b>Facebook</b>",escape(str(c.get("facebook_post",""))),"\n<b>TikTok script</b>"]
    t=c.get("tiktok_script",{})
    out += [f"<b>Hook:</b> {escape(str(t.get('hook','')))}"]+[f"• {escape(str(x))}" for x in t.get("beats",[])]+[f"<b>Closing:</b> {escape(str(t.get('closing','')))}",f"<b>Caption:</b> {escape(str(t.get('caption','')))}","\n<b>Alternative hooks</b>"]
    out += ["• "+escape(str(x)) for x in c.get("hooks",[])]
    out += ["\n<b>Discussion questions</b>"]+["• "+escape(str(x)) for x in c.get("discussion_questions",[])]
    if c.get("caveats"): out += ["\n<b>Check before publishing</b>"]+["• "+escape(str(x)) for x in c["caveats"]]
    out += [f"\n<b>AI:</b> {escape(str(result.get('provider','')))} / {escape(str(result.get('model','')))}",f"<code>Idea ID: {escape(str(result.get('idea_id','')))}</code>","\n<i>Draft only — nothing has been published.</i>"]
    return "\n".join(out)

async def process(update, idea):
    if not authorized(update): await start(update,None); return
    idea=idea.strip()
    if len(idea)<8: await update.message.reply_text("Please provide a little more detail (at least 8 characters)."); return
    if len(idea)>6000: await update.message.reply_text("Please keep the idea under 6,000 characters."); return
    status=await update.message.reply_text("Thinking through your idea…")
    try:
        target=N8N if MODE=="n8n" else API.rstrip("/")+"/generate"
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response=await client.post(target,json={"idea":idea,"source":"telegram","user_id":str(update.effective_user.id)})
        if response.status_code>=400:
            log.error("Workflow/API returned %s: %s",response.status_code,response.text[:300])
            await status.edit_text("Generation failed. Check PMA service logs, provider keys and workflow status."); return
        message=render(response.json()); await status.delete()
        for offset in range(0,len(message),3800):
            await update.message.reply_text(message[offset:offset+3800],parse_mode=ParseMode.HTML)
    except Exception:
        log.exception("Generation failed")
        await status.edit_text("Could not reach PMA. Check that the API and, in n8n mode, workflow are running.")

async def idea_cmd(update,context): await process(update," ".join(context.args))
async def text_msg(update,context):
    if update.message and update.message.text: await process(update,update.message.text)
async def help_cmd(update,context): await update.message.reply_text("Send an idea as text or use /idea <thought>. PMA creates drafts only.")

def main():
    if not TOKEN: raise RuntimeError("TELEGRAM_BOT_TOKEN is missing")
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start)); app.add_handler(CommandHandler("help",help_cmd))
    app.add_handler(CommandHandler("idea",idea_cmd)); app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,text_msg))
    log.info("PMA bot starting; allowlist entries=%d",len(ALLOWED)); app.run_polling()

if __name__=="__main__": main()

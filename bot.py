import logging
import gspread
import time
from datetime import datetime
from oauth2client.service_account import ServiceAccountCredentials
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters, PicklePersistence

# লগিং সেটআপ
logging.basicConfig(level=logging.INFO)

# --- কনফিগুরেশন ---
TOKEN = "8867466187:AAFNmtcqdlA4dBP4DpYAsgCAPzujjPbmqfs"
ADMIN_ID = 7266179409 

# গুগল শিট কানেকশন
def connect_sheet():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    client = gspread.authorize(creds)
    for _ in range(3):
        try:
            return client.open("MyBotSheet").sheet1
        except:
            time.sleep(3)
    return None

sheet = connect_sheet()

# --- কিবোর্ড ডিজাইন ---
def get_main_keyboard():
    keyboard = [
        ['💸Balance💸'],
        ['👫Invited👫'],
        ['🎁Topup🎁', '💰Payout💰'],
        ['👨‍💻Support👨‍💻', '📢Payment Proofs📢'],
        ['🎢Prices🎢', '📝Rules📝'],
        ['🚩Stork Market🏳️‍🌈']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# --- স্টার্ট কমান্ড (শিট কলাম UserId এবং Username অনুযায়ী) ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = str(user.id)
    today = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    try:
        local_sheet = connect_sheet()
        records = local_sheet.get_all_records()
        
        # আপনার শিট অনুযায়ী 'UserId' কলাম চেক
        is_new = not any(str(row.get('UserId', '')) == user_id for row in records)
        
        if is_new:
            # শিট কলাম অনুযায়ী: UserId, Username, Previous Taka, Topup Amount, TotalTaka, last update date
            local_sheet.append_row([user_id, user.full_name, 0, 0, 0, today])
            
            if context.args:
                ref_id = context.args[0]
                if ref_id != user_id:
                    for i, row in enumerate(records):
                        if str(row.get('UserId', '')) == ref_id:
                            cur = int(row.get('TotalTaka', 0)) # কলাম TotalTaka
                            local_sheet.update_cell(i + 2, 5, cur + 2)
                            try: await context.bot.send_message(ref_id, "🎉 অভিনন্দন! নতুন রেফারেল বোনাস ২৳ যোগ হয়েছে।")
                            except: pass
                            break
    except: pass

    await update.message.reply_text("স্বাগতম GLOBAL MARKETING'S PROFIT-এ!", reply_markup=get_main_keyboard())

# --- মেইন হ্যান্ডলার ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.text
    u_id = str(update.effective_user.id)
    user = update.effective_user
    step = context.user_data.get('step')

    # ১. ব্যালেন্স (শিট কলাম TotalTaka অনুযায়ী)
    if msg == '💸Balance💸':
        try:
            local_sheet = connect_sheet()
            records = local_sheet.get_all_records()
            bal = next((row.get('TotalTaka', 0) for row in records if str(row.get('UserId', '')) == u_id), 0)
            await update.message.reply_text(f"⚖️⚖️ আপনার মোট ইনকাম: {bal} টাকা\n\n🔴 প্রতি রেফারে ২ টাকা। সবাই সাথে থাকুন 🔥\n🔷 নিয়ম মেনে কাজ করুন ১০০% পেমেন্ট পাবেন ইনশাআল্লাহ 🥰")
        except: await update.message.reply_text("⚠️ সার্ভার বিজি। কিছুক্ষণ পর আবার চেষ্টা করুন।")

    elif msg == '📝Rules📝':
        await update.message.reply_text(
            "📜 নিয়মাবলী:\n"
            "১. একই নাম্বারে লেনদেন করতে হবে মানে যে নাম্বার থেকে টাকা টপআপ করবেন শুধু সেই নাম্বারেই টাকা উইথড্র করতে পারবেন\n"
            "২. বোনাস একবারেই নিতে হবে।\n"
            "৩. ১০ মিনিটের মধ্যে পেমেন্ট সম্পন্ন হবে।\n\n"
            "⚠️ সতর্কবার্তা: ফেক বা অবৈধ কোনো রিকোয়েস্ট পাঠালে সাথে সাথে তাকে পার্মানেন্ট ব্যান করা হবে।"
        )

    elif msg == '👫Invited👫':
        link = f"https://t.me/Global_Marketing_Profit_bot?start={u_id}"
        await update.message.reply_text(
            f"♀️🔸 সম্মানিত গ্রাহক আপনার রেফার লিংক হলো:\n{link}\n\n"
            f"🧾 সবাই বেশি বেশি করে রেফার করবেন যত রেফার তত টাকা প্রতি রেফারে পাবেন ২৳ টাকা করে💰\n\n"
            f"☢️ আর রেফার ইনকাম যদি ৬০ টাকা হয় তাহলে আপনি মোবাইল রিচার্জ নিতে পারবেন। এবং যদি ১০০ টা রেফার কম্পপিট হয় তাহলে আপনি ২০০ টাকা উইথড্র করে বিকাশ নগদে নিতে পারবেন ধন্যবাদ ☢️\n\n"
            f"⚧️ সবাই বেশি বেশি করে রেফার করে ইনকাম করুন ধন্যবাদ *️⃣"
        )

    elif msg == '🎢Prices🎢':
        await update.message.reply_text(
            "📈✨ আজ‌কের এক্সক্লুসিভ মা‌র্কেট অফার লিস্ট ✨📉\n\n"
            "💎 ডলার রেট: ১৩০ টাকা মাত্র 💎\n"
            "1️⃣ 710 টাকা ➝ 2,130 টাকা বোনাস 🎁\n"
            "2️⃣ 1,020 টাকা ➝ 3,370 টাকা বোনাস 🎁\n"
            "3️⃣ 1,380 টাকা ➝ 5,390 টাকা বোনাস 🎁\n"
            "4️⃣ 1,750 টাকা ➝ 7,640 টাকা বোনাস 🎁\n"
            "5️⃣ 2,140 টাকা ➝ 10,950 টাকা বোনাস 🎁\n"
            "6️⃣ 2,630 টাকা ➝ 12,780 টাকা বোনাস 🎁\n"
            "7️⃣ 3,290 টাকা ➝ 15,450 টাকা বোনাস 🎁\n"
            "8️⃣ 3,999 টাকা ➝ 17,890 টাকা বোনাস 🎁\n"
            "9️⃣ 4,690 টাকা ➝ 20,580 টাকা বোনাস 🎁\n"
            "🔟 5,460 টাকা ➝ 24,250 টাকা বোনাস 🎁\n\n"
            "✅ প্রথম টপআপে পাচ্ছেন ২৫০% এক্সক্লুসিভ বোনাস 💎\n"
            "✅ রেফার বোনাস ➝ ৫০০ টাকা 💵\n\n"
            "🔼 আস্থা রাখুন, আমরা আছি আপনার সাথে। ধন্যবাদ স্যার 🔽"
        )

    elif msg == '🎁Topup🎁':
        context.user_data['step'] = 't_amt'
        await update.message.reply_text("বিকাশ: 01747719415\nনগদ: 01406299692\n\n"
            "⚠️ Binance-এ পেমেন্ট করতে চাইলে সরাসরি অ্যাডমিনের সাথে যোগাযোগ করুন।\n"
            "যোগাযোগ করতে 'Support' বাটনে চাপ দিয়ে অ্যাডমিনের আইডিতে মেসেজ দিন।\n\n"
            "কত টাকা পাঠিয়েছেন তা লিখুন:"
        )
    elif step == 't_amt':
        context.user_data['amt'] = msg
        context.user_data['step'] = 't_num'
        await update.message.reply_text("আপনার বিকাশ/নগদ নাম্বার লিখুন সঠিক নাম্বার ব্যবহার করবেন:")
    
    elif step == 't_num':
        await context.bot.send_message(ADMIN_ID, f"💰 টপআপ!\n👤 {user.full_name}\n💵 টাকা: {context.user_data['amt']}\n📱 নাম্বার: {msg}")
        await update.message.reply_text("✅ আপনার রিকোয়েস্ট অ্যাডমিনের কাছে পাঠানো হয়েছে! Support বাটনে ক্লিক করে এডমিনের সাথে যোগাযোগ করেন। এডমিন আপনাকে টাকা এড করে দিবে!")
        context.user_data.clear()

    elif msg == '💰Payout💰':
        context.user_data['step'] = 'p_num'
        await update.message.reply_text("আপনার বিকাশ/নগদ নাম্বার লিখুন! যে নাম্বার থেকে টপআপ করছেন সেই একই নাম্বার দিন:")
    
    elif step == 'p_num':
        context.user_data['num'] = msg
        context.user_data['step'] = 'p_amt'
        await update.message.reply_text("কত টাকা নিতে চান?")
    
    elif step == 'p_amt':
        await context.bot.send_message(ADMIN_ID, f"🔔 পে-আউট!\n👤 {user.full_name}\n📱 নাম্বার: {context.user_data['num']}\n💵 টাকা: {msg}")
        await update.message.reply_text("✅ রিকোয়েস্ট সফল হয়েছে! Payment proofs বাটনে ক্লিক করে আমাদের Payment proofs Channel এ জয়েন হন! ওখানে আপনার পে-আউটের Proofs দেখতে পাবেন! ধন্যবাদ।")
        context.user_data.clear()

    elif msg == '👨‍💻Support👨‍💻':
        await update.message.reply_text("☎️ সাপোর্ট: @GlobalMarketingProfit_bot")
    
    elif msg == '📢Payment Proofs📢':
        await update.message.reply_text("💰 পেমেন্ট প্রুফ: https://t.me/Nayon_Editx")

    elif msg == '🚩Stork Market🏳️‍🌈':
        await update.message.reply_text("🚩 মার্কেট এখন সচল আছে নিশ্চিন্তে ইনভেস্ট করতে পারেন। 😊")

if __name__ == '__main__':
    persistence = PicklePersistence(filepath='bot_data')
    application = ApplicationBuilder().token(TOKEN).persistence(persistence).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling()


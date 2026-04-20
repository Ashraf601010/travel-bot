user_state = {}
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from openpyxl import load_workbook

# =========================
# MAIN MENU
# =========================
reply_keyboard = [
    ['✈️ Flight Search'],
    ['👩‍💼 Chat with Support Team'],
    ['📞 Contact details / Office address']
]

markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)

# =========================
# START
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to YOU Travels Bot!\nPlease choose an option:",
        reply_markup=markup
    )

# =========================
# SUPPORT
# =========================
async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("💬 WhatsApp", url="https://wa.me/93786601010")],
        [InlineKeyboardButton("📩 Telegram", url="https://t.me/youtravels_chat")]
    ]

    await update.message.reply_text(
        "Contact our support team:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================
# SHOW FLIGHTS FROM EXCEL
# =========================
async def show_flights(update: Update, context: ContextTypes.DEFAULT_TYPE, route_filter):

    try:
        wb = load_workbook("flights.xlsx")
        sheet = wb.active
    except:
        await update.message.reply_text("⚠️ flights.xlsx not found.")
        return

    found = False

    for row in sheet.iter_rows(min_row=2, values_only=True):
        if not row:
            continue

        airline, route, time, days, price = row

        if route != route_filter:
            continue

        message = (
            f"✈️ {airline}\n"
            f"Route: {route}\n"
            f"Time: {time}\n"
            f"Days: {days}\n"
            f"Price: {price}"
        )

        wa_text = (
            f"Hello, I want to book:%0A"
            f"{airline}%0A"
            f"{route}%0ATime: {time}%0A"
            f"Days: {days}%0A"
            f"Price: {price}"
        )

        wa_link = f"https://wa.me/93786601010?text={wa_text}"

        keyboard = [
            [InlineKeyboardButton("✅ Book", url=wa_link)]
        ]

        await update.callback_query.message.reply_text(
            message,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        found = True

    if not found:
        await update.callback_query.message.reply_text("No flights found.")

# =========================
# HANDLE USER INPUT
# =========================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text

    # Step 1: Ask for route
    if text == '✈️ Flight Search':
        await show_routes(update, context)

    elif text == '👩‍💼 Chat with Support Team':
        await support(update, context)

    elif text == '📞 Contact details / Office address':
        await update.message.reply_text(
            "📍 Mirza Qaasim main Street, Behind Balkh Radio & TV Station YOU Travel Agency - Mazar-e Sharif, Afghanistan\n گذر میرزا قاسم، عقب رادیو تلویزیون ملی بلخ، شرکت سیاحتی شما - مزارشریف، افغانستان.\n📞 +93 786 60 10 10  -  +93 729 60 10 10  -  +93 780 60 10 10\n E-mail: info@youtravels.af"
        )

    else:
        await update.message.reply_text("Please choose from the menu.")

#==========================
# SHOW ROUTES
#==========================
async def show_routes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        wb = load_workbook("flights.xlsx")
        sheet = wb.active
    except:
        await update.message.reply_text("⚠️ flights.xlsx not found.")
        return

    routes = set()

    for row in sheet.iter_rows(min_row=2, values_only=True):
        if row and row[1]:
            routes.add(row[1])  # route column

    keyboard = []

    for route in routes:
        keyboard.append([InlineKeyboardButton(route, callback_data=route)])

    await update.message.reply_text(
        "Select a route:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

#=========================
# BUTTON CLICK
#=========================
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    route_selected = query.data

    await show_flights(update, context, route_selected)

# =========================
# RUN BOT
# =========================
import os

app = ApplicationBuilder().token(os.getenv("8790688111:AAFG8rTf2qMSzFWB_SKa5CbiafgGyHX1wEk")).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

from telegram.ext import CallbackQueryHandler
app.add_handler(CallbackQueryHandler(button_click))

app.run_polling()
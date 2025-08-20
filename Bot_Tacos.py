from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

# Menú de tacos con precios
MENU = {
    "pastor": {"nombre": "🌮 Taco al Pastor", "precio": 20},
    "suadero": {"nombre": "🥩 Taco de Suadero", "precio": 22},
    "asada": {"nombre": "🔥 Taco de Asada", "precio": 25},
}

# Diccionario temporal para pedidos de cada usuario
user_orders = {}

# 📌 LINK DE GOOGLE FORM (cambia este por tu formulario real)
GOOGLE_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSe5HRxf6ObxtcCUnlIQ1e8eidBDbIcfMsN0tqwhPkWdyfyTWA/viewform?usp=header"

# 📌 Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("Ver Menú 🌮", callback_data="menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "¡Bienvenido al Bot de Tacos! 🌮\nPresiona el botón para ver el menú:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# 📌 Manejo de botones
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "menu":
        # Mostrar el menú con precios
        keyboard = []
        for key, item in MENU.items():
            texto = f"{item['nombre']} - ${item['precio']}"
            keyboard.append([InlineKeyboardButton(texto, callback_data=key)])
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("Aquí está nuestro menú:", reply_markup=reply_markup)

    elif query.data in MENU.keys():
        # Guardar elección del taco
        user_orders[query.from_user.id] = {
            "taco": MENU[query.data]["nombre"],
            "precio": MENU[query.data]["precio"]
        }
        await query.edit_message_text(
            text=f"Has elegido {MENU[query.data]['nombre']} 🌮\n\n¿Cuántos tacos quieres?\n(Escribe el número en el chat)"
        )
        context.user_data["esperando_cantidad"] = True

# 📌 Manejo de texto (cantidad de tacos)
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if context.user_data.get("esperando_cantidad", False):
        try:
            cantidad = int(update.message.text)
            if cantidad <= 0:
                await update.message.reply_text("Por favor escribe un número válido mayor a 0.")
                return

            # Guardamos el pedido
            taco = user_orders[user_id]["taco"]
            precio = user_orders[user_id]["precio"]
            total = cantidad * precio
            user_orders[user_id]["cantidad"] = cantidad
            user_orders[user_id]["total"] = total

            # Respuesta con formulario de Google
            await update.message.reply_text(
                f"✅ Has pedido {cantidad} de {taco}.\n"
                f"💵 Total: ${total}\n\n"
                f"Para completar tu pedido, llena este formulario con tus datos:\n"
                f"[👉 Completar Formulario]({GOOGLE_FORM_URL})",
                parse_mode="Markdown"
            )

            # Reset estado
            context.user_data["esperando_cantidad"] = False

        except ValueError:
            await update.message.reply_text("Por favor escribe un número válido.")

    else:
        # Si no está esperando cantidad, solo responde normal
        await update.message.reply_text("Usa /start para ver el menú 🌮")

# 📌 Función principal
def main():
    app = ApplicationBuilder().token("8185846423:AAFo1oQ-5kbCDoHkffJclMvWCWR5xnMwG-Y").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    app.run_polling()

if __name__ == "__main__":
    main()

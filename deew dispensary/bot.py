from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.error import BadRequest
import random
import asyncio
import os

BOT_TOKEN = "8682666787:AAHhAt1yST1Qt6F2uzj5k2BE4lEND1N0wGM"
STAFF_ID = 8302282238
CONTACT = "https://t.me/MrRobin69"

# ========== PRELOAD IMAGE ONCE ==========
IMAGE_PATH = "Gemini_Generated_Image_4umxsi4umxsi4umx.png"
IMAGE_DELETE_SECONDS = 5
MAX_IMAGE_SHOWS_PER_USER = 2
user_image_count = {}

# Load image bytes once (avoids disk I/O on every click)
try:
    with open(IMAGE_PATH, 'rb') as f:
        IMAGE_BYTES = f.read()
    print("✓ Image preloaded")
except:
    IMAGE_BYTES = None
    print("⚠️ Image not found, will not send")

# ========== MULTI-CURRENCY WALLETS ==========
WALLETS = {
    "Monero (XMR)": "4A252fJCRwdM3JjcRL8nJPUei1rNXTE32KhfcGiYk46uAr49BP7Tc4Aez5x3rAMLdw2i3cqXSHbfXSJMrWeZWm89PjvxHNM",
    "Ethereum (ETH)": "0xc8A70de1E48d39575180562caED0Ca80721F9c69",
    "Bitcoin (BTC)": "bc1qhsx95xnmc088yw9d04alx95egtpzguhsccvrhv",
    "Bitcoin Cash (BCH)": "BcvKBm6GKXJ8q8DrwAKiLJWJdu1SbWpsQSs6Lq7No8vq",
    "Solana (SOL)": "BcvKBm6GKXJ8q8DrwAKiLJWJdu1SbWpsQSs6Lq7No8vq",
}

# ========== PRODUCTS ==========
PRODUCTS = {
    "flwog": {"name":"🌿 OG Kush","price":45,"unit":"g","min":3,"cat":"flower","desc":"Classic potent hybrid"},
    "flwbd": {"name":"🌿 Blue Dream","price":40,"unit":"g","min":3,"cat":"flower","desc":"Sativa-dominant"},
    "flwwc": {"name":"🌿 Wedding Cake","price":50,"unit":"g","min":3,"cat":"flower","desc":"Heavy indica"},
    "flwgl": {"name":"🌿 Gelato #33","price":55,"unit":"g","min":3,"cat":"flower","desc":"Exotic cookies"},
    "flwzk": {"name":"🌿 Zkittlez","price":55,"unit":"g","min":3,"cat":"flower","desc":"Fruity candy"},
    "flwah": {"name":"🌿 Amnesia Haze","price":45,"unit":"g","min":3,"cat":"flower","desc":"Classic sativa"},
    "carpx": {"name":"💨 Packwoods","price":180,"unit":"1g","min":1,"cat":"carts","desc":"Live resin, 90%"},
    "carrv": {"name":"💨 Rove Premier","price":160,"unit":"1g","min":1,"cat":"carts","desc":"Award-winning oil"},
    "carst": {"name":"💨 Stiiizy Pod","price":170,"unit":"pod","min":1,"cat":"carts","desc":"Battery + pod"},
    "carbq": {"name":"💨 Boutiq Live Resin","price":200,"unit":"1g","min":1,"cat":"carts","desc":"Solventless"},
    "gumsp": {"name":"🍬 Stoney Patch 400mg","price":120,"unit":"bag","min":1,"cat":"gummies","desc":"10x40mg"},
    "gumnr": {"name":"🍬 Nerds Rope 500mg","price":140,"unit":"rope","min":1,"cat":"gummies","desc":"Sour rope"},
    "gumsp2":{"name":"🍬 Sour Patch 300mg","price":100,"unit":"bag","min":1,"cat":"gummies","desc":"Assorted"},
    "gumls": {"name":"🍬 Life Savers 600mg","price":160,"unit":"pack","min":1,"cat":"gummies","desc":"Fruit rings"},
    "reslv": {"name":"🔥 Live Resin 1g","price":120,"unit":"g","min":1,"cat":"resin","desc":"High terpene"},
    "resrs": {"name":"🔥 Hash Rosin 1g","price":150,"unit":"g","min":1,"cat":"resin","desc":"Solventless 70-80%"},
    "resdm": {"name":"🔥 THCa Diamonds 1g","price":140,"unit":"g","min":1,"cat":"resin","desc":"99% pure"},
}
CATEGORIES = {"flower":"🌱 FLOWER (3g min)","carts":"💨 CARTRIDGES","gummies":"🍬 EDIBLE GUMMIES","resin":"🔥 CONCENTRATES"}
DROPS = [
    "📍 Behind AC unit, grey rock - JLT cluster R",
    "📍 Third planter from left, south side - Marina Walk",
    "📍 Parking B2 pillar 7 - DIFC",
    "📍 Electrical box near trash chute - Dubai Silicon Oasis",
    "📍 Under staircase 3B - International City"
]

carts = {}
orders = {}
order_counter = 2000

# ========== HELPER: FIRE-AND-FORGET IMAGE ==========
async def send_image_background(chat_id, user_id, context):
    """Send preloaded image in background, auto-delete, max 2 times per user."""
    count = user_image_count.get(user_id, 0)
    if count >= MAX_IMAGE_SHOWS_PER_USER or IMAGE_BYTES is None:
        return
    user_image_count[user_id] = count + 1
    try:
        msg = await context.bot.send_photo(chat_id=chat_id, photo=IMAGE_BYTES)
        await asyncio.sleep(IMAGE_DELETE_SECONDS)
        await msg.delete()
    except:
        pass

# ========== HELPER: SAFE EDIT ==========
async def safe_edit(message, text, reply_markup=None, parse_mode="Markdown"):
    try:
        await message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except BadRequest as e:
        if "Message is not modified" not in str(e):
            raise

# ========== UI ==========
async def show_main_menu(update, context, user_id=None, message=None):
    import random
    menu_texts = [
        "🍃 *DXB GREENLINE*\nLive menu • Dead drops • 24h\n〰️〰️〰️〰️〰️〰️〰️\n👇 *Tap a category*",
        "🍃 *DXB GREENLINE*\nSame-day drops • Crypto only\n〰️〰️〰️〰️〰️〰️〰️\n👉 *What you need:*",
        "🍃 *DXB GREENLINE*\nVerified • Discreet • Fast\n〰️〰️〰️〰️〰️〰️〰️\n👇 *Browse the menu*",
    ]
    text = random.choice(menu_texts)
    keyboard = [
        [InlineKeyboardButton("🌱 FLOWER", callback_data="cat_flower"), InlineKeyboardButton("💨 CARTS", callback_data="cat_carts")],
        [InlineKeyboardButton("🍬 GUMMIES", callback_data="cat_gummies"), InlineKeyboardButton("🔥 RESIN", callback_data="cat_resin")],
        [InlineKeyboardButton("🛒 VIEW CART", callback_data="view_cart"), InlineKeyboardButton("📞 SUPPORT", callback_data="info")]
    ]
    if message:
        await safe_edit(message, text, InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
async def show_category(category, update, context, query):
    prods = {k:v for k,v in PRODUCTS.items() if v["cat"]==category}
    text = f"*{CATEGORIES[category]}*\n\n"
    buttons = []
    for pid,p in prods.items():
        text += f"{p['name']} — {p['price']} AED/{p['unit']} (min {p['min']})\n   _{p['desc']}_\n\n"
        buttons.append([InlineKeyboardButton(f"➕ Add {p['name']}", callback_data=f"add_{pid}")])
    buttons.append([InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")])
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="Markdown")

async def add_to_cart(user_id, pid, qty=1):
    if user_id not in carts:
        carts[user_id] = {"items":{}, "total":0}
    p = PRODUCTS[pid]
    carts[user_id]["items"][pid] = carts[user_id]["items"].get(pid,0)+qty
    carts[user_id]["total"] += p["price"]*qty

async def remove_from_cart(user_id, pid):
    if user_id not in carts or pid not in carts[user_id]["items"]:
        return
    qty = carts[user_id]["items"][pid]
    p = PRODUCTS[pid]
    carts[user_id]["total"] -= p["price"]*qty
    del carts[user_id]["items"][pid]
    if not carts[user_id]["items"]:
        del carts[user_id]

def get_cart_keyboard(user_id):
    cart = carts.get(user_id, {"items":{}, "total":0})
    if not cart["items"]:
        return InlineKeyboardMarkup([[InlineKeyboardButton("🛒 Cart empty", callback_data="noop")]])
    buttons = [[InlineKeyboardButton(f"❌ {PRODUCTS[pid]['name']} x{qty} - {qty*PRODUCTS[pid]['price']} AED", callback_data=f"rem_{pid}")] for pid,qty in cart["items"].items()]
    buttons.append([InlineKeyboardButton("✅ CHECKOUT", callback_data="checkout")])
    buttons.append([InlineKeyboardButton("🗑 Clear cart", callback_data="clear_cart")])
    buttons.append([InlineKeyboardButton("🔙 Back to menu", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)

# ========== BOT HANDLERS ==========
async def start(update, context):
    await show_main_menu(update, context)

async def button_handler(update, context):
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Fire-and-forget image (does not block response)
    asyncio.create_task(send_image_background(chat_id, user_id, context))

    try:
        await query.answer()
    except:
        pass

    data = query.data

    if data == "main_menu":
        await show_main_menu(update, context, user_id=user_id, message=query.message)
    elif data.startswith("cat_"):
        await show_category(data[4:], update, context, query)
    elif data.startswith("add_"):
        pid = data[4:]
        if pid not in PRODUCTS:
            await query.edit_message_text("Invalid product.")
            return
        await add_to_cart(user_id, pid, 1)
        await query.edit_message_text(f"✅ Added {PRODUCTS[pid]['name']} to cart.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛒 View Cart", callback_data="view_cart"), InlineKeyboardButton("🔙 Menu", callback_data="main_menu")]]))
    elif data == "view_cart":
        cart = carts.get(user_id, {"items":{}, "total":0})
        if not cart["items"]:
            await query.edit_message_text("Cart empty.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Shop", callback_data="main_menu")]]))
            return
        text = "*🛒 YOUR CART*\n\n" + "\n".join([f"{PRODUCTS[pid]['name']} x{qty} = {qty*PRODUCTS[pid]['price']} AED" for pid,qty in cart["items"].items()]) + f"\n\n*Total: {cart['total']} AED*\n\nMinimum order: 150 AED"
        await query.edit_message_text(text, reply_markup=get_cart_keyboard(user_id), parse_mode="Markdown")
    elif data.startswith("rem_"):
        pid = data[4:]
        await remove_from_cart(user_id, pid)
        await query.edit_message_text("Cart updated.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛒 View Cart", callback_data="view_cart")]]))
    elif data == "clear_cart":
        if user_id in carts:
            del carts[user_id]
        await query.edit_message_text("Cart cleared.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Shop", callback_data="main_menu")]]))
    elif data == "checkout":
        cart = carts.get(user_id)
        if not cart or not cart["items"]:
            await query.edit_message_text("Cart empty")
            return
        if cart["total"] < 150:
            await query.edit_message_text(f"Minimum 150 AED. Your total: {cart['total']} AED")
            return
        global order_counter
        oid = f"DXB{order_counter}"
        order_counter += 1
        orders[oid] = {"user_id": user_id, "items": cart["items"].copy(), "total": cart["total"], "status": "awaiting_payment"}
        del carts[user_id]
        pay_text = f"**Order {oid}**\nTotal: {cart['total']} AED\n\nSend EXACT amount in any currency:\n\n"
        for cur, addr in WALLETS.items():
            pay_text += f"💸 {cur}\n`{addr}`\n\n"
        pay_text += f"**Memo:** {oid}\n\nClick 'I have paid' after sending."
        await query.edit_message_text(pay_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ I HAVE PAID", callback_data=f"paid_{oid}")]]), parse_mode="Markdown")
    elif data.startswith("paid_"):
        oid = data[5:]
        if oid not in orders:
            await query.edit_message_text("Order not found")
            return
        orders[oid]["status"] = "payment_reported"
        await query.edit_message_text(f"Payment reported for {oid}. Staff verifies within 12h.\nContact {CONTACT} if urgent.")
        items_str = "\n".join([f"{PRODUCTS[pid]['name']} x{qty}" for pid,qty in orders[oid]["items"].items()])
        await context.bot.send_message(STAFF_ID, f"🔔 PAYMENT: {oid}\nUser: {orders[oid]['user_id']}\nItems:\n{items_str}\nTotal: {orders[oid]['total']} AED\n\n/confirm {oid}")
    elif data == "info":
        await query.edit_message_text(f"📋 *Rules & Support*\n- Min order 150 AED\n- Delivery within 24h after confirm\n- Dead drops only\n- Contact: {CONTACT}\n\n🔒 OPSEC: Never share this chat.", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="main_menu")]]))
    elif data == "noop":
        pass

# Staff commands
async def confirm(update, context):
    if update.effective_user.id != STAFF_ID:
        return
    if not context.args:
        await update.message.reply_text("/confirm ORDER_ID")
        return
    oid = context.args[0]
    if oid not in orders:
        await update.message.reply_text("Order not found")
        return
    drop = random.choice(DROPS)
    user = orders[oid]["user_id"]
    await context.bot.send_message(user, f"✅ Order {oid} CONFIRMED\nPickup: {drop}\nCollect within 24h.\nSend /start for new orders.")
    orders[oid]["status"] = "completed"
    await update.message.reply_text(f"Drop sent for {oid}")

async def orders_list(update, context):
    if update.effective_user.id != STAFF_ID:
        return
    pending = [f"{oid}: {o['total']} AED - {o['status']}" for oid,o in orders.items() if o['status'] in ("awaiting_payment","payment_reported")]
    await update.message.reply_text("\n".join(pending) if pending else "No pending orders.")

async def cancel(update, context):
    if update.effective_user.id != STAFF_ID:
        return
    if not context.args:
        await update.message.reply_text("/cancel ORDER_ID")
        return
    oid = context.args[0]
    if oid in orders:
        del orders[oid]
        await update.message.reply_text(f"Cancelled {oid}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("confirm", confirm))
    app.add_handler(CommandHandler("orders", orders_list))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("="*40)
    print("   DXB GREENLINE BOT - FAST")
    print("   Preloaded image, fire-and-forget")
    print("="*40)
    app.run_polling()

if __name__ == "__main__":
    main()
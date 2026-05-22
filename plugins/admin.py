import asyncio
import os
import random
import sys
import time
from pyrogram import Client, filters, __version__
from pyrogram.enums import ParseMode, ChatAction, ChatMemberStatus, ChatType
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, ReplyKeyboardMarkup, ChatMemberUpdated, ChatPermissions
from pyrogram.errors.exceptions.bad_request_400 import UserNotParticipant, InviteHashEmpty, ChatAdminRequired, PeerIdInvalid, UserIsBlocked, InputUserDeactivated
from config import *
from helper_func import *
from database.database import *



# Commands for adding admins by owner
@Client.on_message(filters.command('add_admin') & filters.private & filters.user(OWNER_ID))
async def add_admins(client: Client, message: Message):
    pro = await message.reply("<b><i>ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ..</i></b>", quote=True)
    check = 0
    admin_ids = await db.get_all_admins()
    admins = message.text.split()[1:]

    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("ᴄʟᴏsᴇ", callback_data="close")]])

    if not admins:
        return await pro.edit(
            "<b>You need to provide user ID(s) to add as admin.</b>\n\n"
            "<b>Usage:</b>\n"
            "<code>/add_admin [user_id]</code> — Add one or more user IDs\n\n"
            "<b>Example:</b>\n"
            "<code>/add_admin 1234567890 9876543210</code>",
            reply_markup=reply_markup
        )

    admin_list = ""
    for id in admins:
        try:
            id = int(id)
        except:
            admin_list += f"<blockquote><b>Invalid ID: <code>{id}</code></b></blockquote>\n"
            continue

        if id in admin_ids:
            admin_list += f"<blockquote><b>ID <code>{id}</code> already exists.</b></blockquote>\n"
            continue

        id = str(id)
        if id.isdigit() and len(id) == 10:
            admin_list += f"<b><blockquote>(ID: <code>{id}</code>) added.</blockquote></b>\n"
            check += 1
        else:
            admin_list += f"<blockquote><b>Invalid ID: <code>{id}</code></b></blockquote>\n"

    if check == len(admins):
        for id in admins:
            await db.add_admin(int(id))
        await pro.edit(f"<b>✅ Admin(s) added successfully:</b>\n\n{admin_list}", reply_markup=reply_markup)
    else:
        await pro.edit(
            f"<b>❌ Some errors occurred while adding admins:</b>\n\n{admin_list.strip()}\n\n"
            "<b><i>Please check and try again.</i></b>",
            reply_markup=reply_markup
        )


@Client.on_message(filters.command('deladmin') & filters.private & filters.user(OWNER_ID))
async def delete_admins(client: Client, message: Message):
    pro = await message.reply("<b><i>ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ..</i></b>", quote=True)
    admin_ids = await db.get_all_admins()
    admins = message.text.split()[1:]

    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("ᴄʟᴏsᴇ", callback_data="close")]])

    if not admins:
        return await pro.edit(
            "<b>Please provide valid admin ID(s) to remove.</b>\n\n"
            "<b>Usage:</b>\n"
            "<code>/deladmin [user_id]</code> — Remove specific IDs\n"
            "<code>/deladmin all</code> — Remove all admins",
            reply_markup=reply_markup
        )

    if len(admins) == 1 and admins[0].lower() == "all":
        if admin_ids:
            for id in admin_ids:
                await db.del_admin(id)
            ids = "\n".join(f"<blockquote><code>{admin}</code> ✅</blockquote>" for admin in admin_ids)
            return await pro.edit(f"<b>⛔️ All admin IDs have been removed:</b>\n{ids}", reply_markup=reply_markup)
        else:
            return await pro.edit("<b><blockquote>No admin IDs to remove.</blockquote></b>", reply_markup=reply_markup)

    if admin_ids:
        passed = ''
        for admin_id in admins:
            try:
                id = int(admin_id)
            except:
                passed += f"<blockquote><b>Invalid ID: <code>{admin_id}</code></b></blockquote>\n"
                continue

            if id in admin_ids:
                await db.del_admin(id)
                passed += f"<blockquote><code>{id}</code> ✅ Removed</blockquote>\n"
            else:
                passed += f"<blockquote><b>ID <code>{id}</code> not found in admin list.</b></blockquote>\n"

        await pro.edit(f"<b>⛔️ Admin removal result:</b>\n\n{passed}", reply_markup=reply_markup)
    else:
        await pro.edit("<b><blockquote>No admin IDs available to delete.</blockquote></b>", reply_markup=reply_markup)


@Client.on_message(filters.command('admins') & filters.private & admin)
async def get_admins(client: Client, message: Message):
    pro = await message.reply("<b><i>ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ..</i></b>", quote=True)
    admin_ids = await db.get_all_admins()

    if not admin_ids:
        admin_list = "<b><blockquote>❌ No admins found.</blockquote></b>"
    else:
        admin_list = "\n".join(f"<b><blockquote>ID: <code>{id}</code></blockquote></b>" for id in admin_ids)

    reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton("ᴄʟᴏsᴇ", callback_data="close")]])
    await pro.edit(f"<b>⚡ Current Admin List:</b>\n\n{admin_list}", reply_markup=reply_markup)

@Client.on_message(filters.command('stats') & filters.private & admin)
async def stats(client: Client, message: Message):
    from datetime import datetime
    import pytz
    ist = pytz.timezone("Asia/Kolkata")
    now = datetime.now(ist)
    delta = now - client.uptime
    uptime = get_readable_time(delta.total_seconds())
    await message.reply(BOT_STATS_TEXT.format(uptime=uptime), quote=True)

@Client.on_message(filters.command('users') & filters.private & admin)
async def get_users(client: Client, message: Message):
    msg = await message.reply("<b>🔍 Fᴇᴛᴄʜɪɴɢ Usᴇʀ Sᴛᴀᴛɪsᴛɪᴄs...</b>", quote=True)
    users = await db.full_userbase()
    await msg.edit(f"<b>📊 Tᴏᴛᴀʟ Usᴇʀs:</b> <code>{len(users)}</code>")


@Client.on_callback_query(filters.regex(r"^(set_gate_|refresh_panel|toggle_shorten_admins)"))
async def handle_gate_settings(client: Client, query: CallbackQuery):
    if query.data == "refresh_panel":
        return await admin_panel(client, query)

    if query.data == "toggle_shorten_admins":
        settings = await db.get_settings()
        new_status = not settings.get('shorten_admins', True)
        await db.update_settings({"shorten_admins": new_status})
        await query.answer(f"Shorten Admins: {'ENABLED' if new_status else 'DISABLED'}")
        return await admin_panel(client, query)

    admin_id = query.from_user.id
    if not await db.admin_exist(admin_id) and admin_id != OWNER_ID:
        return await query.answer("Access Denied!", show_alert=True)

    setting_type = query.data.replace("set_gate_", "")

    mapping = {
        "website": ("website_url", "Send the new **Website URL** (e.g. `https://hunter-deploy.onrender.com`)"),
        "shortener": ("shortener_url", "Send the new **Shortener Domain** (e.g. `arolinks.com`)"),
        "api": ("shortener_api", "Send the new **Shortener API Key**"),
        "wrap": ("wrap_url", "Send the new **Wrap URL** (Full query URL)"),
        "whitelist": ("whitelist_domains", "Send comma-separated **Whitelist Domains** (e.g. `google.com,github.com`)"),
    }

    if setting_type not in mapping:
        return await query.answer("Invalid Setting!")

    db_key, prompt = mapping[setting_type]

    await query.message.delete()
    db.busy_admins.add(admin_id)
    try:
        msg = await client.ask(
            chat_id=query.message.chat.id,
            text=f"✏️ **Updating Setting**\n\n{prompt}\n\n/cancel to stop",
            filters=filters.text,
            timeout=60
        )
        if msg.text.lower() == "/cancel":
            await client.send_message(query.message.chat.id, "❌ **Update Cancelled.**")
            return await admin_panel(client, msg)

        value = msg.text.strip()

        # Simple normalization for URLs
        if setting_type in ["website", "shortener"] and not value.startswith(("http://", "https://")):
            value = "https://" + value

        await db.update_settings({db_key: value})
        await client.send_message(query.message.chat.id, f"✅ **{setting_type.replace('_', ' ').title()} updated successfully!**")

        # Return to panel
        await admin_panel(client, msg)

    except asyncio.TimeoutError:
        await client.send_message(query.message.chat.id, "❌ **Request Timed Out.**")
    finally:
        db.busy_admins.discard(admin_id)


@Client.on_message(filters.command('panel') & filters.private & admin)
async def admin_panel(client: Client, message: Message):
    settings = await db.get_settings()

    text = (
        "<b>🛡️ AUTHENTICATION GATE CONTROL PANEL</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🌐 <b>Website:</b> <code>{settings.get('website_url')}</code>\n"
        f"🔗 <b>Endpoint:</b> <code>{settings.get('shortener_url')}</code>\n"
        f"🔑 <b>API Key:</b> <code>{settings.get('shortener_api')[:8]}...</code>\n"
        f"🎁 <b>Wrap URL:</b> <code>{settings.get('wrap_url')[:30]}...</code>\n"
        f"⚪ <b>Whitelist:</b> <code>{len(settings.get('whitelist_domains', '').split(',')) if settings.get('whitelist_domains') else 0} domains</code>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "<i>Select a parameter below to modify its value:</i>"
    )

    shorten_admins_status = "ENABLED" if settings.get('shorten_admins', True) else "DISABLED"

    buttons = [
        [InlineKeyboardButton("🌐 WEBSITE URL", callback_data="set_gate_website"),
         InlineKeyboardButton("🔗 SHORTENER URL", callback_data="set_gate_shortener")],
        [InlineKeyboardButton("🔑 API KEY", callback_data="set_gate_api"),
         InlineKeyboardButton("🎁 WRAP URL", callback_data="set_gate_wrap")],
        [InlineKeyboardButton("⚪ WHITELIST DOMAINS", callback_data="set_gate_whitelist")],
        [InlineKeyboardButton(f"👤 SHORTEN ADMINS: {shorten_admins_status}", callback_data="toggle_shorten_admins")],
        [InlineKeyboardButton("🔄 REFRESH", callback_data="refresh_panel"),
         InlineKeyboardButton("❌ CLOSE", callback_data="close")]
    ]

    if isinstance(message, CallbackQuery):
        await message.message.edit_text(text, reply_markup=InlineKeyboardMarkup(buttons))
    else:
        await message.reply_text(text, reply_markup=InlineKeyboardMarkup(buttons))


@Client.on_message(filters.command(['shortner', 'shortener']) & filters.private & admin)
async def shortner_toggle(client: Client, message: Message):
    settings = await db.get_settings()

    if len(message.command) < 2:
        status = "ENABLED" if settings.get('shortener_active') else "DISABLED"
        url = settings.get('shortener_url', 'Not Set')
        api = settings.get('shortener_api', 'Not Set')
        return await message.reply(
            f"<b>📊 Shortener Status:</b> <code>{status}</code>\n"
            f"<b>🔗 Domain:</b> <code>{url}</code>\n"
            f"<b>🔑 API Key:</b> <code>{api}</code>\n\n"
            "<b>Usage:</b>\n"
            "• <code>/shortener on</code> - Enable & Configure\n"
            "• <code>/shortener off</code> - Disable"
        )

    choice = message.command[1].lower()

    if choice == "off":
        await db.update_settings({"shortener_active": False})
        return await message.reply("✅ <b>Shortener disabled. Users will now receive file content directly.</b>")

    elif choice == "on":
        # Check if credentials already exist
        if settings.get('shortener_url') and settings.get('shortener_api'):
            await db.update_settings({"shortener_active": True})
            return await message.reply("✅ <b>Shortener enabled using existing credentials!</b>")

        db.busy_admins.add(message.from_user.id)
        try:
            # Step 1: Ask for Shortener URL
            url_msg = await client.ask(
                chat_id=message.chat.id,
                text="<b>Send the Shortener Domain URL.</b>\n(Example: <code>arolinks.com</code>)",
                filters=filters.text,
                timeout=60
            )
            if url_msg.text.startswith("/"):
                return await message.reply("❌ <b>Action Cancelled.</b>")

            # Clean and normalize input
            shortener_url = url_msg.text.strip().lower().rstrip('/')

            # Auto-prefix https:// if missing for API calls
            if not shortener_url.startswith(("http://", "https://")):
                shortener_url = "https://" + shortener_url

            # Step 2: Ask for API Key
            api_msg = await client.ask(
                chat_id=message.chat.id,
                text="<b>Send your API Key for this shortener. (Example: <code>6b826b...</code>)</b>",
                filters=filters.text,
                timeout=60
            )
            if api_msg.text.startswith("/"):
                return await message.reply("❌ <b>Action Cancelled.</b>")
            shortener_api = api_msg.text.strip()

            # Update DB
            await db.update_settings({
                "shortener_active": True,
                "shortener_url": shortener_url,
                "shortener_api": shortener_api
            })

            await message.reply(
                f"✅ <b>Shortener successfully enabled!</b>\n\n"
                f"<b>🔗 Domain:</b> <code>{shortener_url}</code>\n"
                f"<b>🔑 API Key:</b> <code>{shortener_api[:5]}***</code>\n\n"
                "<i>Verification is now active for all users.</i>"
            )

        except asyncio.TimeoutError:
            await message.reply("❌ <b>Request Timed Out. Please try again.</b>")
        except Exception as e:
            await message.reply(f"❌ <b>Error:</b> <code>{e}</code>")
    else:
        await message.reply("<b>Invalid choice! Use <code>on</code> or <code>off</code>.</b>")

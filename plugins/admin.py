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

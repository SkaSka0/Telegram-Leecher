# copyright 2024 © Xron Trix | https://github.com/Xrontrix10


import logging, os
from pyrogram import filters
from datetime import datetime
from asyncio import sleep, get_event_loop, wait
from telegram_leecher import tg_bot, OWNER
from telegram_leecher.utility.handler import cancelTask
from .utility.constants import AUTO_DELETE_SECONDS
from .utility.variables import BOT, MSG, BotTimes, Paths, TaskMode, TaskType
from .utility.task_manager import taskScheduler, task_starter
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from .utility.variables import BOT, MSG, BotTimes, Paths, MediaInbox
from .downlader.telegram import media_Of, media_Name
from ._version import __version__, details, version_text
from .utility.helper import (
    isLink,
    normalize_header,
    setThumbnail,
    message_deleter,
    send_settings,
    split_sources_named,
    skipped_notice,
    argValue,
    names_notice,
    headerArg,
)

owner_only = filters.user(OWNER)

src_request_msg = None

def mode_keyboard():
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Regular", TaskType.NORMAL)],
            [
                InlineKeyboardButton("Compress", callback_data=TaskType.ZIP),
                InlineKeyboardButton("Extract", callback_data=TaskType.UNZIP),
            ],
            [InlineKeyboardButton("UnDoubleZip", callback_data=TaskType.UNDZIP)],
        ]
    )


def mode_prompt_text():
    return f"<b>🐹 Select Type of {BOT.Mode.mode.capitalize()} You Want » </b>\n\nRegular:<i> Normal file upload</i>\nCompress:<i> Zip file upload</i>\nExtract:<i> extract before upload</i>\nUnDoubleZip:<i> Unzip then compress</i>"


async def drop_mode_prompt():
    """Delete the active mode prompt, if any."""
    prompt, MSG.mode_prompt = MSG.mode_prompt, None
    MediaInbox.reset_pending()
    if prompt:
        try:
            await prompt.delete()
        except Exception as e:
            logging.info(f"Could not delete the old mode prompt: {e}")


def claim_prompt(message) -> bool:
    """Reserve the task slot for this prompt. No await, so two taps cannot both pass."""
    if (
        not BOT.State.started
        or BOT.State.task_going
        or MSG.mode_prompt is None
        or message.id != MSG.mode_prompt.id
    ):
        return False
    BOT.State.task_going = True
    BOT.State.started = False
    MSG.mode_prompt = None
    return True


@tg_bot.on_message(filters.command("start") & filters.private & owner_only)
async def start(client, message):
    await message.delete()
    text = (
        "**Hey There, 👋🏼 It's Telegram Leecher**\n\n"
        "✦ I am a Powerful File Transloading Bot 🚀\n"
        "⇅ I can Transfer Files To Telegram or Your Local Disk From Various Sources 🦐\n\n"
        "⌬ Version: <code>v" + __version__ + "</code>"
    )
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Repository 🦄", url="https://github.com/SkaSka0/Telegram-Leecher")]]
    )
    await message.reply_text(text, reply_markup=keyboard)

@tg_bot.on_message(filters.command("version") & filters.private & owner_only)
async def version(client, message):
    await message.reply_text(f"<code>{details()}</code>", quote=True)


@tg_bot.on_message(filters.command("tupload") & filters.private & owner_only)
async def telegram_upload(client, message):
    global src_request_msg
    BOT.Mode.mode = TaskMode.LEECH
    BOT.Mode.ytdl = False

    text = "<b>⚡ Send Me DOWNLOAD LINK(s) 🔗»</b>\n\n🦀 Follow the below pattern\n\n<code>https//linktofile1.mp4\nhttps//linktofile2.mp4\n[Custom name space.mp4]\n{Password for zipping}\n(Password for unzip)\n\n📎 Or send the file(s) directly.</code>"

    src_request_msg = await task_starter(message, text)


@tg_bot.on_message(filters.command("lcupload") & filters.private & owner_only)
async def local_cloud_upload(client, message):
    global src_request_msg
    BOT.Mode.mode = TaskMode.LOCAL_MIRROR
    BOT.Mode.ytdl = False

    text = "<b>⚡ Send Me DOWNLOAD LINK(s) 🔗»</b>\n\n🦀 Follow the below pattern\n\n<code>https//linktofile1.mp4\nhttps//linktofile2.mp4\n[Custom name space.mp4]\n{Password for zipping}\n(Password for unzip)</code>\n\n📎 Or send the file(s) directly."

    src_request_msg = await task_starter(message, text)

@tg_bot.on_message(filters.command("drupload") & filters.private & owner_only)
async def directory_upload(client, message):
    global src_request_msg
    BOT.Mode.mode = TaskMode.DIR_LEECH
    BOT.Mode.ytdl = False

    text = "<b>⚡ Send Me FOLDER PATH 🔗»</b>\n\n🦀 Below is an example\n\n<code>/home/user/Downloads/bot</code>\n\n<i>Only paths inside your home folder are accepted.</i>"
    
    src_request_msg = await task_starter(message, text)


@tg_bot.on_message(filters.command("ytupload") & filters.private & owner_only)
async def yt_upload(client, message):
    global src_request_msg
    BOT.Mode.mode = TaskMode.LEECH
    BOT.Mode.ytdl = True

    text = "<b>⚡ Send YTDL DOWNLOAD LINK(s) 🔗»</b>\n\n🦀 Follow the below pattern\n\n<code>https//linktofile1.mp4\nhttps//linktofile2.mp4\n[Custom name space.mp4]\n{Password for zipping}</code>"

    src_request_msg = await task_starter(message, text)


@tg_bot.on_message(filters.command("settings") & filters.private & owner_only)
async def settings(client, message):
    if message.chat.id == OWNER:
        await message.delete()
        await send_settings(client, message, message.id, True)


@tg_bot.on_message(filters.reply & owner_only)
async def setPrefix(client, message):
    if BOT.State.prefix:
        BOT.Setting.prefix = message.text
        BOT.State.prefix = False

        await send_settings(client, message, message.reply_to_message_id, False)
        await message.delete()
    elif BOT.State.suffix:
        BOT.Setting.suffix = message.text
        BOT.State.suffix = False

        await send_settings(client, message, message.reply_to_message_id, False)
        await message.delete()


@tg_bot.on_message(filters.create(isLink) & ~filters.photo & owner_only)
async def handle_url(client, message):

    # Reset
    BOT.Options.custom_name = ""
    BOT.Options.zip_pswd = ""
    BOT.Options.unzip_pswd = ""
    BOT.Options.referer = ""
    BOT.Options.origin = ""
    BOT.SOURCE_NAMES = []

    if src_request_msg:
        await src_request_msg.delete()
    if BOT.State.task_going == False and BOT.State.started:
        await drop_mode_prompt()
        temp_source = [l.strip() for l in message.text.splitlines() if l.strip()]
        
        # Argument lines sit at the bottom of the message, in any order:
        # [name] (one per link), {zip password}, (unzip password),
        # referer: URL and origin: URL.
        names = []
        while temp_source:
            line = temp_source[-1]
            header = headerArg(line)
            if line[0] not in "[{(" and header is None:
                break
            temp_source.pop()
            if header is not None:
                key, raw = header
                clean = normalize_header(key, raw)
                if clean is None:
                    await message.reply_text(
                        f"<b>⚠️ No task was started</b>\n"
                        f"<i>The <code>{key}</code> line needs a valid http(s) URL. "
                        "Send your links again.</i>",
                        quote=True,
                    )
                    return
                setattr(BOT.Options, key, clean)
                continue
            value = argValue(line)
            if line[0] == "[":
                names.insert(0, value.strip())
            elif line[0] == "{":
                BOT.Options.zip_pswd = value
            else:
                BOT.Options.unzip_pswd = value

        dir_mode = BOT.Mode.mode == TaskMode.DIR_LEECH
        if len(names) == 1:
            # A single [name] keeps its old meaning: the archive name
            # (Compress) or the name of the one downloaded file (Regular).
            BOT.Options.custom_name = names.pop()
        elif len(names) > 1 and (dir_mode or len(names) != len(temp_source)):
            await message.reply_text(
                names_notice(len(names), len(temp_source), dir_mode), quote=True
            )
            return

        temp_source, skipped, source_names = split_sources_named(
            temp_source, names, BOT.Mode.mode
        )
        if skipped:
            await message.reply_text(
                skipped_notice(skipped, nothing_valid=not temp_source), quote=True
            )
        if not temp_source:
            return

        BOT.SOURCE = temp_source
        BOT.SOURCE_NAMES = source_names

        MSG.mode_prompt = await message.reply_text(
            text=mode_prompt_text(), reply_markup=mode_keyboard(), quote=True
        )
    elif BOT.State.started:
        await message.delete()
        await message.reply_text(
            "<i>I am Already Working ! Please Wait Until I finish 😣!!</i>"
        )


@tg_bot.on_callback_query(owner_only)
async def handle_options(client, callback_query):

    if callback_query.data in list(TaskType):
        if not claim_prompt(callback_query.message):
            await callback_query.answer("This prompt is no longer valid")
            try:
                await callback_query.message.delete()
            except Exception as e:
                logging.info(f"Could not delete the stale prompt: {e}")
            return

        try:
            BOT.Mode.type = TaskType(callback_query.data)
            MediaInbox.reset_pending()
            await callback_query.message.delete()
            reply_id = callback_query.message.reply_to_message_id
            if reply_id:
                await tg_bot.delete_messages(
                    chat_id=callback_query.message.chat.id,
                    message_ids=reply_id,
                )
            MSG.status_msg = await tg_bot.send_message(
                chat_id=OWNER,
                text="#STARTING_TASK\n\n**Starting your task in a few Seconds...🦐**",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("Cancel ❌", callback_data="cancel")]]
                ),
            )
            BotTimes.start_time = datetime.now()
            task = BOT.TASK = get_event_loop().create_task(taskScheduler())
            await wait({task})  # a cancelled task must not kill this worker
            if not task.cancelled():
                task.result()  # surface real errors to the dispatcher log
        finally:
            # Without this, a failed send would leave the bot "busy" forever.
            BOT.State.task_going = False

    elif callback_query.data == "video":
        keyboard = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Split Videos", callback_data="split-true"),
                    InlineKeyboardButton("Zip Videos", callback_data="split-false"),
                ],
                [
                    InlineKeyboardButton("Convert", callback_data="convert-true"),
                    InlineKeyboardButton(
                        "Don't Convert", callback_data="convert-false"
                    ),
                ],
                [
                    InlineKeyboardButton("To » Mp4", callback_data="mp4"),
                    InlineKeyboardButton("To » Mkv", callback_data="mkv"),
                ],
                [
                    InlineKeyboardButton("High Quality", callback_data="q-High"),
                    InlineKeyboardButton("Low Quality", callback_data="q-Low"),
                ],
                [InlineKeyboardButton("Back ⏎", callback_data="back")],
            ]
        )
        await callback_query.message.edit_text(
            f"CHOOSE YOUR DESIRED OPTION ⚙️ »\n\n╭⌬ CONVERT » <code>{BOT.Setting.convert_video}</code>\n├⌬ SPLIT » <code>{BOT.Setting.split_video}</code>\n├⌬ OUTPUT FORMAT » <code>{BOT.Options.video_out}</code>\n╰⌬ OUTPUT QUALITY » <code>{BOT.Setting.convert_quality}</code>",
            reply_markup=keyboard,
        )
    elif callback_query.data == "caption":
        keyboard = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Monospace", callback_data="code-Monospace"),
                    InlineKeyboardButton("Bold", callback_data="b-Bold"),
                ],
                [
                    InlineKeyboardButton("Italic", callback_data="i-Italic"),
                    InlineKeyboardButton("Underlined", callback_data="u-Underlined"),
                ],
                [InlineKeyboardButton("Regular", callback_data="p-Regular")],
            ]
        )
        await callback_query.message.edit_text(
            "CHOOSE YOUR CAPTION FONT STYLE »\n\n⌬ <code>Monospace</code>\n⌬ Regular\n⌬ <b>Bold</b>\n⌬ <i>Italic</i>\n⌬ <u>Underlined</u>",
            reply_markup=keyboard,
        )
    elif callback_query.data == "thumb":
        keyboard = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Delete Thumbnail", callback_data="del-thumb"),
                ],
                [
                    InlineKeyboardButton("Go Back ⏎", callback_data="back"),
                ],
            ]
        )
        thmb_ = "None" if not BOT.Setting.thumbnail else "Exists"
        await callback_query.message.edit_text(
            f"CHOOSE YOUR THUMBNAIL SETTINGS »\n\n⌬ Thumbnail » {thmb_}\n⌬ Send an Image to set as Your Thumbnail",
            reply_markup=keyboard,
        )
    elif callback_query.data == "del-thumb":
        if BOT.Setting.thumbnail:
            os.remove(Paths.THMB_PATH)
        BOT.Setting.thumbnail = False
        await send_settings(
            client, callback_query.message, callback_query.message.id, False
        )
    elif callback_query.data == "set-prefix":
        await callback_query.message.edit_text(
            "Send a Text to Set as PREFIX by REPLYING THIS MESSAGE »"
        )
        BOT.State.prefix = True
    elif callback_query.data == "set-suffix":
        await callback_query.message.edit_text(
            "Send a Text to Set as SUFFIX by REPLYING THIS MESSAGE »"
        )
        BOT.State.suffix = True
    elif callback_query.data in [
        "code-Monospace",
        "p-Regular",
        "b-Bold",
        "i-Italic",
        "u-Underlined",
    ]:
        res = callback_query.data.split("-")
        BOT.Options.caption = res[0]
        BOT.Setting.caption = res[1]
        await send_settings(
            client, callback_query.message, callback_query.message.id, False
        )
    elif callback_query.data in ["split-true", "split-false"]:
        BOT.Options.is_split = True if callback_query.data == "split-true" else False
        BOT.Setting.split_video = (
            "Split Videos" if callback_query.data == "split-true" else "Zip Videos"
        )
        await send_settings(
            client, callback_query.message, callback_query.message.id, False
        )
    elif callback_query.data in [
        "convert-true",
        "convert-false",
        "mp4",
        "mkv",
        "q-High",
        "q-Low",
    ]:
        if callback_query.data in ["convert-true", "convert-false"]:
            BOT.Options.convert_video = (
                True if callback_query.data == "convert-true" else False
            )
            BOT.Setting.convert_video = (
                "Yes" if callback_query.data == "convert-true" else "No"
            )
        elif callback_query.data in ["q-High", "q-Low"]:
            BOT.Setting.convert_quality = callback_query.data.split("-")[-1]
            BOT.Options.convert_quality = (
                True if BOT.Setting.convert_quality == "High" else False
            )
            await send_settings(
                client, callback_query.message, callback_query.message.id, False
            )
        else:
            BOT.Options.video_out = callback_query.data
        await send_settings(
            client, callback_query.message, callback_query.message.id, False
        )
    elif callback_query.data in ["media", "document"]:
        BOT.Options.stream_upload = True if callback_query.data == "media" else False
        BOT.Setting.stream_upload = (
            "Media" if callback_query.data == "media" else "Document"
        )
        await send_settings(
            client, callback_query.message, callback_query.message.id, False
        )

    elif callback_query.data == "close":
        await callback_query.message.delete()
    elif callback_query.data == "back":
        await send_settings(
            client, callback_query.message, callback_query.message.id, False
        )


    # If user Wants to Stop The Task
    elif callback_query.data == "cancel":
        await cancelTask("User Cancelled !")


def _awaiting_media(_, __, message):
    return (
        BOT.State.started
        and not BOT.State.task_going
        and BOT.Mode.mode in (TaskMode.LEECH, TaskMode.LOCAL_MIRROR)
        and not BOT.Mode.ytdl
    )


awaiting_media = filters.create(_awaiting_media)


@tg_bot.on_message(
    (
        filters.document
        | filters.video
        | filters.audio
        | filters.voice
        | filters.video_note
        | filters.animation
        | filters.photo
    )
    & filters.private
    & owner_only
    & awaiting_media
)
async def handle_media(client, message):
    global src_request_msg
    async with MediaInbox.lock:
        if not MediaInbox.sources:
            # First file of this batch: same reset as handle_url.
            BOT.Options.custom_name = ""
            BOT.Options.zip_pswd = ""
            BOT.Options.unzip_pswd = ""
            if src_request_msg:
                try:
                    await src_request_msg.delete()
                except Exception as e:
                    logging.info(f"Could not delete the request message: {e}")
                src_request_msg = None

        key = f"{MediaInbox.PREFIX}{message.chat.id}:{message.id}"
        MediaInbox.items[key] = message
        MediaInbox.labels[key] = media_Name(media_Of(message), message)
        MediaInbox.sources.append(key)
        BOT.SOURCE = list(MediaInbox.sources)
        BOT.SOURCE_NAMES = []

        text = (
            f"<b>📎 {len(BOT.SOURCE)} file(s) received</b>\n"
            "<i>Send more files, or choose the type below.</i>\n\n" + mode_prompt_text()
        )
        if MediaInbox.prompt is None:
            # A link prompt may still be open; the media replaces it.
            old, MSG.mode_prompt = MSG.mode_prompt, None
            if old:
                try:
                    await old.delete()
                except Exception as e:
                    logging.info(f"Could not delete the old mode prompt: {e}")
            MediaInbox.prompt = MSG.mode_prompt = await message.reply_text(
                text, reply_markup=mode_keyboard(), quote=False
            )
        else:
            try:
                await MediaInbox.prompt.edit_text(text, reply_markup=mode_keyboard())
            except Exception as e:
                logging.info(f"Could not update the media prompt: {e}")


@tg_bot.on_message(filters.photo & filters.private & owner_only)
async def handle_image(client, message):
    msg = await message.reply_text("<i>Trying To Save Thumbnail...</i>")
    success = await setThumbnail(message)
    if success:
        await msg.edit_text("**Thumbnail Successfully Changed ✅**")
        await message.delete()
    else:
        await msg.edit_text(
            "🥲 **Couldn't Set Thumbnail, Please Try Again !**", quote=True
        )
    await sleep(AUTO_DELETE_SECONDS)
    await message_deleter(message, msg)


@tg_bot.on_message(filters.command("setname") & filters.private & owner_only)
async def custom_name(client, message):
    if len(message.command) != 2:
        msg = await message.reply_text(
            "Send\n/setname <code>custom_fileame.extension</code>\nTo Set Custom File Name 📛",
            quote=True,
        )
    else:
        BOT.Options.custom_name = message.command[1]
        msg = await message.reply_text(
            "Custom Name Has Been Successfully Set !", quote=True
        )

    await sleep(AUTO_DELETE_SECONDS)
    await message_deleter(message, msg)


@tg_bot.on_message(filters.command("zipaswd") & filters.private & owner_only)
async def zip_pswd(client, message):
    if len(message.command) != 2:
        msg = await message.reply_text(
            "Send\n/zipaswd <code>password</code>\nTo Set Password for Output Zip File. 🔐",
            quote=True,
        )
    else:
        BOT.Options.zip_pswd = message.command[1]
        msg = await message.reply_text(
            "Zip Password Has Been Successfully Set !", quote=True
        )

    await sleep(AUTO_DELETE_SECONDS)
    await message_deleter(message, msg)


@tg_bot.on_message(filters.command("unzipaswd") & filters.private & owner_only)
async def unzip_pswd(client, message):
    if len(message.command) != 2:
        msg = await message.reply_text(
            "Send\n/unzipaswd <code>password</code>\nTo Set Password for Extracting Archives. 🔓",
            quote=True,
        )
    else:
        BOT.Options.unzip_pswd = message.command[1]
        msg = await message.reply_text(
            "Unzip Password Has Been Successfully Set !", quote=True
        )

    await sleep(AUTO_DELETE_SECONDS)
    await message_deleter(message, msg)


@tg_bot.on_message(filters.command("help") & filters.private & owner_only)
async def help_command(client, message):
    msg = await message.reply_text(
        "Send /start To Check If I am alive 🤨\n\n"
        "Send /tupload, /ytupload, /lcupload or /drupload and follow the prompts to start transloading 🚀\n\n"
        "Send /settings to edit bot settings ⚙️\n\n"
        "Send /setname To Set Custom File Name 📛\n\n"
        "Send /zipaswd To Set Password For Zip File 🔐\n\n"
        "Send /unzipaswd To Set Password to Extract Archives 🔓\n\n"
        "Send /version To See The Bot Version 🏷️\n\n"
        "⚠️ **You can ALWAYS SEND an image To Set it as THUMBNAIL for your files 🌄**",
        quote=True,
    )
    await sleep(AUTO_DELETE_SECONDS)
    await message_deleter(message, msg)

logging.info(f"Bot Started ! {version_text()}")
tg_bot.run()

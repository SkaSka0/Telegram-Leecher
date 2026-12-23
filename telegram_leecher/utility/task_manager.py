# copyright 2024 © Xron Trix | https://github.com/Xrontrix10


import pytz
import shutil
import logging
from time import time
from datetime import datetime
from asyncio import sleep
from os import makedirs, path as ospath, system
from html import escape as html_escape
from telegram_leecher import OWNER, tg_bot, DUMP_ID
from telegram_leecher.downlader.manager import calDownSize, get_d_name, downloadManager
from telegram_leecher.utility.constants import AUTO_DELETE_SECONDS, TG_TEXT_LIMIT
from telegram_leecher.utility.errors import TaskAbort
from telegram_leecher.utility.helper import (
    drupload_path_error,
    getSize,
    applyCustomName,
    keyboard,
    sysINFO,
    is_google_drive,
    is_telegram,
    is_ytdl_link,
    is_torrent,
)
from telegram_leecher.utility.handler import (
    Leech,
    Unzip_Handler,
    Zip_Handler,
    SendLogs,
    cancelTask,
)
from telegram_leecher.utility.variables import (
    BOT,
    MSG,
    BotTimes,
    Messages,
    Paths,
    TaskMode,
    Aria2c,
    TaskType,
    Transfer,
    LinkResults,
    YTDL,
    MediaInbox,
)


async def task_starter(message, text):
    await message.delete()
    BOT.State.started = True
    if BOT.State.task_going == False:
        MediaInbox.reset_all()
        src_request_msg = await message.reply_text(text)
        return src_request_msg
    else:
        msg = await message.reply_text(
            "I am already working ! Please wait until I finish !!"
        )
        await sleep(AUTO_DELETE_SECONDS)
        await msg.delete()
        return None


async def taskScheduler():
    """Run one task; any TaskAbort raised inside it stops the whole task."""
    try:
        await _run_task()
    except TaskAbort as e:
        await cancelTask(f"Processing Error: {e}")


async def _run_task():
    src_text = []
    is_dualzip, is_unzip, is_zip, is_dir = (
        BOT.Mode.type == TaskType.UNDZIP,
        BOT.Mode.type == TaskType.UNZIP,
        BOT.Mode.type == TaskType.ZIP,
        BOT.Mode.mode == TaskMode.DIR_LEECH,
    )
    # Reset per-task state
    Messages.reset()
    Transfer.reset()
    LinkResults.reset()
    YTDL.reset()
    BOT.Options.link_name = ""

    Messages.dump_task = (
        "<b>🦞 TASK MODE » </b>"
        + f"<i>{BOT.Mode.type.capitalize()} {BOT.Mode.mode.capitalize()} as {BOT.Setting.stream_upload}</i>\n\n<b>🖇️ SOURCES » </b>"
    )

    if is_dir:
        for path in BOT.SOURCE:
            error = drupload_path_error(path)
            if error:
                raise TaskAbort(f"The provided directory {error}.")
        if not ospath.exists(BOT.SOURCE[0]):
            raise TaskAbort("The provided directory path does not exist.")
        if not ospath.exists(Paths.temp_dirleech_path):
            makedirs(Paths.temp_dirleech_path)
        Messages.dump_task += f"\n\n📂 <code>{BOT.SOURCE[0]}</code>"
        Transfer.total_down_size = getSize(BOT.SOURCE[0])
        Messages.download_name = ospath.basename(BOT.SOURCE[0])
    else:
        names = BOT.SOURCE_NAMES
        if len(names) != len(BOT.SOURCE) or BOT.Mode.type != TaskType.NORMAL:
            names = [""] * len(BOT.SOURCE)  # per-link names only apply in Regular
        if len(BOT.SOURCE) == 1 and BOT.Options.custom_name:
            names = [BOT.Options.custom_name]  # single [name] for a single link
        for link, name in zip(BOT.SOURCE, names):
            if is_telegram(link):
                ida = "💬"
            elif is_google_drive(link):
                ida = "♻️"
            elif is_torrent(link):
                ida = "🧲"
            elif is_ytdl_link(link):
                ida = "🏮"
            else:
                ida = "🔗"
            shown = html_escape(MediaInbox.labels[link]) if link in MediaInbox.labels else link
            if name:
                code_link = f"\n\n{ida} Link    : <code>{shown}</code>\n🏷️ Name : <code>{html_escape(name)}</code>"
            else:
                code_link = f"\n\n{ida} <code>{shown}</code>"
            if len(Messages.dump_task + code_link) >= TG_TEXT_LIMIT:
                src_text.append(Messages.dump_task)
                Messages.dump_task = code_link
            else:
                Messages.dump_task += code_link

    # Get the current date and time in the specified time zone
    cdt = datetime.now(pytz.timezone("Asia/Jakarta"))
    dt = cdt.strftime(" %d-%m-%Y")
    Messages.dump_task += f"\n\n<b>📆 Task Date » </b><i>{dt}</i>"

    src_text.append(Messages.dump_task)

    # selalu reset ke path default setiap task baru
    Paths.down_path = Paths.BASE_DOWN_PATH
    
    if ospath.exists(Paths.WORK_PATH):
        shutil.rmtree(Paths.WORK_PATH)
    
    makedirs(Paths.down_path, exist_ok=True)
    Messages.link_p = str(DUMP_ID)[4:]

    try:
        system(f"aria2c -d {Paths.WORK_PATH} -o Hero.jpg {Aria2c.pic_dwn_url}")
    except Exception:
        Paths.HERO_IMAGE = Paths.DEFAULT_HERO
    if not ospath.exists(Paths.HERO_IMAGE):
        shutil.copy(Paths.DEFAULT_HERO, Paths.HERO_IMAGE)

    MSG.sent_msg = await tg_bot.send_message(chat_id=DUMP_ID, text=src_text[0])

    if len(src_text) > 1:
        for lin in range(1, len(src_text)):
            MSG.sent_msg = await MSG.sent_msg.reply_text(text=src_text[lin], quote=True)

    Messages.src_link = f"https://t.me/c/{Messages.link_p}/{MSG.sent_msg.id}"
    Messages.task_msg += f"__[{BOT.Mode.type.capitalize()} {BOT.Mode.mode.capitalize()} as {BOT.Setting.stream_upload}]({Messages.src_link})__\n\n"

    await MSG.status_msg.delete()
    img = Paths.THMB_PATH if ospath.exists(Paths.THMB_PATH) else Paths.HERO_IMAGE
    MSG.status_msg = await tg_bot.send_photo(  # type: ignore
        chat_id=OWNER,
        photo=img,
        caption=Messages.task_msg
        + Messages.status_head
        + f"\n📝 __Starting DOWNLOAD...__"
        + sysINFO(),
        reply_markup=keyboard(),
    )

    await calDownSize(BOT.SOURCE)

    if not is_dir:
        await get_d_name(BOT.SOURCE)
    else:
        Messages.download_name = ospath.basename(BOT.SOURCE[0])

    if is_zip:
        zip_path = ospath.join(Paths.BASE_DOWN_PATH, Messages.download_name)
        makedirs(zip_path, exist_ok=True)
        Paths.down_path = zip_path

    BotTimes.current_time = time()

    await Do_Leech(BOT.SOURCE, is_dir, BOT.Mode.ytdl, is_zip, is_unzip, is_dualzip)

async def Do_Leech(source, is_dir, is_ytdl, is_zip, is_unzip, is_dualzip):
    if is_dir:
        for s in source:
            if not ospath.exists(s):
                logging.error("Provided directory does not exist !")
                await cancelTask("Provided directory does not exist !")
                return
            Paths.down_path = s
            if is_zip:
                await Zip_Handler(Paths.down_path, True, False)
                await Leech(Paths.temp_zpath, True)
            elif is_unzip:
                await Unzip_Handler(Paths.down_path, False)
                await Leech(Paths.temp_unzip_path, True)
            elif is_dualzip:
                await Unzip_Handler(Paths.down_path, False)
                await Zip_Handler(Paths.temp_unzip_path, True, True)
                await Leech(Paths.temp_zpath, True)
            else:
                if ospath.isdir(s):
                    await Leech(Paths.down_path, False)
                else:
                    Transfer.total_down_size = ospath.getsize(s)
                    makedirs(Paths.temp_dirleech_path)
                    shutil.copy(s, Paths.temp_dirleech_path)
                    Messages.download_name = ospath.basename(s)
                    await Leech(Paths.temp_dirleech_path, True)
    else:
        await downloadManager(source, is_ytdl)

        if not BOT.State.task_going:
            return

        Transfer.total_down_size = getSize(Paths.down_path)

        # Renaming Files With Custom Name
        applyCustomName()

        # Preparing To Upload
        if is_zip:
            await Zip_Handler(Paths.down_path, True, True)
            await Leech(Paths.temp_zpath, True)
        elif is_unzip:
            await Unzip_Handler(Paths.down_path, True)
            await Leech(Paths.temp_unzip_path, True)
        elif is_dualzip:
            print("Got into un doubled zip")
            await Unzip_Handler(Paths.down_path, True)
            await Zip_Handler(Paths.temp_unzip_path, True, True)
            await Leech(Paths.temp_zpath, True)
        else:
            await Leech(Paths.down_path, True)

    await SendLogs(True)



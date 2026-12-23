# copyright 2024 © Xron Trix | https://github.com/Xrontrix10


import os
import math
import psutil
import logging
from html import escape as html_escape
from time import time
from PIL import Image
from os import path as ospath
from datetime import datetime
from urllib.parse import urlparse
from asyncio import get_event_loop
from telegram_leecher import tg_bot
from pyrogram.errors import BadRequest
from moviepy.video.io.VideoFileClip import VideoFileClip
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram_leecher.utility.constants import MAX_NAME_LEN, STATUS_REFRESH_SECONDS
from telegram_leecher.utility.variables import (
    BOT,
    MSG,
    BotTimes,
    Messages,
    Paths,
    LinkResults,
    MediaInbox,
    TaskMode,
    TaskType,
)


def isLink(_, __, update):
    if update.text:
        lines = update.text.strip().splitlines()
        if not lines:
            return False
        first = lines[0].strip()

        if ospath.isabs(first) and ospath.exists(first):
            return True
        if first.startswith("magnet:?xt=urn:btih:"):
            return True

        parsed = urlparse(first)
        if parsed.scheme in ("http", "https") and parsed.netloc:
            return True

    return False


def is_google_drive(link):
    return "drive.google.com" in link

def is_hls(link):
    """True when the URL path ends in .m3u8 (the query string is ignored)."""
    return urlparse(link).path.lower().endswith(".m3u8")

def is_ytdl_link(link):
    return "youtube.com" in link or "youtu.be" in link or is_hls(link)

def is_telegram(link):
    return "t.me" in link or link.startswith(MediaInbox.PREFIX)

def is_torrent(link):
    return "magnet" in link or "torrent" in link


UNSUPPORTED_DOMAINS = ("mega.nz", "terabox", "1024tera")

# Archives that sizeChecker cuts into raw chunks when they exceed the split size.
RAW_SPLIT_EXTS = (".zip", ".rar", ".7z", ".tar", ".gz")

# Archives that Extract can open. It also takes the first volume of a multipart
# set (.001, .z01). Those two are left out of RAW_SPLIT_EXTS on purpose: an
# oversized volume is wrapped in a split zip, to avoid names like x.001.001.
EXTRACTABLE_EXTS = RAW_SPLIT_EXTS + (".001", ".z01")

# Video containers that are uploaded without conversion.
NATIVE_VIDEO_EXTS = (".mp4", ".mkv")

def drupload_path_error(path: str) -> str | None:
    """Return why `path` cannot be used by /drupload, or None when it is fine.

    Only an existing absolute path inside the home directory is accepted.
    `..` and symlinks are resolved first, so a link inside the home folder
    that points outside it is refused too.
    """
    if not ospath.isabs(path) or not ospath.exists(path):
        return "path does not exist"
    home = ospath.realpath(Paths.HOME_DIR)
    real = ospath.realpath(path)
    if ospath.commonpath([real, home]) != home:
        return "path is outside the home folder"
    return None


def split_sources(lines, mode):
    """Split user lines into valid sources and (line, reason) pairs that were skipped."""
    valid, skipped = [], []
    drive_ready = ospath.exists(Paths.access_token)
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if mode == TaskMode.DIR_LEECH:
            error = drupload_path_error(line)
            if error is None:
                valid.append(line)
            else:
                skipped.append((line, error))
            continue
        if any(d in line for d in UNSUPPORTED_DOMAINS):
            skipped.append((line, "Mega and Terabox are not supported"))
            continue
        parsed = urlparse(line)
        is_url = parsed.scheme in ("http", "https") and bool(parsed.netloc)
        if not (is_url or line.startswith("magnet:?xt=urn:btih:")):
            skipped.append((line, "not a link"))
            continue
        if is_google_drive(line) and not drive_ready:
            skipped.append(
                (line, "Google Drive is not set up (token.pickle not found)")
            )
            continue
        valid.append(line)
    return valid, skipped


def headerArg(line):
    """Return (key, value) for a `referer:` or `origin:` line, else None."""
    key, sep, value = line.partition(":")
    key = key.strip().lower()
    if key == "referrer":
        key = "referer"
    if sep and key in ("referer", "origin"):
        return key, value.strip()
    return None


def normalize_header(key, value):
    """Return the cleaned header value, or None when it is not a valid http(s) URL."""
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    if key == "origin":
        return f"{parsed.scheme}://{parsed.netloc}"
    return value


def ytdl_headers() -> dict[str, str]:
    headers: dict[str, str] = {}
    if BOT.Options.referer:
        headers["Referer"] = BOT.Options.referer
    if BOT.Options.origin:
        headers["Origin"] = BOT.Options.origin
    return headers


def skipped_notice(skipped, nothing_valid=False):
    """Build the Telegram message that lists the skipped lines."""
    text = f"<b>⚠️ Skipped {len(skipped)} line(s)</b>"
    if nothing_valid:
        text += "\n<i>No valid link is left, so no task was started. Send them again.</i>"
    for line, reason in skipped[:15]:
        short = line if len(line) <= 70 else line[:67] + "..."
        text += f"\n\n<code>{html_escape(short)}</code>\n<i>{html_escape(reason)}</i>"
    if len(skipped) > 15:
        text += f"\n\n<i>...and {len(skipped) - 15} more</i>"
    return text

def shownName(name: str) -> str:
    """Return the name to show in the download status.

    Priority: the per-link [name], then the single custom name (only when the
    task has exactly one link, so it is not repeated on every link of a
    batch), then the original name.
    """
    if BOT.Options.link_name:
        return BOT.Options.link_name
    if BOT.Options.custom_name and len(BOT.SOURCE) == 1:
        return BOT.Options.custom_name
    return name

def argValue(line):
    """Return the text inside an argument line such as [name], {password} or (password)."""
    closer = {"[": "]", "{": "}", "(": ")"}[line[0]]
    return line[1:-1] if line.endswith(closer) else line[1:]


def split_sources_named(lines, names, mode):
    """Like split_sources, but keep each name paired with its link.

    `names` is empty or has one entry per line. The name of a skipped line
    is dropped together with the line.
    """
    valid, skipped, kept = [], [], []
    for i, line in enumerate(lines):
        ok, bad = split_sources([line], mode)
        valid.extend(ok)
        skipped.extend(bad)
        if ok and names:
            kept.append(names[i])
    return valid, skipped, kept


def names_notice(n_names, n_links, dir_mode=False):
    """Build the Telegram message sent when the [name] lines cannot be paired."""
    text = "<b>⚠️ No task was started</b>\n"
    if dir_mode:
        text += "<i>/drupload accepts one <code>[name]</code> at most; names per path are not supported.</i>"
    else:
        text += (
            f"<i>You sent {n_names} <code>[name]</code> lines for {n_links} link(s). "
            "Send one <code>[name]</code> per link in the same order, or a single one for the whole task. "
            "Use <code>[]</code> to keep the original name of a link. Send your links again.</i>"
        )
    return text


def getTime(seconds):
    seconds = int(seconds)
    days = seconds // (24 * 3600)
    seconds = seconds % (24 * 3600)
    hours = seconds // 3600
    seconds %= 3600
    minutes = seconds // 60
    seconds %= 60

    if days > 0:
        return f"{days}d {hours}h {minutes}m {seconds}s"
    elif hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    elif minutes > 0:
        return f"{minutes}m {seconds}s"
    else:
        return f"{seconds}s"


def sizeUnit(size):
    if size > 1024 * 1024 * 1024 * 1024 * 1024:
        siz = f"{size/(1024**5):.2f} PiB"
    elif size > 1024 * 1024 * 1024 * 1024:
        siz = f"{size/(1024**4):.2f} TiB"
    elif size > 1024 * 1024 * 1024:
        siz = f"{size/(1024**3):.2f} GiB"
    elif size > 1024 * 1024:
        siz = f"{size/(1024**2):.2f} MiB"
    elif size > 1024:
        siz = f"{size/1024:.2f} KiB"
    else:
        siz = f"{size:.2f} B"
    return siz

def fileType(file_path: str):
    extensions_dict = {
        ".mp4": "video",
        ".avi": "video",
        ".mkv": "video",
        ".m2ts": "video",
        ".mov": "video",
        ".ts": "video",
        ".m3u8": "video",
        ".webm": "video",
        ".mpg": "video",
        ".mpeg": "video",
        ".mpeg4": "video",
        ".vob": "video",
        ".m4v": "video",
        ".mp3": "audio",
        ".wav": "audio",
        ".flac": "audio",
        ".aac": "audio",
        ".ogg": "audio",
        ".jpg": "photo",
        ".jpeg": "photo",
        ".png": "photo",
        ".bmp": "photo",
        ".gif": "photo",
    }
    _, extension = ospath.splitext(file_path)

    if extension.lower() in extensions_dict:
        return extensions_dict[extension.lower()]
    else:
        return "document"


def shortFileName(path):
    if ospath.isfile(path):
        dir_path, filename = ospath.split(path)
        if len(filename) > MAX_NAME_LEN:
            basename, ext = ospath.splitext(filename)
            basename = basename[: MAX_NAME_LEN - len(ext)]
            filename = basename + ext
            path = ospath.join(dir_path, filename)
        return path
    elif ospath.isdir(path):
        dir_path, dirname = ospath.split(path)
        if len(dirname) > MAX_NAME_LEN:
            dirname = dirname[:MAX_NAME_LEN]
            path = ospath.join(dir_path, dirname)
        return path
    else:
        if len(path) > MAX_NAME_LEN:
            path = path[:MAX_NAME_LEN]
        return path


def getSize(path):
    if ospath.isfile(path):
        return ospath.getsize(path)
    else:
        total_size = 0
        for dirpath, _, filenames in os.walk(path):
            for f in filenames:
                fp = ospath.join(dirpath, f)
                total_size += ospath.getsize(fp)
        return total_size


def thumbMaintainer(file_path):
    if ospath.exists(Paths.VIDEO_FRAME):
        os.remove(Paths.VIDEO_FRAME)
    try:
        fname, _ = ospath.splitext(ospath.basename(file_path))
        ytdl_thmb = f"{Paths.thumbnail_ytdl}/{fname}.webp"
        with VideoFileClip(file_path) as video:
            if ospath.exists(Paths.THMB_PATH):
                return Paths.THMB_PATH, video.duration
            elif ospath.exists(ytdl_thmb):
                return convertIMG(ytdl_thmb), video.duration
            else:
                video.save_frame(Paths.VIDEO_FRAME, t=math.floor(video.duration / 2))
                return Paths.VIDEO_FRAME, video.duration
    except Exception as e:
        print(f"Thmb Gen ERROR: {e}")
        if ospath.exists(Paths.THMB_PATH):
            return Paths.THMB_PATH, 0
        return Paths.HERO_IMAGE, 0


async def setThumbnail(message):
    try:
        if ospath.exists(Paths.THMB_PATH):
            os.remove(Paths.THMB_PATH)
        event_loop = get_event_loop()
        th_set = event_loop.create_task(message.download(file_name=Paths.THMB_PATH)) 
        await th_set
        BOT.Setting.thumbnail = True
        if BOT.State.task_going and MSG.status_msg:
            await MSG.status_msg.edit_media(
                InputMediaPhoto(Paths.THMB_PATH), reply_markup=keyboard()
            )
        return True
    except Exception as e:
        BOT.Setting.thumbnail = False
        logging.info(f"Error Downloading Thumbnail: {e}")
        return False


def isYtdlComplete():
    for _d, _, filenames in os.walk(Paths.down_path):
        for f in filenames:
            __, ext = ospath.splitext(f)
            if ext in [".part", ".ytdl"]:
                return False
    return True


def convertIMG(image_path):
    image = Image.open(image_path)
    if image.mode != "RGB":
        image = image.convert("RGB")
    output_path = ospath.splitext(image_path)[0] + ".jpg"
    image.save(output_path, "JPEG")
    os.remove(image_path)
    return output_path


def sysINFO():
    ram_usage = psutil.Process(os.getpid()).memory_info().rss
    disk_usage = psutil.disk_usage(Paths.HOME_DIR)
    cpu_usage_percent = psutil.cpu_percent()

    string = "\n\n⌬─────「 System Usage 」─────⌬\n"
    string += f"\n╭🖥️ **CPU Usage »**  __{cpu_usage_percent}%__"
    string += f"\n├💽 **RAM Usage »**  __{sizeUnit(ram_usage)}__"
    string += f"\n╰💾 **DISK Free »**  __{sizeUnit(disk_usage.free)}__"
    string += Messages.caution_msg

    return string


def multipartArchive(path: str, type: str, remove: bool):
    dirname, filename = ospath.split(path)
    name, _ = ospath.splitext(filename)

    c, size, rname = 1, 0, name
    if type == "rar":
        name_, _ = ospath.splitext(name)
        rname = name_
        na_p = name_ + ".part" + str(c) + ".rar"
        p_ap = ospath.join(dirname, na_p)
        while ospath.exists(p_ap):
            if remove:
                os.remove(p_ap)
            size += getSize(p_ap)
            c += 1
            na_p = name_ + ".part" + str(c) + ".rar"
            p_ap = ospath.join(dirname, na_p)

    elif type == "7z":
        na_p = name + "." + str(c).zfill(3)
        p_ap = ospath.join(dirname, na_p)
        while ospath.exists(p_ap):
            if remove:
                os.remove(p_ap)
            size += getSize(p_ap)
            c += 1
            na_p = name + "." + str(c).zfill(3)
            p_ap = ospath.join(dirname, na_p)

    elif type == "zip":
        na_p = name + ".zip"
        p_ap = ospath.join(dirname, na_p)
        if ospath.exists(p_ap):
            if remove:
                os.remove(p_ap)
            size += getSize(p_ap)
        na_p = name + ".z" + str(c).zfill(2)
        p_ap = ospath.join(dirname, na_p)
        while ospath.exists(p_ap):
            if remove:
                os.remove(p_ap)
            size += getSize(p_ap)
            c += 1
            na_p = name + ".z" + str(c).zfill(2)
            p_ap = ospath.join(dirname, na_p)

        if rname.endswith(".zip"): # When the Archive was file.zip.001
            rname, _ = ospath.splitext(rname)

    return rname, size


def isTimeOver():
    ten_sec_passed = time() - BotTimes.current_time >= STATUS_REFRESH_SECONDS
    if ten_sec_passed:
        BotTimes.current_time = time()
    return ten_sec_passed


def applyCustomName():
    if len(BOT.Options.custom_name) != 0 and BOT.Mode.type not in (TaskType.UNZIP, TaskType.UNDZIP):
        entries = os.listdir(Paths.down_path)
        if not entries:
            return
        if len(entries) > 1:
            LinkResults.warnings.append(
                f"The custom name {BOT.Options.custom_name} was skipped: {len(entries)} files "
                "were downloaded and a single name would overwrite them. The files keep "
                "their original names. Send one link per task to use a custom name."
            )
            logging.warning("Custom name skipped: more than one downloaded file")
            return
        current_name = ospath.join(Paths.down_path, entries[0])
        name = BOT.Options.custom_name
        # Regular mode: add the original extension when the name has none.
        # In Compress the name belongs to the archive, so it is left alone.
        if BOT.Mode.type == TaskType.NORMAL and ospath.isfile(current_name):
            ext = ospath.splitext(current_name)[1]
            if ext and not name.lower().endswith(ext.lower()):
                name += ext
        new_name = ospath.join(Paths.down_path, name)
        os.rename(current_name, new_name)
        

def speedETA(start, done, total):
    percentage = (done / total) * 100
    percentage = 100 if percentage > 100 else percentage
    elapsed_time = (datetime.now() - start).seconds
    if done > 0 and elapsed_time != 0:
        raw_speed = done / elapsed_time
        speed = f"{sizeUnit(raw_speed)}/s"
        eta = (total - done) / raw_speed
    else:
        speed, eta = "N/A", 0
    return speed, eta, percentage


async def message_deleter(message1, message2):
    try:
        await message1.delete()
    except Exception as e:
        logging.error(f"MSG1 Delete Failed: {e}")
    try:
        await message2.delete()
    except Exception as e:
        logging.error(f"MSG2 Delete Failed: {e}")


async def send_settings(client, message, msg_id, command: bool):
    up_mode = "document" if BOT.Options.stream_upload else "media"
    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    f"Set {up_mode.capitalize()}", callback_data=up_mode
                ),
                InlineKeyboardButton("Video Settings", callback_data="video"),
            ],
            [
                InlineKeyboardButton("Caption Font", callback_data="caption"),
                InlineKeyboardButton("Thumbnail", callback_data="thumb"),
            ],
            [
                InlineKeyboardButton("Set Suffix", callback_data="set-suffix"),
                InlineKeyboardButton("Set Prefix", callback_data="set-prefix"),
            ],
            [InlineKeyboardButton("Close ✘", callback_data="close")],
        ]
    )
    text = "**CURRENT BOT SETTINGS ⚙️ »**"
    text += f"\n\n╭⌬ UPLOAD » <i>{BOT.Setting.stream_upload}</i>"
    text += f"\n├⌬ SPLIT » <i>{BOT.Setting.split_video}</i>"
    text += f"\n├⌬ CONVERT » <i>{BOT.Setting.convert_video}</i>"
    text += f"\n├⌬ CAPTION » <i>{BOT.Setting.caption}</i>"
    pr = "None" if BOT.Setting.prefix == "" else "Exists"
    su = "None" if BOT.Setting.suffix == "" else "Exists"
    thmb = "None" if not BOT.Setting.thumbnail else "Exists"
    text += f"\n├⌬ PREFIX » <i>{pr}</i>\n├⌬ SUFFIX » <i>{su}</i>"
    text += f"\n╰⌬ THUMBNAIL » <i>{thmb}</i>"
    try:
        if command:
            await message.reply_text(text=text, reply_markup=keyboard)
        else:
            await tg_bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=msg_id,
                text=text,
                reply_markup=keyboard,
            )
    except BadRequest as error:
        logging.error(f"Same text not modified | {error}")
    except Exception as error:
        logging.error(f"Error Modifying message | {error}")

BAR_THEMES = {
    "classic": {"filled": "█", "unfilled": "░"},
    "geometric": {"filled": "▰", "unfilled": "▱"},
    "circle": {"filled": "●", "unfilled": "○"},
    "square": {"filled": "■", "unfilled": "□"},
    "arrow": {"filled": "▶", "unfilled": "▷"},
}

async def status_bar(down_msg, speed, percentage, eta, done, left, engine, theme="geometric"):
    percentage = max(0.0, min(float(percentage), 100.0))
    bar_length = 12
    filled_length = int(percentage / 100 * bar_length)
    selected_theme = BAR_THEMES.get(theme, BAR_THEMES["classic"])
    # bar = "▰" * filled_length + "▱" * (bar_length - filled_length)
    bar = (selected_theme["filled"] * filled_length + selected_theme["unfilled"] * (bar_length - filled_length))
    text = (
        f"\n╭「{bar}」 **»** __{percentage:.2f}%__\n├⚡️ **Speed »** __{speed}__\n├⚙️ **Engine »** __{engine}__"
        + f"\n├⏳ **Time Left »** __{eta}__"
        + f"\n├🍃 **Time Spent »** __{getTime((datetime.now() - BotTimes.start_time).seconds)}__"
        + f"\n├✅ **Processed »** __{done}__\n╰📦 **Total Size »** __{left}__"
    )
    try:
        # Edit the message with updated progress information.
        if isTimeOver():
            await MSG.status_msg.edit_text(
                text=Messages.task_msg + down_msg + text + sysINFO(),
                disable_web_page_preview=True,
                reply_markup=keyboard(),
            )
    except BadRequest as e:
        logging.error(f"Same Status Not Modified: {str(e)}")
    except Exception as e:
        # Catch any exceptions that might occur while editing the message.
        logging.error(f"Error Updating Status bar: {str(e)}")


def keyboard():
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Cancel ❌", callback_data="cancel")],
        ]
    )

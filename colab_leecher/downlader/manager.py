# copyright 2023 © Xron Trix | https://github.com/Xrontrix10


import os
import logging
from natsort import natsorted
from datetime import datetime
from asyncio import sleep, get_running_loop
from colab_leecher.utility.handler import cancelTask
from colab_leecher.utility.errors import LinkError, TaskAbort
from colab_leecher.downlader.ytdl import YTDL_Status, get_YT_Name
from colab_leecher.downlader.aria2 import aria2_Download, get_Aria2c_Name
from colab_leecher.downlader.telegram import TelegramDownload, media_Identifier, media_Name
from colab_leecher.utility.variables import (
    BOT,
    Gdrive,
    Transfer,
    MSG,
    Messages,
    Aria2c,
    BotTimes,
    Paths,
    LinkResults,
)
from colab_leecher.utility.helper import (
    isYtdlComplete,
    keyboard,
    sysINFO,
    is_google_drive,
    is_ytdl_link,
    is_telegram,
)
from colab_leecher.downlader.gdrive import (
    build_service,
    g_DownLoad,
    get_Gfolder_size,
    getFileMetadata,
    getIDFromURL,
)


def snapshot_files(path: str) -> set:
    """Return the set of every file path currently under `path`."""
    found = set()
    for root, _, names in os.walk(path):
        for n in names:
            found.add(os.path.join(root, n))
    return found


def cleanup_new_files(path: str, before: set) -> None:
    """Delete files created under `path` since `before` was taken.

    Removes partial downloads (.aria2, .part, .ytdl, half-written files)
    left by a failed link, then prunes the empty folders they leave behind.
    """
    for f in snapshot_files(path) - before:
        try:
            os.remove(f)
        except OSError as e:
            logging.warning(f"Could not remove {f}: {e}")
    for root, _, _ in os.walk(path, topdown=False):
        if root == path:
            continue
        try:
            os.rmdir(root)  # only succeeds when the folder is empty
        except OSError:
            pass


async def _wait_ytdl_merge():
    message = "\n<b>Please Wait...</b> ⏳\n<i>Merging YTDL Video...</i> 🐬"
    try:
        await MSG.status_msg.edit_text(
            text=Messages.task_msg + Messages.status_head + message + sysINFO(),
            reply_markup=keyboard(),
        )
    except Exception:
        pass
    while not isYtdlComplete():
        await sleep(2)


async def download_one(link: str, num: int, is_ytdl: bool):
    """Download a single link. Raises LinkError or TaskAbort on failure."""
    if is_ytdl:
        await YTDL_Status(link, num)
        await _wait_ytdl_merge()
    elif is_google_drive(link):
        await g_DownLoad(link, num)
    elif is_telegram(link):
        await TelegramDownload(link, num)
    elif is_ytdl_link(link):
        await YTDL_Status(link, num)
        await _wait_ytdl_merge()
    else:
        aria2_dn = f"<b>PLEASE WAIT ⌛</b>\n\n__Getting Download Info For__\n\n<code>{link}</code>"
        try:
            await MSG.status_msg.edit_text(
                text=aria2_dn + sysINFO(), reply_markup=keyboard()
            )
        except Exception as e1:
            logging.warning(f"Could not update status text: {e1}")
        Aria2c.link_info = False
        await aria2_Download(link, num)


def _all_failed_reason() -> str:
    failed = LinkResults.failed
    if len(failed) == 1:
        return f"Download Error: {failed[0][1]}"
    lines = [f"All {len(failed)} links failed."]
    for n, (_, reason) in enumerate(failed, 1):
        lines.append(f"{str(n).zfill(2)}. {reason[:150]}")
    return "\n".join(lines)[:3000]


async def downloadManager(source, is_ytdl: bool):
    BotTimes.task_start = datetime.now()
    pre_failed = {l for l, _ in LinkResults.failed}
    for i, link in enumerate(source):
        if link in pre_failed:
            continue
        before = snapshot_files(Paths.down_path)
        try:
            await download_one(link, i + 1, is_ytdl)
        except TaskAbort as e:
            await cancelTask(f"Download Error: {e}")
            return
        except LinkError as e:
            reason = e.reason
        except Exception as e:
            logging.exception(f"Unexpected error for link {i + 1}")
            reason = f"Unexpected error: {e}"
        else:
            LinkResults.ok.append(link)
            continue
        cleanup_new_files(Paths.down_path, before)
        LinkResults.failed.append((link, reason))
        logging.error(f"Skipped link {i + 1}: {reason}")

    if not LinkResults.ok:
        await cancelTask(_all_failed_reason())


def _drive_error_text(e: Exception) -> str:
    text = str(e)
    if "File not found" in text:
        return "The file link you gave either does not exist or you do not have access to it."
    if "Failed to retrieve" in text:
        return "Authorization error with Google. Make sure token.pickle was generated."
    return f"Error in G-API: {e}"


async def _size_of(link: str) -> int:
    """Return the download size of one link in bytes, or raise LinkError."""
    if is_google_drive(link):
        await build_service()
        file_id = await getIDFromURL(link)
        try:
            meta = getFileMetadata(file_id)
        except Exception as e:
            raise LinkError(_drive_error_text(e)) from e
        if meta.get("mimeType") == "application/vnd.google-apps.folder":
            size = get_Gfolder_size(file_id)
            if size < 0:
                raise LinkError("Could not read the size of the Drive folder.")
            return size
        if "size" not in meta:
            raise LinkError(
                "This Drive item has no size (Google Docs, Sheets and similar files cannot be downloaded)."
            )
        return int(meta["size"])
    if is_telegram(link):
        media, _ = await media_Identifier(link)
        return media.file_size
    return 0


async def calDownSize(sources):
    for link in natsorted(sources):
        if link in {l for l, _ in LinkResults.failed}:
            continue
        try:
            Transfer.total_down_size += await _size_of(link)
        except LinkError as e:
            LinkResults.failed.append((link, e.reason))
            logging.error(f"Skipped link (size lookup): {e.reason}")
        except Exception as e:
            logging.exception("Unexpected error during size lookup")
            LinkResults.failed.append((link, f"Unexpected error: {e}"))


async def _name_of(link: str) -> str:
    if is_google_drive(link):
        file_id = await getIDFromURL(link)
        return getFileMetadata(file_id)["name"]
    if is_telegram(link):
        media, message = await media_Identifier(link)
        return media_Name(media, message)
    if is_ytdl_link(link):
        return await get_YT_Name(link)
    return get_Aria2c_Name(link)


async def get_d_name(sources):
    """Set Messages.download_name from the first link that yields a name."""
    if len(BOT.Options.custom_name) != 0:
        Messages.download_name = BOT.Options.custom_name
        return
    failed = {l for l, _ in LinkResults.failed}
    for link in sources:
        if link in failed:
            continue
        try:
            name = await _name_of(link)
        except Exception as e:
            logging.warning(f"Could not get a name for {link}: {e}")
            continue
        if name and name != "UNKNOWN DOWNLOAD NAME":
            Messages.download_name = name
            return
    Messages.download_name = "UNKNOWN DOWNLOAD NAME"

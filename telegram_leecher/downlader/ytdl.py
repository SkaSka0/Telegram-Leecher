# copyright 2023 © Xron Trix | https://github.com/Xrontrix10


import errno
import logging
import re
import yt_dlp
from asyncio import sleep
from threading import Thread, Event
from yt_dlp.utils import DownloadCancelled
from os import makedirs, path as ospath
from telegram_leecher.utility.errors import LinkError
from telegram_leecher.utility.variables import YTDL, MSG, Messages, Paths, BOT
from telegram_leecher.utility.helper import getTime, keyboard, shownName, sizeUnit, status_bar, sysINFO, ytdl_headers

async def YTDL_Status(link, num):
    name = await get_YT_Name(link)
    shown = shownName(name)

    Messages.status_head = f"<b>📥 DOWNLOADING FROM » </b><i>🔗Link {str(num).zfill(2)}</i>\n\n<code>{shown}</code>\n"
    YTDL.error = ""
    stop = Event()
    YTDL_Thread = Thread(target=YouTubeDL, name="YouTubeDL", args=(link, stop))
    YTDL_Thread.start()

    try:
        while YTDL_Thread.is_alive():  # Until ytdl is downloading
            if YTDL.header:
                sys_text = sysINFO()
                message = YTDL.header
                try:
                    await MSG.status_msg.edit_text(text=Messages.task_msg + Messages.status_head + message + sys_text, reply_markup=keyboard())
                except Exception:
                    pass
            else:
                try:
                    await status_bar(
                        down_msg=Messages.status_head,
                        speed=YTDL.speed,
                        percentage=float(YTDL.percentage),
                        eta=YTDL.eta,
                        done=YTDL.done,
                        left=YTDL.left,
                        engine="Xr-YtDL 🏮",
                    )
                except Exception:
                    pass

            await sleep(2.5)
    finally:
        stop.set()  # also runs on CancelledError

    if YTDL.error:
        raise LinkError(YTDL.error)


class MyLogger:
    def __init__(self):
        pass

    def debug(self, msg):
        msg = str(msg)
        if "item" in msg:
            msgs = msg.split(" ")
            YTDL.header = f"\n⏳ __Getting Video Information {msgs[-3]} of {msgs[-1]}__"
        elif not msg.startswith("[debug] "):
            logging.info(f"yt-dlp: {msg}")

    @staticmethod
    def warning(msg):
        logging.warning(f"yt-dlp: {msg}")

    @staticmethod
    def error(msg):
        logging.error(f"yt-dlp: {msg}")


def _clean_error(error) -> str:
    """Strip ANSI colour codes from a yt-dlp error message."""
    return re.sub(r"\x1b\[[0-9;]*m", "", str(error)).strip()


def _name_too_long(error) -> bool:
    info = getattr(error, "exc_info", None)
    if info and len(info) > 1 and isinstance(info[1], OSError):
        return info[1].errno == errno.ENAMETOOLONG
    return "File name too long" in str(error)


def _id_outtmpl() -> dict:
    return {
        "default": f"{Paths.down_path}/%(id)s.%(ext)s",
        "thumbnail": f"{Paths.thumbnail_ytdl}/%(id)s.%(ext)s",
    }


def _download_one(ydl, ydl_opts, video_url):
    """Download one URL. Return None on success, or the error text.

    When the file name is too long, retry once with a short id-based
    template. Any other failure is returned instead of raised, so one bad
    entry does not stop the rest of a playlist.
    """
    try:
        ydl.download([video_url])
        return None
    except Exception as e:
        if not _name_too_long(e) or ydl_opts["outtmpl"] == _id_outtmpl():
            return _clean_error(e)
    ydl_opts["outtmpl"] = _id_outtmpl()
    try:
        ydl.download([video_url])
        return None
    except Exception as e:
        return _clean_error(e)


def YouTubeDL(url, stop: Event):

    def my_hook(d):
        if stop.is_set():
            raise DownloadCancelled()

        if d["status"] == "downloading":
            dl_bytes = d.get("downloaded_bytes") or 0
            exact = d.get("total_bytes")
            estimate = d.get("total_bytes_estimate")
            total_bytes = exact or estimate or 0
            frag_i = d.get("fragment_index")
            frag_n = d.get("fragment_count")
            speed = d.get("speed")
            eta = d.get("eta")

            if total_bytes:
                percent = dl_bytes * 100 / total_bytes
            elif frag_i and frag_n:
                percent = frag_i * 100 / frag_n
            else:
                percent = 0.0
            # The HLS estimate often undershoots, so never report more than 100%.
            percent = round(min(percent, 100.0), 2)

            # Without a known size, derive a rough ETA from the fragment count.
            if not eta and frag_i and frag_n and d.get("elapsed"):
                eta = d["elapsed"] * (frag_n - frag_i) / frag_i

            YTDL.header = ""
            YTDL.speed = f"{sizeUnit(speed)}/s" if speed else "N/A"
            YTDL.percentage = percent
            YTDL.eta = getTime(eta) if eta else "N/A"
            YTDL.done = sizeUnit(dl_bytes) if dl_bytes else "N/A"
            if total_bytes:
                prefix = "" if exact else "~"
                YTDL.left = f"{prefix}{sizeUnit(total_bytes)}"
            elif frag_n:
                YTDL.left = f"{frag_n} fragments"
            else:
                YTDL.left = "N/A"

        elif d["status"] == "downloading fragment":
            # log_str = d["message"]
            # print(log_str, end="")
            pass
        else:
            logging.info(f"yt-dlp {d['status']}: {d.get('filename')}")

    ydl_opts = {
        "format": "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b",
        "allow_multiple_video_streams": True,
        "allow_multiple_audio_streams": True,
        "writethumbnail": True,
        "concurrent_fragment_downloads": 4, # Set the maximum number of concurrent fragments
        "allow_playlist_files": True,
        "overwrites": True,
        "postprocessors": [{"key": "FFmpegVideoConvertor", "preferedformat": "mp4"}],
        "progress_hooks": [my_hook],
        "writesubtitles": "srt",  # Enable subtitles download
        "extractor_args": {"subtitlesformat": "srt"},  # Extract subtitles in SRT format
        "logger": MyLogger(),
        "http_headers": ytdl_headers(),
        "noprogress": True,
        "skip_unavailable_fragments": False,
        "fragment_retries": 30,
        "retries": 10,
        "retry_sleep_functions": {"fragment": lambda n: min(2 ** n, 30)},
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        if not ospath.exists(Paths.thumbnail_ytdl):
            makedirs(Paths.thumbnail_ytdl)
        try:
            info_dict = ydl.extract_info(url, download=False)
            YTDL.header = "⌛ __Please WAIT a bit...__"
            if "_type" in info_dict and info_dict["_type"] == "playlist":
                playlist_name = info_dict["title"]
                if not ospath.exists(ospath.join(Paths.down_path, playlist_name)):
                    makedirs(ospath.join(Paths.down_path, playlist_name))
                ydl_opts["outtmpl"] = {
                    "default": f"{Paths.down_path}/{playlist_name}/%(title)s.%(ext)s",
                    "thumbnail": f"{Paths.thumbnail_ytdl}/%(id)s.%(ext)s",
                }
                total, failures = 0, []
                for entry in info_dict["entries"]:
                    if stop.is_set():
                        return
                    if not entry:
                        continue
                    total += 1
                    reason = _download_one(ydl, ydl_opts, entry["webpage_url"])
                    if reason:
                        failures.append(reason)
                        logging.error(f"YTDL playlist entry failed: {reason}")
                if total == 0:
                    YTDL.error = "The playlist has no downloadable entries."
                elif len(failures) == total:
                    YTDL.error = f"All {total} playlist entries failed. First error: {failures[0]}"
                elif failures:
                    logging.warning(f"{len(failures)} of {total} playlist entries failed")
            else:
                if stop.is_set():
                    return
                YTDL.header = ""
                ydl_opts["outtmpl"] = _id_outtmpl()
                reason = _download_one(ydl, ydl_opts, url)
                if reason:
                    YTDL.error = reason
        except Exception as e:
            if stop.is_set():
                logging.info("yt-dlp stopped: the task was cancelled")
                return
            logging.error(f"YTDL ERROR: {e}")
            YTDL.error = _clean_error(e)

async def get_YT_Name(link):
    with yt_dlp.YoutubeDL({"logger": MyLogger(), "http_headers": ytdl_headers()}) as ydl:  # type: ignore
        try:
            info = ydl.extract_info(link, download=False)
            if "title" in info and info["title"]:
                return info["title"]
            return "UNKNOWN DOWNLOAD NAME"
        except Exception as e:
            raise LinkError(f"Cannot download from this link. Because: {e}")

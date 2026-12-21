# copyright 2023 © Xron Trix | https://github.com/Xrontrix10


from time import time
from datetime import datetime
from pathlib import Path as _P
from pyrogram.types import Message
from asyncio import Lock, Task
from enum import StrEnum

_ROOT = _P(__file__).resolve().parents[2]
_DATA = _P.home() / ".local" / "share" / "telegram-leecher"

class TaskMode(StrEnum):
    """What a task does with its result. Values appear in reports (#LOCAL-MIRROR_COMPLETE)."""

    LEECH = "leech"
    LOCAL_MIRROR = "local-mirror"
    DIR_LEECH = "dir-leech"


class TaskType(StrEnum):
    """How a task processes its files. Values double as callback_data."""

    NORMAL = "normal"
    ZIP = "zip"
    UNZIP = "unzip"
    UNDZIP = "undzip"

class BOT:
    SOURCE = []
    SOURCE_NAMES = []
    TASK: Task | None = None
    SPLIT_SIZE_MB = 1800
    SPLIT_SIZE_BYTES = SPLIT_SIZE_MB * 1024 * 1024
    TG_MAX_BYTES = 2000 * 1024 * 1024  # Telegram max file size for uploads
    
    class Setting:
        stream_upload = "Media"
        convert_video = "Yes"
        convert_quality = "Low"
        caption = "Monospace"
        split_video = "Split Videos"
        prefix = ""
        suffix = ""
        thumbnail = False

    class Options:
        stream_upload = True
        convert_video = True
        convert_quality = False
        is_split = True
        caption = "code"
        video_out = "mp4"
        custom_name = ""
        link_name = ""
        zip_pswd = ""
        unzip_pswd = ""
        referer = ""
        origin = ""

    class Mode:
        mode = TaskMode.LEECH
        type = TaskType.NORMAL
        ytdl = False


    class State:
        started = False
        task_going = False
        prefix = False
        suffix = False


class YTDL:
    @classmethod
    def reset(cls):
        cls.header = ""
        cls.speed = ""
        cls.percentage = 0.0
        cls.eta = ""
        cls.done = ""
        cls.left = ""
        cls.error = ""


class Transfer:
    down_bytes = [0, 0]
    up_bytes = [0, 0]
    total_down_size = 0
    sent_file = []
    sent_file_names = []

    @classmethod
    def reset(cls):
        cls.down_bytes = [0, 0]
        cls.up_bytes = [0, 0]
        cls.sent_file = []
        cls.sent_file_names = []
        cls.total_down_size = 0


class LinkResults:
    ok = []  # links that finished
    failed = []  # (link, reason) pairs
    warnings = []  # notes shown in the final report

    @classmethod
    def reset(cls):
        cls.ok.clear()
        cls.failed.clear()
        cls.warnings.clear()

class MediaInbox:
    PREFIX = "tgmedia:"
    items: dict[str, Message] = {}  # key -> Message; needed until the task ends
    labels: dict[str, str] = {}  # key -> file name shown in the summary and reports
    sources: list[str] = []  # keys collected for the pending mode prompt
    prompt: Message | None = None  # the mode-selection message
    lock = Lock()

    @classmethod
    def reset_pending(cls):
        cls.sources.clear()
        cls.prompt = None

    @classmethod
    def reset_all(cls):
        cls.items.clear()
        cls.labels.clear()
        cls.reset_pending()

class BotTimes:
    current_time = time()
    start_time = datetime.now()
    task_start = datetime.now()
    telegram_refresh_interval = 10


class Paths:
    # PENTING: folder ini DIHAPUS (rmtree) setiap task baru dan saat cancel.
    # Jangan arahkan ke folder yang berisi data penting, dan jangan di /tmp (RAM).
    WORK_PATH = str(_DATA / "BOT_WORK")
    BASE_DOWN_PATH = f"{WORK_PATH}/Downloads"
    THMB_PATH = str(_ROOT / "telegram_leecher" / "Thumbnail.jpg")
    VIDEO_FRAME = f"{WORK_PATH}/video_frame.jpg"
    HERO_IMAGE = f"{WORK_PATH}/Hero.jpg"
    DEFAULT_HERO = str(_ROOT / "custom_thmb.jpg")
    down_path = BASE_DOWN_PATH
    temp_dirleech_path = f"{WORK_PATH}/dir_leech_temp"
    local_mirror_dir = str(_P.home() / "Downloads" / "Leecher")
    HOME_DIR = str(_P.home())
    temp_zpath = f"{WORK_PATH}/Leeched_Files"
    temp_unzip_path = f"{WORK_PATH}/Unzipped_Files"
    temp_files_dir = f"{WORK_PATH}/leech_temp"
    thumbnail_ytdl = f"{WORK_PATH}/ytdl_thumbnails"
    access_token = str(_DATA / "token.pickle")

_DOWNLOAD_HEAD = "<b>📥 DOWNLOADING » </b>\n"


class Messages:
    caution_msg = "\n\n<i>💖 When I'm Doin This, Do Something Else ! <b>Because, Time Is Precious ✨</b></i>"
    download_name = ""
    task_msg = ""
    status_head = _DOWNLOAD_HEAD
    dump_task = ""
    src_link = ""
    link_p = ""

    @classmethod
    def reset(cls):
        cls.download_name = ""
        cls.task_msg = ""
        cls.status_head = _DOWNLOAD_HEAD
        cls.dump_task = ""


class MSG:
    sent_msg = Message(id=1)
    status_msg = Message(id=2)
    mode_prompt: Message | None = None  # the only mode prompt that may start a task



class Aria2c:
    link_info = False
    pic_dwn_url = "https://picsum.photos/900/600"


class Gdrive:
    service = None

# copyright 2023 © Xron Trix | https://github.com/Xrontrix10


import os
import json
import shutil
import logging
import subprocess
from asyncio import sleep
from threading import Thread
from datetime import datetime
from os import makedirs, path as ospath
from moviepy.editor import VideoFileClip as VideoClip
from telegram_leecher.utility.errors import TaskAbort
from telegram_leecher.utility.variables import BOT, MSG, BotTimes, Paths, Messages
from telegram_leecher.utility.helper import (
    getSize,
    fileType,
    keyboard,
    multipartArchive,
    sizeUnit,
    speedETA,
    status_bar,
    sysINFO,
    getTime,
)

def _spawn(cmd: list, cwd: str | None = None):
    """Start an external tool without a shell.

    Return the Popen object, or None when the tool cannot be started. A shell
    would also have failed quietly (exit 127, no output file), so callers keep
    the same flow: no output means failure.
    """
    try:
        return subprocess.Popen(cmd, cwd=cwd)
    except OSError as e:
        logging.error(f"Cannot start {cmd[0]}: {e}")
        return None

def _check(proc, cmd: list) -> None:
    """Raise TaskAbort when an external tool did not finish successfully.

    Call it after the wait loop and before deleting any source file.
    7z and unrar exit with 1 for non-fatal warnings, so 1 counts as success.
    The command line is never logged because it can hold a password.
    """
    tool = cmd[0]
    if proc is None:
        raise TaskAbort(f"{tool} could not be started. Is it installed?")
    code = proc.poll()
    ok = (0, 1) if tool in ("7z", "unrar") else (0,)
    if code not in ok:
        logging.error(f"{tool} exited with code {code}")
        raise TaskAbort(f"{tool} failed with exit code {code}.")

async def videoConverter(file: str):

    def convert_to_mp4(input_file, out_file):
        clip = VideoClip(input_file)
        clip.write_videofile(
            out_file,
            codec="libx264",
            audio_codec="aac",
            ffmpeg_params=["-strict", "-2"],
        )

    async def msg_updater(c: int, tr, engine: str):
        messg = f"╭「" + "░" * c + "█" + "░" * (11 - c) + "」"
        messg += f"\n├⏳ **Status »** __Running 🏃🏼‍♂️__\n├🕹 **Attempt »** __{tr}__"
        messg += f"\n├⚙️ **Engine »** __{engine}__\n├💪🏼 **Handler »** __{core}__"
        messg += f"\n╰🍃 **Time Spent »** __{getTime((datetime.now() - BotTimes.start_time).seconds)}__"
        try:
            await MSG.status_msg.edit_text(
                text=Messages.task_msg + mtext + messg + sysINFO(),
                reply_markup=keyboard(),
            )
        except Exception:
            pass

    name, ext = ospath.splitext(file)

    if ext.lower() in [".mkv", ".mp4"]:
        return file  # Return if It's already mp4 / mkv file

    c, out_file, Err = 0, f"{name}.{BOT.Options.video_out}", False
    gpu = 1 if shutil.which("nvidia-smi") else 0

    quality = ["-preset", "slow", "-qp", "0"] if BOT.Options.convert_quality else []

    if gpu == 1:
        cmd = ["ffmpeg", "-y", "-i", file, *quality, "-c:v", "h264_nvenc", "-c:a", "copy", out_file]
        core = "GPU"
    else:
        cmd = ["ffmpeg", "-y", "-i", file, *quality, "-c:v", "libx264", "-c:a", "copy", out_file]
        core = "CPU"

    mtext = f"<b>🎥 Converting Video »</b>\n\n{ospath.basename(file)}\n\n"

    proc = _spawn(cmd)

    while proc is not None and proc.poll() is None:
        await msg_updater(c, "1st", "FFmpeg 🏍")
        c = (c + 1) % 12
        await sleep(3)

    if ospath.exists(out_file) and getSize(out_file) == 0:
        os.remove(out_file)
        Err = True
    elif not ospath.exists(out_file):
        Err = True

    if Err:
        proc = Thread(target=convert_to_mp4, name="Moviepy", args=(file, out_file))
        proc.start()
        core = "CPU"
        while proc.is_alive():  # Until ytdl is downloading
            await msg_updater(c, "2nd", "Moviepy 🛵")
            c = (c + 1) % 12
            await sleep(3)

    if ospath.exists(out_file) and getSize(out_file) == 0:
        os.remove(out_file)
        Err = True
    elif not ospath.exists(out_file):
        Err = True
    else:
        Err = False

    if Err:
        logging.error("This Video Can't Be Converted !")
        return file
    else:
        os.remove(file)
        return out_file


async def sizeChecker(file_path, remove: bool):
    # max_size = 2097152000  # 2 GB
    max_size = BOT.SPLIT_SIZE_BYTES
    file_size = os.stat(file_path).st_size

    if file_size > max_size:
        if not ospath.exists(Paths.temp_zpath):
            makedirs(Paths.temp_zpath)
        _, filename = ospath.split(file_path)
        filename = filename.lower()
        if (
            filename.endswith(".zip")
            or filename.endswith(".rar")
            or filename.endswith(".7z")
            or filename.endswith(".tar")
            or filename.endswith(".gz")
        ):
            await splitArchive(file_path, max_size)
        else:
            f_type = fileType(file_path)
            if f_type == "video" and BOT.Options.is_split:
                # TODO: Store the size in a constant variable
                await splitVideo(file_path, BOT.SPLIT_SIZE_MB, remove)
            else:
                await archive(file_path, True, remove)
            await sleep(2)
        return True
    else:
        return False


async def archive(path, is_split, remove: bool):
    dir_p, p_name = ospath.split(path)
    if len(BOT.Options.custom_name) != 0:
        name = BOT.Options.custom_name
    elif ospath.isfile(path):
        name = ospath.basename(path)
    else:
        name = Messages.download_name
    Messages.status_head = f"<b>🔐 ZIPPING » </b>\n\n<code>{name}</code>\n"
    Messages.download_name = f"{name}.zip"
    BotTimes.task_start = datetime.now()

    out_zip = f"{Paths.temp_zpath}/{name}.zip"
    if len(BOT.Options.zip_pswd) == 0:
        cmd = ["zip"]
        if ospath.isdir(path):
            cmd.append("-r")
        if is_split:
            cmd += ["-s", f"{BOT.SPLIT_SIZE_MB}m"]
        cmd += ["-0", out_zip, p_name]
        proc = _spawn(cmd, cwd=dir_p or None)
    else:
        cmd = ["7z", "a", "-mx=0", "-tzip", f"-p{BOT.Options.zip_pswd}"]
        if is_split:
            cmd.append(f"-v{BOT.SPLIT_SIZE_MB}m")
        cmd += [out_zip, path]
        proc = _spawn(cmd)
    total_size = getSize(path)
    total_in_unit = sizeUnit(total_size)
    while proc is not None and proc.poll() is None:
        speed_string, eta, percentage = speedETA(
            BotTimes.task_start, getSize(Paths.temp_zpath), total_size
        )
        await status_bar(
            Messages.status_head,
            speed_string,
            percentage,
            getTime(eta),
            sizeUnit(getSize(Paths.temp_zpath)),
            total_in_unit,
            "Xr-Zipp 🔒",
        )
        await sleep(1)

    _check(proc, cmd)

    if remove:
        if ospath.isfile(path):
            os.remove(path)
        else:
            shutil.rmtree(path)


async def extract(zip_filepath, remove: bool):
    _, filename = ospath.split(zip_filepath)
    Messages.status_head = f"<b>📂 EXTRACTING »</b>\n\n<code>{filename}</code>\n"
    p = [f"-p{BOT.Options.unzip_pswd}"] if len(BOT.Options.unzip_pswd) != 0 else []
    name, ext = ospath.splitext(filename)
    file_pattern, real_name, temp_unzip_path, total_ = (
        "",
        name,
        Paths.temp_unzip_path,
        0,
    )
    if ext == ".rar":
        if "part" in name:
            cmd = ["unrar", "x", "-kb", "-idq", *p, zip_filepath, temp_unzip_path]
            file_pattern = "rar"
        else:
            cmd = ["unrar", "x", *p, zip_filepath, temp_unzip_path]

    elif ext == ".tar":
        cmd = ["tar", "-xvf", zip_filepath, "-C", temp_unzip_path]
    elif ext == ".gz":
        cmd = ["tar", "-zxvf", zip_filepath, "-C", temp_unzip_path]
    else:
        cmd = ["7z", "x", *p, zip_filepath, f"-o{temp_unzip_path}"]
        if ext == ".001":
            file_pattern = "7z"
        elif ext == ".z01":
            file_pattern = "zip"

    if file_pattern == "":
        total_ = getSize(zip_filepath)
        total = sizeUnit(total_)
    else:
        real_name, total_ = multipartArchive(zip_filepath, file_pattern, False)
        total = sizeUnit(total_)

    BotTimes.task_start = datetime.now()

    proc = _spawn(cmd)

    while proc is not None and proc.poll() is None:
        speed_string, eta, percentage = speedETA(
            BotTimes.task_start,
            getSize(temp_unzip_path),
            total_,
        )
        await status_bar(
            Messages.status_head,
            speed_string,
            percentage,
            getTime(eta),
            sizeUnit(getSize(temp_unzip_path)),
            total,
            "Xr-Unzip 🔓",
        )
        await sleep(1)

    _check(proc, cmd)

    if remove:
        multipartArchive(zip_filepath, file_pattern, True)

        if ospath.exists(zip_filepath):
            os.remove(zip_filepath)

    Messages.download_name = real_name


async def splitArchive(file_path, max_size):
    _, filename = ospath.split(file_path)
    new_path = f"{Paths.temp_zpath}/{filename}"
    Messages.status_head = f"<b>✂️ SPLITTING » </b>\n\n<code>{filename}</code>\n"
    # Get the total size of the file
    total_size = ospath.getsize(file_path)

    BotTimes.task_start = datetime.now()

    with open(file_path, "rb") as f:
        chunk = f.read(max_size)
        i = 1
        bytes_written = 0
        while chunk:
            # Generate filename for this chunk
            ext = str(i).zfill(3)
            output_filename = "{}.{}".format(new_path, ext)

            # Write chunk to file
            with open(output_filename, "wb") as out:
                out.write(chunk)

            bytes_written += len(chunk)
            speed_string, eta, percentage = speedETA(
                BotTimes.task_start, bytes_written, total_size
            )
            await status_bar(
                Messages.status_head,
                speed_string,
                percentage,
                getTime(eta),
                sizeUnit(bytes_written),
                sizeUnit(total_size),
                "Xr-Split ✂️",
            )
            # Get next chunk
            chunk = f.read(max_size)
            i += 1  # Increment chunk counter


async def splitVideo(file_path, max_size, remove: bool):
    _, filename = ospath.split(file_path)
    just_name, extension = ospath.splitext(filename)

    # FFmpeg command to get video information in JSON format
    cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", file_path]

    bitrate = None
    try:
        # Run the command and get output
        output = subprocess.check_output(cmd)
        video_info = json.loads(output)
        # Get bitrate in bits per second
        bitrate = float(video_info["format"]["bit_rate"])
    except subprocess.CalledProcessError:
        logging.error("Error: Could not get video bitrate")
        bitrate = 1000

    # Convert target size from MB to bits
    target_size_bits = max_size * 8 * 1024 * 1024

    # Calculate duration in seconds
    duration = int(target_size_bits / bitrate)

    Messages.status_head = f"<b>✂️ SPLITTING » </b>\n\n<code>{filename}</code>\n"
    total_size = getSize(file_path)
    total_in_unit = sizeUnit(total_size)
    target_bytes = max_size * 1024 * 1024
    prefix = f"{just_name}.part"

    def parts():
        return [
            ospath.join(Paths.temp_zpath, f)
            for f in os.listdir(Paths.temp_zpath)
            if f.startswith(prefix) and f.endswith(extension)
        ]

    fits = False
    for attempt in range(1, 4):
        duration = max(1, duration)
        cmd = [
            "ffmpeg", "-i", file_path, "-c", "copy",
            "-f", "segment", "-segment_time", str(duration),
            "-segment_start_number", "1",
            "-reset_timestamps", "1",
            f"{Paths.temp_zpath}/{just_name}.part%03d{extension}",
        ]
        BotTimes.task_start = datetime.now()
        proc = _spawn(cmd)
        while proc is not None and proc.poll() is None:
            speed_string, eta, percentage = speedETA(
                BotTimes.task_start, getSize(Paths.temp_zpath), total_size
            )
            await status_bar(
                Messages.status_head,
                speed_string,
                percentage,
                getTime(eta),
                sizeUnit(getSize(Paths.temp_zpath)),
                total_in_unit,
                "Xr-Split ✂️",
            )
            await sleep(1)

        _check(proc, cmd)

        biggest = max((getSize(p) for p in parts()), default=0)
        fits = 0 < biggest <= BOT.TG_MAX_BYTES
        if fits:
            break

        logging.warning(
            f"Split attempt {attempt}: biggest part is {sizeUnit(biggest)}"
        )
        for p in parts():
            os.remove(p)
        if biggest == 0:
            break
        duration = int(duration * target_bytes / biggest * 0.95)

    if not fits:
        logging.warning("Video split failed to fit, falling back to zip split")
        await archive(file_path, True, remove)
        return

    if remove:
        os.remove(file_path)
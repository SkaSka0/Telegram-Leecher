# copyright 2023 © Xron Trix | https://github.com/Xrontrix10


import re
import logging
import subprocess
import asyncio
from collections import deque
from datetime import datetime
from colab_leecher.utility.helper import sizeUnit, status_bar
from colab_leecher.utility.errors import LinkError, TaskAbort
from colab_leecher.utility.variables import BOT, Aria2c, Paths, Messages, BotTimes


async def aria2_Download(link: str, num: int):
    global BotTimes, Messages
    name_d = get_Aria2c_Name(link)
    BotTimes.task_start = datetime.now()
    Messages.status_head = f"<b>📥 DOWNLOADING FROM » </b><i>🔗Link {str(num).zfill(2)}</i>\n\n<b>🏷️ Name » </b><code>{name_d}</code>\n"

    # Create a command to run aria2p with the link
    command = [
        "aria2c",
        "-x16",
        "--seed-time=0",
        "--summary-interval=1",
        "--max-tries=3",
        "--console-log-level=notice",
        "-d",
        Paths.down_path,
        link,
    ]

    # Async subprocess: waiting for output must not block the event loop,
    # otherwise the Cancel button is dead while aria2c is silent (a magnet
    # without peers prints nothing).
    proc = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    tail = deque(maxlen=20)  # last lines, for the error log
    try:
        while True:
            raw = await proc.stdout.readline()  # type: ignore
            if not raw:
                break
            line = raw.decode("utf-8", errors="replace")
            tail.append(line.rstrip())
            await on_output(line)
        exit_code = await proc.wait()
    finally:
        # Cancel (CancelledError) or any error: never leave aria2c running.
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
    error_output = "\n".join(tail)
    if exit_code != 0:
        if exit_code == 3:
            reason = "The resource was not found."
        elif exit_code == 9:
            reason = "Not enough disk space available."
        elif exit_code == 19:
            reason = "Name resolution failed."
        elif exit_code == 22:
            reason = "The server sent a bad or unexpected HTTP response (it may be blocking the connection)."
        elif exit_code == 24:
            reason = "HTTP authorization failed."
        else:
            reason = f"aria2c exited with code {exit_code}."
        logging.error(f"{reason} Link: {link}\nError: {error_output}")
        if exit_code == 9:
            raise TaskAbort(reason)
        raise LinkError(reason)

def get_Aria2c_Name(link):
    if len(BOT.Options.custom_name) != 0:
        return BOT.Options.custom_name
    if BOT.Options.link_name:
        return BOT.Options.link_name
    cmd = ["aria2c", "-x10", "--dry-run", "--file-allocation=none", link]
    result = subprocess.run(cmd, stdout=subprocess.PIPE)
    stdout_str = result.stdout.decode("utf-8")
    filename = stdout_str.split("complete: ")[-1].split("\n")[0]
    name = filename.split("/")[-1]
    if len(name) == 0:
        name = "UNKNOWN DOWNLOAD NAME"
    return name


async def on_output(output: str):
    global link_info
    total_size = "0B"
    progress_percentage = "0B"
    downloaded_bytes = "0B"
    eta = "0S"
    try:
        if "ETA:" in output:
            parts = output.split()
            total_size = parts[1].split("/")[1]
            total_size = total_size.split("(")[0]
            progress_percentage = parts[1][parts[1].find("(") + 1 : parts[1].find(")")]
            downloaded_bytes = parts[1].split("/")[0]
            eta = parts[4].split(":")[1][:-1]
    except Exception as do:
        logging.error(f"Could't Get Info Due to: {do}")

    percentage = re.findall(r"\d+\.\d+|\d+", progress_percentage)[0]  # type: ignore
    down = re.findall(r"\d+\.\d+|\d+", downloaded_bytes)[0]  # type: ignore
    down_unit = re.findall("[a-zA-Z]+", downloaded_bytes)[0]
    if "G" in down_unit:
        spd = 3
    elif "M" in down_unit:
        spd = 2
    elif "K" in down_unit:
        spd = 1
    else:
        spd = 0

    elapsed_time_seconds = (datetime.now() - BotTimes.task_start).seconds

    if elapsed_time_seconds >= 270 and not Aria2c.link_info:
        logging.error("Failed to get download information ! Probably dead link 💀")
    # Only Do this if got Information
    if total_size != "0B":
        # Calculate download speed
        Aria2c.link_info = True
        current_speed = (float(down) * 1024**spd) / elapsed_time_seconds
        speed_string = f"{sizeUnit(current_speed)}/s"

        await status_bar(
            Messages.status_head,
            speed_string,
            int(percentage),
            eta,
            downloaded_bytes,
            total_size,
            "Aria2c 🧨",
        )

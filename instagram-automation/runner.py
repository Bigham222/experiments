#!/usr/bin/env python3
"""
Main runner — called by Windows Task Scheduler (or manually for testing).

Normal usage (unattended):
    pythonw runner.py           <- no console window, used by Task Scheduler

Testing usage:
    python runner.py --test     <- skips idle check and sleep, shows console output
    python runner.py --setup-schedule  <- creates the initial Task Scheduler task
"""

import argparse
import asyncio
import ctypes
import json
import logging
import os
import random
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR     = Path(__file__).parent.resolve()
CONFIG_FILE  = BASE_DIR / "config.json"
COOKIES_FILE = BASE_DIR / "cookies.json"
LOCK_FILE    = BASE_DIR / "instagram.lock"
TARGET_URL   = "https://www.instagram.com"

# ── Logging ──────────────────────────────────────────────────────────────────

def setup_logging(log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

logger = logging.getLogger(__name__)


def log_run(status: str, **kwargs) -> None:
    """Append a structured line to the log."""
    parts = [status] + [f"{k}={v}" for k, v in kwargs.items()]
    logger.info(" | ".join(parts))


# ── Config ───────────────────────────────────────────────────────────────────

def load_config() -> dict:
    with open(CONFIG_FILE, encoding="utf-8") as f:
        return json.load(f)


# ── Lock file ────────────────────────────────────────────────────────────────

def acquire_lock() -> bool:
    if LOCK_FILE.exists():
        return False
    LOCK_FILE.write_text(str(os.getpid()))
    return True


def release_lock() -> None:
    LOCK_FILE.unlink(missing_ok=True)


# ── Idle detection (Windows API) ─────────────────────────────────────────────

class _LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def get_idle_seconds() -> float:
    """Seconds since the last mouse or keyboard input."""
    lii = _LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(_LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    elapsed_ms = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
    return elapsed_ms / 1000.0


def wait_for_idle(threshold_s: float, max_wait_s: float) -> bool:
    """
    Wait until the system has been idle for at least threshold_s seconds.
    Returns True if achieved, False if max_wait_s expired first.
    """
    logger.info(f"Waiting for {threshold_s/60:.0f} min of idle time "
                f"(will give up after {max_wait_s/3600:.1f} h)...")
    deadline = time.time() + max_wait_s

    while time.time() < deadline:
        idle = get_idle_seconds()
        if idle >= threshold_s:
            logger.info(f"Idle threshold reached ({idle:.0f}s idle). Starting session.")
            return True
        time.sleep(30)

    logger.warning("Max postpone window expired — user was active too long. Skipping.")
    return False


# ── Internet check ───────────────────────────────────────────────────────────

def has_internet(host: str = "8.8.8.8") -> bool:
    result = subprocess.run(
        ["ping", "-n", "1", "-w", "2000", host],
        capture_output=True,
    )
    return result.returncode == 0


def wait_for_internet(retries: int = 4, wait_s: int = 30) -> bool:
    for attempt in range(retries):
        if has_internet():
            return True
        if attempt < retries - 1:
            logger.warning(f"No internet. Retrying in {wait_s}s... ({attempt+1}/{retries})")
            time.sleep(wait_s)
    return False


# ── ffmpeg recording ─────────────────────────────────────────────────────────

# Domains to block (ads, trackers). Add more as needed.
_AD_DOMAINS = [
    "doubleclick.net", "googlesyndication.com", "googleadservices.com",
    "adnxs.com", "scorecardresearch.com", "pixel.facebook.com",
    "connect.facebook.net", "amazon-adsystem.com",
]


def _build_ffmpeg_cmd(output_path: Path, with_audio: bool) -> list:
    cmd = [
        "ffmpeg", "-y",
        "-f", "gdigrab", "-framerate", "30", "-i", "desktop",
    ]
    if with_audio:
        cmd += ["-f", "dshow", "-i", "audio=Stereo Mix (2- Realtek(R) Audio)"]
    cmd += [
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-pix_fmt", "yuv420p",
    ]
    if with_audio:
        cmd += ["-c:a", "aac", "-b:a", "128k"]
    cmd.append(str(output_path))
    return cmd


def start_recording(output_path: Path) -> subprocess.Popen:
    """Start ffmpeg. Tries with Stereo Mix audio first; falls back to video-only."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    for with_audio in [True, False]:
        cmd = _build_ffmpeg_cmd(output_path, with_audio)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        if proc.poll() is None:
            # Process still running — ffmpeg started successfully
            mode = "video + Stereo Mix audio" if with_audio else "video-only (Stereo Mix unavailable)"
            logger.info(f"Recording started ({mode}).")
            return proc
        # ffmpeg exited immediately, try next option
        logger.warning(f"ffmpeg failed {'with audio' if with_audio else 'video-only'} "
                       f"(code {proc.returncode}). {'Retrying without audio...' if with_audio else 'Recording unavailable.'}")

    # Both failed — return the last process so the caller can handle it
    return proc


def stop_recording(proc: subprocess.Popen) -> None:
    try:
        proc.stdin.write(b"q")
        proc.stdin.flush()
        proc.wait(timeout=15)
    except Exception:
        proc.kill()


def get_output_path(config: dict) -> Path:
    recordings_dir = BASE_DIR / config["recordings_dir"]
    recordings_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    return recordings_dir / f"{ts}.mp4"


# ── Instagram automation ─────────────────────────────────────────────────────

async def dismiss_popups(page) -> None:
    """Dismiss common Instagram dialogs (notifications, cookie banners, etc.)."""
    for text in ["Not Now", "Not now", "Skip", "Allow", "Cancel", "Close"]:
        try:
            await page.click(f'button:has-text("{text}")', timeout=1000)
            await page.wait_for_timeout(400)
        except Exception:
            pass
    try:
        await page.click('[aria-label="Close"]', timeout=1000)
    except Exception:
        pass


async def click_first_story(page) -> bool:
    """
    Find and click the first available story ring.
    Tries multiple selector strategies with fallbacks.
    Returns True if the story viewer opened successfully.
    """
    await page.wait_for_timeout(2000)

    # Strategy 1: canvas-based story rings (Instagram renders avatars as <canvas>).
    # Try every button from index 0 — don't assume index 0 is always "Your Story".
    try:
        btns = page.locator('button:has(canvas), div[role="button"]:has(canvas)')
        count = await btns.count()
        for i in range(min(count, 6)):
            try:
                await btns.nth(i).click(timeout=3000)
                await page.wait_for_timeout(2000)
                if "/stories/" in page.url:
                    return True
            except Exception:
                continue
    except Exception:
        pass

    # Strategy 2: story links by href
    try:
        stories = page.locator('a[href*="/stories/"]')
        count = await stories.count()
        for i in range(min(count, 6)):
            try:
                await stories.nth(i).click(timeout=3000)
                await page.wait_for_timeout(2000)
                if "/stories/" in page.url:
                    return True
            except Exception:
                continue
    except Exception:
        pass

    # Strategy 3: aria-label approach
    try:
        rings = page.locator('[aria-label*="story" i]')
        count = await rings.count()
        for i in range(min(count, 6)):
            try:
                await rings.nth(i).click(timeout=3000)
                await page.wait_for_timeout(2000)
                if "/stories/" in page.url:
                    return True
            except Exception:
                continue
    except Exception:
        pass

    # Strategy 4: positional click near the top of the feed
    try:
        viewport = page.viewport_size or {"width": 1280, "height": 900}
        for x_pct in [0.10, 0.16, 0.22, 0.28]:
            await page.mouse.click(int(viewport["width"] * x_pct), 105)
            await page.wait_for_timeout(2000)
            if "/stories/" in page.url:
                return True
    except Exception:
        pass

    return False


async def advance_story(page, config: dict) -> None:
    """Wait a human-like delay then click the right side to go to the next story."""
    delay_ms = random.uniform(
        config["story_delay_min_seconds"],
        config["story_delay_max_seconds"],
    ) * 1000
    await page.wait_for_timeout(delay_ms)

    # Click the right 70% of the screen, vertically centred
    try:
        viewport = page.viewport_size or {"width": 1280, "height": 900}
        x = int(viewport["width"] * 0.72)
        y = int(viewport["height"] * 0.50)
        await page.mouse.click(x, y)
    except Exception:
        await page.keyboard.press("ArrowRight")


async def _block_ads(route) -> None:
    """Block requests to known ad/tracker domains."""
    if any(d in route.request.url for d in _AD_DOMAINS):
        await route.abort()
    else:
        await route.continue_()


async def _unmute_videos(page) -> None:
    """Unmute story audio: press M (Instagram shortcut) + force via JavaScript."""
    try:
        await page.keyboard.press("m")  # Instagram's mute/unmute shortcut
    except Exception:
        pass
    try:
        await page.evaluate("""
            document.querySelectorAll('video').forEach(v => {
                v.muted = false;
                v.volume = 1.0;
            });
        """)
    except Exception:
        pass


def _record_audio_only(output_path: Path) -> subprocess.Popen:
    """Capture Stereo Mix audio only (no video) via ffmpeg."""
    cmd = [
        "ffmpeg", "-y",
        "-f", "dshow", "-i", "audio=Stereo Mix (2- Realtek(R) Audio)",
        "-c:a", "aac", "-b:a", "128k",
        str(output_path),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


TRIM_SECONDS = 12  # seconds to cut from the start (Instagram load/navigation time)


def _process_recording(video_path: Path, audio_path: Path | None, output_path: Path) -> bool:
    """
    Convert Playwright's webm (VP9) to a proper H264 mp4.
    Optionally merges Stereo Mix audio. Trims the first TRIM_SECONDS seconds.
    Returns True on success.
    """
    cmd = ["ffmpeg", "-y"]
    # Input-side seek: trim first TRIM_SECONDS from both inputs
    cmd += ["-ss", str(TRIM_SECONDS), "-i", str(video_path)]
    if audio_path and audio_path.exists():
        cmd += ["-ss", str(TRIM_SECONDS), "-i", str(audio_path)]
    # Re-encode video VP9 → H264 (required for MP4 container)
    cmd += [
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
    ]
    if audio_path and audio_path.exists():
        cmd += ["-c:a", "aac", "-b:a", "128k", "-shortest"]
    cmd.append(str(output_path))
    result = subprocess.run(cmd, capture_output=True)
    return result.returncode == 0


async def run_story_session(config: dict) -> dict:
    """Open Instagram, record all stories using Playwright's built-in video recording."""
    from playwright.async_api import async_playwright

    recordings_dir = BASE_DIR / config["recordings_dir"]
    recordings_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    final_path   = recordings_dir / f"{ts}.mp4"
    audio_path   = recordings_dir / f"{ts}_audio.aac"  # temp audio file
    merged_path  = recordings_dir / f"{ts}_merged.mp4"  # temp merged file

    result = {
        "output_file": str(final_path),
        "stories_advanced": 0,
        "duration_seconds": 0,
        "success": False,
        "error": None,
    }

    # Start audio-only recording (Stereo Mix)
    audio_proc = _record_audio_only(audio_path)
    time.sleep(1)  # let audio recording initialise
    audio_ok = audio_proc.poll() is None
    if not audio_ok:
        logger.warning("Stereo Mix audio capture failed — recording video-only.")

    start_time = time.time()
    browser = None

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,  # invisible — works overnight with lid closed
                args=["--autoplay-policy=no-user-gesture-required"],
            )
            context = await browser.new_context(
                storage_state=str(COOKIES_FILE),
                viewport={"width": 1280, "height": 800},
                record_video_dir=str(recordings_dir),
                record_video_size={"width": 1280, "height": 800},
            )
            # Block ads at the network level (use lambda to avoid cleanup errors on close)
            await context.route("**/*", lambda route, req=None: asyncio.ensure_future(
                route.abort() if any(d in route.request.url for d in _AD_DOMAINS)
                else route.continue_()
            ))
            page = await context.new_page()

            logger.info("Navigating to Instagram...")
            await page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=30_000)
            await page.wait_for_timeout(3000)

            if "accounts/login" in page.url:
                raise RuntimeError("Not logged in. Run setup.py to refresh your session.")

            await dismiss_popups(page)

            logger.info("Looking for stories...")
            if not await click_first_story(page):
                raise RuntimeError("Could not find or open any stories. "
                                   "Your friends may have no active stories.")

            logger.info("Story viewer open — watching stories at natural speed...")
            max_seconds = config["max_record_minutes"] * 60
            last_url = page.url

            # Unmute once — Instagram keeps the mute state for the whole session
            await _unmute_videos(page)

            while time.time() - start_time < max_seconds:
                if "/stories/" not in page.url:
                    logger.info("All stories done (returned to feed).")
                    break

                current_url = page.url
                if current_url != last_url:
                    # New story loaded — re-unmute in case Instagram reset it
                    await _unmute_videos(page)
                    result["stories_advanced"] += 1
                    last_url = current_url

                await page.wait_for_timeout(500)  # poll every 0.5s

        result["success"] = True

    except Exception as exc:
        logger.error(f"Session error: {exc}")
        result["error"] = str(exc)
    finally:
        result["duration_seconds"] = int(time.time() - start_time)

        # Stop audio recording
        if audio_ok:
            stop_recording(audio_proc)

        # Close page first so Playwright finalises the video file
        video_tmp = None
        try:
            video_tmp = await page.video.path()
            await page.close()
        except Exception:
            pass
        if browser:
            try:
                await browser.close()
            except Exception:
                pass

        # Convert Playwright's webm → H264 mp4 (trim + optional audio merge)
        raw_webm = Path(video_tmp) if video_tmp else None
        if raw_webm and raw_webm.exists():
            audio = audio_path if (audio_ok and audio_path.exists()) else None
            if _process_recording(raw_webm, audio, final_path):
                raw_webm.unlink(missing_ok=True)   # delete raw webm
                if audio:
                    audio_path.unlink(missing_ok=True)  # delete temp audio
                    logger.info(f"Video + audio saved: {final_path.name}")
                else:
                    logger.info(f"Video saved (no audio): {final_path.name}")
            else:
                logger.warning("Post-processing failed — keeping raw webm.")
        else:
            logger.warning("No video file was produced.")

    return result


async def run_with_retry(config: dict) -> dict:
    """Run the session, retry once on failure."""
    for attempt in range(2):
        if attempt > 0:
            logger.info("Retrying session in 30s...")
            await asyncio.sleep(30)
        result = await run_story_session(config)
        if result["success"]:
            return result
    return result


# ── Sleep ────────────────────────────────────────────────────────────────────

def sleep_pc() -> None:
    logger.info("Putting PC to sleep...")
    time.sleep(3)  # give Task Scheduler time to register the new task
    subprocess.run(
        ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
        capture_output=True,
    )


# ── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Instagram Story Recorder")
    parser.add_argument("--test", action="store_true",
                        help="Skip idle check and sleep (for testing)")
    parser.add_argument("--setup-schedule", action="store_true",
                        help="Create the initial Task Scheduler task and exit")
    args = parser.parse_args()

    # Load config early so we can set up logging
    config = load_config()
    setup_logging(BASE_DIR / config["log_file"])

    logger.info("=" * 60)
    logger.info(f"Runner started (test_mode={args.test})")

    # ── Setup-schedule shortcut ───────────────────────────────────────────────
    if args.setup_schedule:
        from scheduler import schedule_next_run
        schedule_next_run(config)
        logger.info("Initial schedule created. You're all set!")
        return

    # ── Lock ─────────────────────────────────────────────────────────────────
    if not acquire_lock():
        logger.warning("Lock file exists — another instance is already running. Exiting.")
        sys.exit(0)

    try:
        # ── Cookies check ────────────────────────────────────────────────────
        if not COOKIES_FILE.exists():
            logger.error("cookies.json not found. Run 'python setup.py' first.")
            log_run("FAILED", reason="no_cookies")
            return

        # ── Internet ─────────────────────────────────────────────────────────
        if not wait_for_internet():
            logger.error("No internet connection after retries.")
            log_run("FAILED", reason="no_internet")
            from scheduler import schedule_next_run
            schedule_next_run(config)
            return

        # ── Idle check ───────────────────────────────────────────────────────
        if not args.test:
            idle_ok = wait_for_idle(
                threshold_s=config["idle_threshold_minutes"] * 60,
                max_wait_s=config["max_postpone_hours"] * 3600,
            )
            if not idle_ok:
                log_run("SKIPPED", reason="user_active_too_long")
                from scheduler import schedule_next_run
                schedule_next_run(config)
                return

        # ── Record stories ───────────────────────────────────────────────────
        result = asyncio.run(run_with_retry(config))

        if result["success"]:
            duration = result["duration_seconds"]
            log_run(
                "SUCCESS",
                stories_advanced=result["stories_advanced"],
                duration=f"{duration//60}m{duration%60}s",
                file=Path(result["output_file"]).name,
            )
        else:
            log_run("FAILED", reason=result.get("error", "unknown"))

        if args.test:
            logger.info("[TEST MODE] Done.")

    finally:
        release_lock()
        logger.info("Runner finished.")


if __name__ == "__main__":
    main()

import asyncio
import os
import builtins
import contextvars
import shutil
import time
import uuid
from pathlib import Path
from playwright.async_api import async_playwright,Error as PlaywrightError
from contextlib import asynccontextmanager

_APP_DIR = Path(__file__).resolve().parent

# Every scrape gets its own private folder for screenshots/PDFs/downloads so two users
# running at the same time can never overwrite, delete or receive each other's files.
# BASE_DIR stays a drop-in replacement: `Path(BASE_DIR, "biodata.pdf")` is unchanged at
# every call site, it just resolves to the running job's folder.
_job_dir_var: contextvars.ContextVar = contextvars.ContextVar(
    "acadex_job_dir", default=None
)


class _JobDir(os.PathLike):
    def __fspath__(self) -> str:
        return str(_job_dir_var.get() or _APP_DIR)

    def __str__(self) -> str:
        return self.__fspath__()

    def __truediv__(self, other):
        return Path(self.__fspath__()) / other


BASE_DIR = _JobDir()

MAX_CONCURRENT_SCRAPES = max(1, int(os.getenv("MAX_CONCURRENT_SCRAPES", "2")))
# Safety net so a stuck page or an ignored prompt can't hold a slot forever.
SCRAPE_JOB_TIMEOUT = int(os.getenv("SCRAPE_JOB_TIMEOUT", "1800"))
# Chromium grows over time; restart it (only while idle) after this many jobs.
BROWSER_RECYCLE_AFTER = int(os.getenv("BROWSER_RECYCLE_AFTER", "50"))

_LAUNCH_ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
# --single-process makes one crashed page take down the whole shared browser (and every
# other job using it), so it is OFF unless you explicitly set CHROMIUM_SINGLE_PROCESS=1.
if os.getenv("CHROMIUM_SINGLE_PROCESS", "0") == "1":
    _LAUNCH_ARGS += ["--single-process", "--no-zygote"]

_scrape_slots = asyncio.Semaphore(MAX_CONCURRENT_SCRAPES)
_browser_lock = asyncio.Lock()
_pw = None
_browser = None
_active_jobs = 0
_jobs_on_browser = 0


def _sweep_stale_job_dirs():
    """Remove job folders left behind by a crash (older than 6 hours)."""
    try:
        cutoff = time.time() - 6 * 3600
        for old in Path(_APP_DIR, ".jobs").glob("*"):
            if old.stat().st_mtime < cutoff:
                shutil.rmtree(old, ignore_errors=True)
    except Exception:
        pass


_sweep_stale_job_dirs()


async def _get_browser():
    """Return the shared Chromium, (re)launching it if it is missing or has crashed."""
    global _pw, _browser, _jobs_on_browser
    async with _browser_lock:
        if _browser is None or not _browser.is_connected():
            if _browser is not None:
                print("Shared browser disconnected, relaunching")
            _browser = None
            for attempt in (1, 2):
                if _pw is None:
                    _pw = await async_playwright().start()
                try:
                    _browser = await _pw.chromium.launch(
                        headless=True, args=_LAUNCH_ARGS
                    )
                    break
                except Exception:
                    try:
                        await _pw.stop()
                    except Exception:
                        pass
                    _pw = None
                    if attempt == 2:
                        raise
            _jobs_on_browser = 0
        _jobs_on_browser += 1
        return _browser


async def _recycle_browser_if_due():
    global _browser
    async with _browser_lock:
        if (
            _browser is not None
            and _active_jobs == 0
            and _jobs_on_browser >= BROWSER_RECYCLE_AFTER
        ):
            try:
                await _browser.close()
            except Exception:
                pass
            _browser = None


async def warm_browser():
    """Launch the shared Chromium at startup so the first user doesn't pay for (or hit a
    failure during) a cold launch. Never raises: if it fails, the first job retries."""
    try:
        await _get_browser()
        print("Chromium warmed up")
    except Exception as e:
        print(f"Chromium warm-up failed (will retry on first job): {e!r}")


async def shutdown_browser():
    global _pw, _browser
    async with _browser_lock:
        try:
            if _browser is not None:
                await _browser.close()
        except Exception:
            pass
        try:
            if _pw is not None:
                await _pw.stop()
        except Exception:
            pass
        _browser = None
        _pw = None


async def _open_page(job):
    """Open this job's isolated context + first page. If the shared browser turns out to
    be dead (crashed between jobs or between the liveness check and now), force a fresh
    launch and try once more instead of failing the user's request."""
    global _browser
    last_error = None
    for attempt in (1, 2, 3):
        context = None
        try:
            browser = await _get_browser()
            context = await browser.new_context()
            job.context = context  # closed for us on every exit path
            page = await context.new_page()
            return context, page
        except PlaywrightError as e:
            last_error = e
            print(f"Opening page failed (attempt {attempt}): {e!r}")
            if context is not None:
                try:
                    await context.close()
                except Exception:
                    pass
            job.context = None
            # Only discard the shared browser if it is really dead; otherwise a transient
            # error here would kill another user's in-flight scrape.
            dead = "closed" in str(e).lower()
            async with _browser_lock:
                if _browser is not None and (dead or not _browser.is_connected()):
                    try:
                        await _browser.close()
                    except Exception:
                        pass
                    _browser = None
            await asyncio.sleep(1.5 * attempt)
    raise last_error


@asynccontextmanager
async def _scrape_slot(message):
    """Wait for a free scrape slot (telling the user they're queued), then hold it."""
    global _active_jobs
    if _scrape_slots.locked():
        try:
            await message.answer(
                "⏳ The server is busy with other requests. You're in the queue and will start automatically."
            )
        except Exception:
            pass
    await _scrape_slots.acquire()
    _active_jobs += 1
    try:
        yield
    finally:
        _active_jobs -= 1
        _scrape_slots.release()
        try:
            await _recycle_browser_if_due()
        except Exception:
            pass


class _Job:
    context = None


@asynccontextmanager
async def _job_workspace(message):
    """Private folder + guaranteed context cleanup + overall time limit for one scrape."""
    job = _Job()
    job_dir = Path(_APP_DIR, ".jobs", uuid.uuid4().hex)
    job_dir.mkdir(parents=True, exist_ok=True)
    token = _job_dir_var.set(job_dir)
    limit = asyncio.timeout(SCRAPE_JOB_TIMEOUT)
    try:
        async with limit:
            yield job
    except builtins.TimeoutError:
        # `TimeoutError` in this module is Playwright's, so the builtin is named explicitly.
        if not limit.expired():
            raise
        try:
            await message.answer(
                "⏱ This took too long and was stopped. Please try again."
            )
        except Exception:
            pass
    finally:
        if job.context is not None:
            try:
                await job.context.close()  # only this job's context; the shared browser stays up
            except Exception:
                pass
        _job_dir_var.reset(token)
        shutil.rmtree(job_dir, ignore_errors=True)
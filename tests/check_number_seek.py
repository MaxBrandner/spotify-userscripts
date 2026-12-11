"""Check on the live page that the number keys jump within the current song."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from selenium.common.exceptions import NoSuchElementException  # noqa: E402
from selenium.webdriver import ActionChains, Keys  # noqa: E402

from browser import ROOT, start_firefox  # noqa: E402
from spotify_session import (  # noqa: E402
    ensure_playing, open_track_search, play_row, player_button, player_is_playing,
    real_click, wait_for,
)

SCRIPT = ROOT / "number-seek" / "spotify-number-seek.user.js"
QUERY = "bohemian rhapsody"  # long enough that a few seconds of drift do not matter
SETTLE_S = 1.2
TOLERANCE = 0.03

# Position as a share of the song, from the progress bar's own labels.
FRACTION = """
const parse = (s) => s.split(':').reduce((acc, part) => acc * 60 + Number(part), 0);
const pos = document.querySelector('[data-testid="playback-position"]').textContent;
const dur = document.querySelector('[data-testid="playback-duration"]').textContent;
return parse(pos) / parse(dur.replace('-', ''));
"""
BLUR = "document.activeElement.blur()"
ADD_FIELD = """
const field = document.createElement('input');
field.id = 'seek-test-field';
field.style.cssText = 'position:fixed;top:0;left:0;z-index:99999;width:200px;height:40px';
document.body.append(field);
field.focus();
"""
FIELD_TEXT = "return document.getElementById('seek-test-field').value"
REMOVE_FIELD = "document.getElementById('seek-test-field').remove()"
# Ctrl/Alt+digit switch browser tabs, so these are simulated in the page.
MODIFIED_DIGIT = """
const event = new KeyboardEvent('keydown', {
  key: '7', [arguments[0]]: true, bubbles: true, cancelable: true,
});
document.body.dispatchEvent(event);
return event.defaultPrevented;
"""

failures = []


def check(name, passed, detail=""):
    print(("ok  " if passed else "FAIL"), name, detail)
    if not passed:
        failures.append(name)


def press(driver, keys):
    ActionChains(driver).send_keys(keys).perform()
    time.sleep(SETTLE_S)


def fraction(driver):
    return driver.execute_script(FRACTION)


def jumps_to(driver, name, keys, expected):
    driver.execute_script(BLUR)
    press(driver, keys)
    value = fraction(driver)
    check(name, abs(value - expected) < TOLERANCE, f"{value:.3f}")


def main():
    driver = start_firefox(headless="--visible" not in sys.argv)
    try:
        driver.set_window_size(1400, 900)
        rows = open_track_search(driver, QUERY)
        time.sleep(2.5)  # the rows need a moment before their play buttons exist
        try:
            play_row(driver, rows[0])
        except NoSuchElementException:
            pass  # the song is already the current one, its button says Pause
        ensure_playing(driver)
        time.sleep(2)  # a resumed song may still jump to its saved position
        driver.execute_script(SCRIPT.read_text(encoding="utf-8"))

        jumps_to(driver, "4 jumps to 40%", "4", 0.4)
        jumps_to(driver, "9 jumps to 90%", "9", 0.9)
        jumps_to(driver, "0 jumps to the start", "0", 0.0)
        jumps_to(driver, "numpad 6 jumps to 60%", Keys.NUMPAD6, 0.6)
        check("still playing after jumps", player_is_playing(driver))

        real_click(driver, player_button(driver))
        wait_for(lambda: not player_is_playing(driver), 5)
        jumps_to(driver, "jump while paused", "2", 0.2)
        check("stays paused", not player_is_playing(driver))

        before = fraction(driver)
        driver.execute_script(ADD_FIELD)
        press(driver, "8")
        check("digit is typed in a text field",
              driver.execute_script(FIELD_TEXT) == "8" and abs(fraction(driver) - before) < TOLERANCE)
        driver.execute_script(REMOVE_FIELD)

        for modifier in ("ctrlKey", "altKey", "metaKey"):
            check(f"{modifier} + digit is left alone", not driver.execute_script(MODIFIED_DIGIT, modifier))
    finally:
        driver.quit()
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()

"""Exercise reading and WebView recovery on a fresh, rooted Android emulator."""
import re
import subprocess
import time
from xml.etree import ElementTree

PACKAGE = "ua.shlemko.bibliia"


def adb(*args):
    result = subprocess.run(
        ["adb", *args], capture_output=True, text=True, check=True, timeout=45
    )
    return result.stdout.strip()


def find(label, timeout=75):
    deadline = time.monotonic() + timeout
    names = []
    while time.monotonic() < deadline:
        raw = adb("exec-out", "uiautomator", "dump", "/dev/tty")
        start = raw.find("<?xml")
        end = raw.find("</hierarchy>")
        if start >= 0 and end > start:
            nodes = ElementTree.fromstring(raw[start : end + len("</hierarchy>")])
            names = []
            parents = {child: parent for parent in nodes.iter() for child in parent}
            for node in nodes.iter("node"):
                if node.get("package") != PACKAGE:
                    continue
                for prop in ("text", "content-desc"):
                    name = node.get(prop, "")
                    if not name:
                        continue
                    names.append(name[:70])
                    if label not in name:
                        continue
                    bounds = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.get("bounds", ""))
                    if bounds:
                        left, top, right, bottom = map(int, bounds.groups())
                        # WebView exposes partially clipped accessibility nodes.
                        # Intersect with every scrollable ancestor before selecting a tap.
                        original_height = bottom - top
                        ancestor = parents.get(node)
                        while ancestor is not None:
                            if ancestor.get("scrollable") == "true":
                                clip = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", ancestor.get("bounds", ""))
                                if clip:
                                    x1, y1, x2, y2 = map(int, clip.groups())
                                    left, top = max(left,x1), max(top,y1)
                                    right, bottom = min(right,x2), min(bottom,y2)
                            ancestor = parents.get(ancestor)
                        if node.get("clickable") == "true" and bottom-top < min(48, original_height*0.7):
                            continue
                        if right > left and bottom > top:
                            return (left + right) // 2, (top + bottom) // 2
        time.sleep(0.5)
    raise AssertionError(f"Missing {label!r} in Android accessibility tree: {names[:25]}")


def find_scrolling(label, max_swipes=12):
    """Find a visible row in a scrollable WebView, not merely an off-screen XML node."""
    size = adb("shell", "wm", "size")
    w, h = map(int, re.findall(r"(\d+)x(\d+)", size)[-1])
    for attempt in range(max_swipes + 1):
        try:
            return find(label, timeout=4)
        except AssertionError:
            if attempt == max_swipes:
                raise
            adb("shell", "input", "swipe", str(w//2), str(int(h*.77)),
                str(w//2), str(int(h*.32)), "400")
            time.sleep(1)


def tap(label):
    x, y = find(label)
    adb("shell", "input", "tap", str(x), str(y))


def launch():
    adb("shell", "am", "start", "-W", "-n", PACKAGE + "/.ReaderActivity")


def acknowledge_immersive_confirmation(timeout=12):
    """Acknowledge the Android SystemUI first-run immersive education dialog."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        raw = adb("exec-out", "uiautomator", "dump", "/dev/tty")
        start, end = raw.find("<?xml"), raw.find("</hierarchy>")
        if start >= 0 and end > start:
            nodes = list(ElementTree.fromstring(raw[start:end + len("</hierarchy>")]).iter("node"))
            for node in nodes:
                if node.get("package") != "com.android.systemui":
                    continue
                label = node.get("text", "") or node.get("content-desc", "")
                if label.lower().strip() not in ("got it", "ok"):
                    continue
                if "Viewing full screen" not in raw and "immersive" not in raw.lower():
                    continue
                bounds = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.get("bounds", ""))
                if bounds:
                    left, top, right, bottom = map(int, bounds.groups())
                    adb("shell", "input", "tap", str((left+right)//2), str((top+bottom)//2))
                    print("Acknowledged Android SystemUI immersive education", flush=True)
                    time.sleep(1)
                    return
            if any(n.get("package") == PACKAGE and "На початку створив Бог" in n.get("text", "") for n in nodes):
                return
        time.sleep(.5)


def main():
    launch()
    find("Буття")
    tap("Повноекранне читання")
    acknowledge_immersive_confirmation()
    find("На початку створив Бог")
    raw=adb("exec-out","uiautomator","dump","/dev/tty")
    for label in ("Вийти з повноекранного режиму","Старий Завіт","Тлумачення глави","Повноекранне читання"):
        assert label not in raw, "Unexpected immersive chrome: "+label
    assert "Для виходу" not in raw
    tap("На початку створив Бог")
    find("Повноекранне читання")
    raw=adb("exec-out","uiautomator","dump","/dev/tty")
    assert "Додати до закладок" not in raw, "Exit tap opened a verse action sheet"
    tap("Повноекранне читання")
    find("На початку створив Бог")
    size=adb("shell","wm","size")
    w,h=map(int,re.findall(r"(\d+)x(\d+)",size)[-1])
    adb("shell","input","swipe",str(w//2),str(int(h*.78)),str(w//2),str(int(h*.35)),"450")
    time.sleep(.6)
    raw=adb("exec-out","uiautomator","dump","/dev/tty")
    assert "Повноекранне читання" not in raw, "Swipe exited immersive reading"
    adb("shell","input","tap",str(w//2),str(h//2))
    find("Повноекранне читання")
    tap("Повноекранне читання")
    adb("shell","input","keyevent","4")
    find("Повноекранне читання")
    # Restore the first verse for the existing bookmark smoke test.
    for _ in range(3):
        adb("shell","input","swipe",str(w//2),str(int(h*.32)),str(w//2),str(int(h*.80)),"350")
        time.sleep(.3)
    find("На початку створив Бог")
    print("Immersive reading toggle, exit and system back passed", flush=True)
    tap("Про застосунок")
    x,y=find_scrolling("Джерела")
    adb("shell","input","tap",str(x),str(y))
    find("Біблія — переклад Патріарха Філарета")
    tap("Назад")
    find("Про застосунок")
    tap("Закрити")
    print("Source attribution sheet passed", flush=True)
    tap("Отці")
    find_scrolling("Іоан Золотоустий")
    tap("Читання")
    tap("На початку створив Бог")
    tap("Додати до закладок")
    tap("Закладки")
    find("Буття 1:1")
    print("Genesis and bookmarks passed", flush=True)

    tap("Пошук")
    tap("Ін 3:16")
    tap("Від Іоана 3:16")
    find("Бо так полюбив Бог")
    tap("Вигляд читання")
    tap("Темна")
    tap("Закрити")
    time.sleep(.5)
    print("Reference lookup and reading controls passed", flush=True)

    pid = adb("shell", "pidof", PACKAGE)
    services = adb("shell", "ps", "-A", "-o", "PID,ARGS")
    provider = re.search(r"Current WebView package \(name, version\): \(([^,]+),", adb("shell", "dumpsys", "webviewupdate"))
    assert provider, "Android did not report an active WebView provider"
    process = re.escape(provider.group(1)) + r":sandboxed_process\S*"
    renderers = re.findall(r"^\s*(\d+)\s+" + process, services, re.MULTILINE)
    if len(renderers) != 1:
        raise AssertionError(f"Expected one isolated WebView renderer, found {renderers}")
    adb("shell", "kill", "-9", renderers[0])
    time.sleep(2)
    find("Бо так полюбив Бог")
    assert pid == adb("shell", "pidof", PACKAGE), "The Android activity process died"
    print("Reading position restored after renderer loss", flush=True)

    adb("shell", "am", "force-stop", PACKAGE)
    launch()
    find("Бо так полюбив Бог")
    tap("Закладки")
    find("Буття 1:1")
    print("Reading position and bookmark survived cold launch", flush=True)


if __name__ == "__main__":
    main()

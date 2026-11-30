"""Test the actual bundled commentary corpus while the Android emulator is offline."""
from pathlib import Path
import json
import subprocess
import time
from smoke_android import adb,find,tap,launch,PACKAGE

def screenshot(name):
    target=Path("screenshots")/(name+".png")
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(subprocess.check_output(["adb","exec-out","screencap","-p"],timeout=20))

def main():
    adb("shell","pm","clear",PACKAGE)
    adb("shell","svc","wifi","disable")
    adb("shell","svc","data","disable")
    launch()
    find("Буття")
    tap("На початку створив Бог")
    tap("Тлумачення вірша")
    tap("Іоан Золотоустий")
    find("Бесіда друга")
    find("Бесіда третя")
    raw=adb("exec-out","uiautomator","dump","/dev/tty")
    assert "Бесіда шоста" not in raw, "Unrelated Genesis 1:14 homily shown for Genesis 1:1"
    screenshot("01-exact-verse")
    tap("Бесіда друга")
    find("Том IV")
    screenshot("02-commentary")
    adb("shell","input","keyevent","4")
    find("Іоан Золотоустий")
    adb("shell","input","keyevent","4")
    find("Тлумачення вірша")
    tap("Закрити")
    tap("Тлумачення глави")
    tap("Іоан Золотоустий")
    find("Бесіда друга")
    tap("Закрити")
    tap("Отці")
    tap("Іоан Золотоустий")
    find("Том IV")
    screenshot("03-volumes")
    tap("Том IV")
    tap("Бесіди на книгу Буття")
    tap("Бесіда друга")
    find("Бесіда друга")
    screenshot("04-work")
    adb("shell","input","keyevent","4")
    find("Бесіди на книгу Буття")
    adb("shell","input","keyevent","4")
    find("Том IV")
    tap("Вигляд читання")
    find("Системна")
    tap("Темна")
    screenshot("05-dark")
    tap("AMOLED")
    screenshot("06-amoled")
    tap("Світла")
    screenshot("07-light")
    tap("Системна")
    tap("Закрити")
    print("Offline verse filtering, work navigation, back stack and appearance passed",flush=True)

if __name__=="__main__":main()

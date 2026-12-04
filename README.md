# Біблія | Bible

Українська Біблія в перекладі Патріарха Київського і всієї Руси-України Філарета та англійське видання (Updated Brenton English Septuagint, American Standard Version Byzantine Text). Розробник застосунку — Василь Шлемко.

[Останній реліз / Latest release](https://github.com/famous37/bibliia-upckp-android/releases/latest) · [Відгуки / Feedback](https://github.com/famous37/bibliia-upckp-android/issues) · [Політика конфіденційності / Privacy policy](https://famous37.github.io/kalendar-upckp-android/privacy-bibliia.html)

**English:** Ukrainian-language Orthodox Bible in the translation of Patriarch Filaret, with all 77 books, including Psalm 151, notes, cross-references and appendices. Offline reading, scripture search, bookmarks, copying and sharing, adjustable typography and reading themes. Signed Android APK and Google Play AAB are available in the latest release.

## Видання

50 книг Старого Завіту та 27 книг Нового Завіту, включно з Псалмом 151. Збережено примітки, паралельні місця, чотири текстові додатки й шість сторінок покажчика старозавітних читань на церковних службах. Текст, пошук і додатки працюють офлайн.

## Читання

- У вкладці **Книги** оберіть Завіт, книгу та главу. Книгу також можна знайти за короткою назвою.
- **Пошук** приймає слово, фразу або посилання, наприклад `Ін 3:16`, `Пс 50` чи `Мф 5:9`.
- Торкніться номера глави над текстом для переходу до іншої глави чи вірша.
- Торкніться вірша, щоб зберегти його, скопіювати або надіслати. Останнє місце читання відновлюється під час запуску.
- Кнопка **Аа** змінює тему, шрифт, кегль і міжрядковий інтервал.

## Вебверсія / Web edition

[Відкрити Біблію в браузері](https://famous37.github.io/bibliia-upckp-android/) — адаптивне читання на телефоні, планшеті й комп’ютері; пошук, закладки, теми, посилання на уривки й офлайн-режим після першого повного завантаження. Вебверсія використовує точні ресурси опублікованого APK 3.1.0 (SHA-256 перевіряється): 77 книг українського видання, 79 книг англійського видання, перемикання мови, українські тлумачення Іполита Римського (4 книги), Іоана Золотоустого та Феофілакта Болгарського. Посилання на уривки зберігають мову видання.

Локальний запуск: `python -m pip install Pillow==11.3.0`, `python tools/build_bible_web.py /path/to/Bibliia-UPCKP-3.1.0.apk`, `python -m http.server --directory dist-web 8765`.

## Android

Актуальний реліз — 3.1.0. Підписані APK та AAB доступні на сторінці останнього релізу. Мінімальна версія Android 8.0 (API 26). Цільова версія Android 17 (API 37). Пакет `ua.shlemko.bibliia` встановлюється поряд зі старим застосунком. Закладки попереднього видання зберігаються в ньому.

## Збирання

Відкрийте проєкт у Android Studio з JDK 17, платформою Android SDK 37.0 та Build Tools 36.0.0. Для локальної збірки:

```sh
python3 tools/check_edition.py
./gradlew :app:assembleDebug
```

Пакет для тестування з’явиться в `app/build/outputs/apk/debug/`. Для релізу виконайте `./gradlew :app:lintRelease :app:assembleRelease` і використовуйте постійний ключ підпису проєкту.

Тексти й ілюстрації вже включені. Повторний імпорт з початкового APK:

```sh
python3 tools/import_edition.py 'Bible(UOC-KP).apk' app/src/main/assets/reader
python3 tools/check_edition.py
```

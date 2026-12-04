# Біблія | Bible

Українська та англійська Біблія для Android з офлайн-бібліотекою святоотцівських тлумачень. Розробник — Василь Шлемко.

Ukrainian and English Bible for Android with an offline Ukrainian-language patristic commentary library. Developer: Vasyl Shlemko.

## Українська редакція

Переклад Патріарха Філарета, видання Української Православної Церкви Київського Патріархату: 50 книг Старого Завіту, 27 книг Нового Завіту, включно з Псалмом 151 у Псалтирі. Збережено примітки, паралельні місця та церковні додатки.

## English edition

Old Testament: Updated Brenton English Septuagint. New Testament: American Standard Version Byzantine Text. 2 Esdras (3 Ezra in the Ukrainian edition) is supplied by the ASV archive. The source versification is retained.

## Святоотцівські тлумачення | Patristic commentaries

Українська офлайн-бібліотека / Ukrainian-language offline library:

- Священномученик Іполит Римський (II–III ст.) — Тлумачення на книгу пророка Даниїла, чотири книги. / St Hippolytus of Rome (2nd–3rd century) — Commentary on Daniel, four books.
- Святитель Іоан Золотоустий (IV–V ст.) — українські тлумачні твори. / St John Chrysostom (4th–5th century) — Ukrainian exegetical works.
- Блаженний Феофілакт Болгарський (XI–XII ст.) — тлумачення на 26 книг Нового Завіту. / Blessed Theophylact of Ohrid (11th–12th century) — commentaries on 26 New Testament books.

Тлумачення відкриваються у вкладці «Отці» та через відповідні глави і вірші української Біблії. Біблійні паралелі відокремлено від прямих тлумачень. Відсутні відповідники не створюються штучно.

Commentaries are accessible through the Fathers tab and related chapters and verses in the Ukrainian Bible edition. Biblical parallels are distinguished from direct commentaries. The English Bible does not include an English commentary library.

## Читання | Reading

- Офлайн-читання, пошук за текстом та біблійним посиланням, закладки, відновлення місця читання. / Offline reading, text and reference search, bookmarks, reading position.
- Перемикання мови, налаштування шрифту та міжрядкового інтервалу, системна, світла, темна й AMOLED-теми. / Language switching, font and line spacing settings, system, light, dark and AMOLED themes.
- Копіювання й поширення уривків із біблійними посиланнями. / Copy and share passages with references.
- Без реєстрації, реклами та вбудованої аналітики. / No registration, advertising or built-in analytics.

## Джерела | Sources

- Українська Біблія — переклад Патріарха Філарета, УПЦ КП.
- [Updated Brenton English Septuagint](https://ebible.org/englxxup/) and [American Standard Version Byzantine Text](https://ebible.org/engasvbt/) — public domain.
- [Наша Парафія](https://parafia.org.ua/biblioteka/svyatoottsivski-tvory/ioan-zolotoustyj-povne-zibrannya-tvorin-u-12-tomah/) — Іоан Золотоустий.
- [Благовіст](https://blagovist.info/) — Іоан Золотоустий, Феофілакт Болгарський.
- Hippolytus, Commentary on Daniel (CPG 1873). G. N. Bonwetsch / M. Richard (eds.), GCS N.F. 7, 2000; [Patristic Text Archive (BBAW)](https://github.com/PatristicTextArchive/pta_data/blob/ef861ab391ea35c5d85b41dd8d7ba2bf65530b21/data/pta0037/pta001/pta0037.pta001.pta-grc1.xml), 2020, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ukrainian translation and biblical index are adaptations; editorial verification remains incomplete.

## Android

Version **3.1.0** (versionCode 40). Android 8.0+ (API 26), target API 37. Package `ua.shlemko.bibliia`.

[Automated Android builds](https://github.com/famous37/bibliia-upckp-android/actions/workflows/bilingual-internal.yml) · [Published releases](https://github.com/famous37/bibliia-upckp-android/releases) · [Issues](https://github.com/famous37/bibliia-upckp-android/issues)

## Збірка | Build

The bilingual internal workflow prepares the English corpus, restores the curated Ukrainian Chrysostom pack from the previous CI artifact, imports Theophylact, expands and audits the verse index, verifies Hippolytus, runs Chromium tests, builds signed APK/AAB files, tests in-place installation and offline reading on Android 17, and publishes the stable release only if these checks pass. The same project signing key is retained. A clean checkout alone does not contain all generated assets; use the internal workflow for the complete bilingual distribution.

`./gradlew :app:lintRelease :app:assembleRelease` builds Android from a prepared checkout; `./gradlew -PplayDistribution=true :app:bundleRelease` builds the Google Play bundle. The Google Play variant disables GitHub update checks.

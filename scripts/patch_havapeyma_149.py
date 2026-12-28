import os
from pathlib import Path

root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
widget = root / "app/src/main/java/com/example/havapeyma/WeatherWidgetProvider.kt"
gradle = root / "app/build.gradle.kts"

g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.8"' not in g or "versionCode = 24" not in g:
    raise SystemExit("Expected exact HavaPeyma 1.4.8 base")
g = g.replace("versionCode = 24", "versionCode = 25", 1)
g = g.replace('versionName = "1.4.8"', 'versionName = "1.4.9"', 1)
gradle.write_text(g, encoding="utf-8")

s = main.read_text(encoding="utf-8")
# Keep ISO dates internally for API matching; convert every user-facing date.
s = s.replace('append("${weatherSticker(dayCode, true)}  ${dTimes.optString(i)}   بیشینه',
              'append("${weatherSticker(dayCode, true)}  ${persianDateLabel(dTimes.optString(i))}   بیشینه', 1)
s = s.replace('LocalDate.parse(date).format(DateTimeFormatter.ofPattern("EEE d MMM", Locale("fa")))','persianDateLabel(date)',1)
s = s.replace('append("تحلیل اختصاصی $selectedForecastDate\n")','append("تحلیل اختصاصی ${persianDateLabel(selectedForecastDate)}\n")',1)
s = s.replace('از ۱ مهر تا ${actual.throughDate}:','از ۱ مهر تا ${persianDateLabel(actual.throughDate)}:',1)
# Daily view must preserve the real per-day weather sticker/code; validate that it is present.
if 'weatherSticker(dayCode, true)' not in s:
    raise SystemExit("Daily forecast weather-code icon mapping missing")
if 'private fun persianDateLabel(isoDate:String)' not in s:
    raise SystemExit("Persian date formatter from 1.4.8 missing")
main.write_text(s, encoding="utf-8")

w = widget.read_text(encoding="utf-8")
if "import android.icu.text.SimpleDateFormat" not in w:
    w = w.replace("import java.text.SimpleDateFormat", "import android.icu.text.SimpleDateFormat as IcuSimpleDateFormat\nimport android.icu.util.ULocale\nimport java.text.SimpleDateFormat", 1)
w = w.replace('${dTimes.optString(i)}  ${max.optDouble(i).toInt()}°/${min.optDouble(i).toInt()}°',
              '${persianWidgetDate(dTimes.optString(i))}  ${max.optDouble(i).toInt()}°/${min.optDouble(i).toInt()}°', 1)
# Widget helper is top-level so all widget date labels use the same Persian calendar.
if "private fun persianWidgetDate" not in w:
    marker = "open class WeatherWidgetProvider"
    if marker not in w:
        raise SystemExit("WeatherWidgetProvider class anchor missing")
    helper = """private fun persianWidgetDate(isoDate: String): String = runCatching {
    val parsed = java.time.LocalDate.parse(isoDate)
    IcuSimpleDateFormat("EEE d MMM", ULocale("fa_IR@calendar=persian"))
        .format(java.util.Date.from(parsed.atStartOfDay(java.time.ZoneId.systemDefault()).toInstant()))
}.getOrDefault(isoDate)

"""
    w = w.replace(marker, helper + marker, 1)
widget.write_text(w, encoding="utf-8")
print("HavaPeyma 1.4.9: Persian date labels applied to main forecast, day selector, daily analysis, annual rainfall and widget; 16-day cards retain weather-code icons.")

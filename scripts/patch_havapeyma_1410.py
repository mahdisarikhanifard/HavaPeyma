import os, re
from pathlib import Path

root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.9"' not in g or "versionCode = 25" not in g:
    raise SystemExit("Expected exact HavaPeyma 1.4.9 base")
g = g.replace("versionCode = 25", "versionCode = 26", 1)
g = g.replace('versionName = "1.4.9"', 'versionName = "1.4.10"', 1)
gradle.write_text(g, encoding="utf-8")

s = main.read_text(encoding="utf-8")

def replace_function(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise SystemExit("Missing function: " + signature)
    brace = src.find("{", start)
    depth = 0
    in_string = False
    triple = False
    escaped = False
    i = brace
    while i < len(src):
        if not in_string and src.startswith('"""', i):
            triple = not triple
            i += 3
            continue
        ch = src[i]
        if not triple:
            if in_string:
                if escaped: escaped = False
                elif ch == "\\\\": escaped = True
                elif ch == '"': in_string = False
            elif ch == '"': in_string = True
            elif ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return src[:start] + replacement + src[i+1:]
        i += 1
    raise SystemExit("Unclosed function: " + signature)

hourly = """    private fun renderHourlyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
            .filterNot { it.startsWith("ساعت |", ignoreCase = true) }
        val timeRegex = Regex(""" + '"""' + """\\b([0-2]?\\d:[0-5]\\d)\\b""" + '"""' + """)
        val tempRegex = Regex(""" + '"""' + """(-?\\d+(?:\\.\\d+)?)\\s*°C?""" + '"""' + """)
        lines.forEachIndexed { index, line ->
            val timeMatch = timeRegex.find(line)
            val time = timeMatch?.groupValues?.get(1) ?: "ساعت ${index + 1}"
            val icon = line.substringBefore("  ").trim().takeIf { it.isNotBlank() } ?: "🌡️"
            val afterTime = if (timeMatch != null) line.substring(timeMatch.range.last + 1).trim() else line
            val tempMatch = tempRegex.find(afterTime)
            val temp = tempMatch?.value ?: "—"
            val details = if (tempMatch != null) afterTime.removeRange(tempMatch.range).trim() else afterTime
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                layoutDirection = View.LAYOUT_DIRECTION_RTL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(9), dp(6), dp(9), dp(6))
                background = roundedBackground(if (index % 2 == 0) 0xFFEAF3F7.toInt() else -1, 12, 0xFFDCE7EC.toInt())
            }
            row.addView(TextView(this).apply {
                text = icon; textSize = 27f; gravity = Gravity.CENTER
            }, LinearLayout.LayoutParams(dp(44), dp(44)))
            val info = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_VERTICAL }
            info.addView(TextView(this).apply {
                text = "$time    $temp"; textSize = 13f; setTextColor(0xFF183D59.toInt())
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            info.addView(TextView(this).apply {
                text = details; textSize = 10f; setTextColor(0xFF456477.toInt()); maxLines = 2
            })
            row.addView(info, LinearLayout.LayoutParams(0, -2, 1f))
            host.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(4) })
        }
        if (lines.isEmpty()) host.addView(TextView(this).apply {
            text = "اطلاعات ساعتی در دسترس نیست"; textSize = 11f; gravity = Gravity.CENTER
            setTextColor(0xFF718995.toInt())
        })
    }"""

daily = """    private fun renderDailyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
        lines.forEachIndexed { index, line ->
            // The first token is the exact sticker produced from the Open-Meteo WMO weather code.
            val icon = line.substringBefore("  ").trim().takeIf { it.isNotBlank() } ?: "🌡️"
            val summary = line.removePrefix(icon).trim()
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                layoutDirection = View.LAYOUT_DIRECTION_RTL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(9), dp(7), dp(9), dp(7))
                background = roundedBackground(if (index % 2 == 0) 0xFFEAF3F7.toInt() else -1, 12, 0xFFDCE7EC.toInt())
            }
            row.addView(TextView(this).apply {
                text = icon; textSize = 29f; gravity = Gravity.CENTER
            }, LinearLayout.LayoutParams(dp(48), dp(48)))
            row.addView(TextView(this).apply {
                text = summary; textSize = 11.5f; setTextColor(0xFF244354.toInt())
                setTypeface(typeface, android.graphics.Typeface.BOLD)
                gravity = Gravity.START; maxLines = 3
            }, LinearLayout.LayoutParams(0, -2, 1f))
            host.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(4) })
        }
        if (lines.isEmpty()) host.addView(TextView(this).apply {
            text = "اطلاعات روزانه در دسترس نیست"; textSize = 11f; gravity = Gravity.CENTER
            setTextColor(0xFF718995.toInt()); setPadding(0, dp(7), 0, dp(7))
        })
    }"""

s = replace_function(s, "    private fun renderHourlyForecast(", hourly)
s = replace_function(s, "    private fun renderDailyForecast(", daily)

# Preserve each hourly WMO weather code in the per-day model, so selected-day hours can show real stickers too.
old = "                                time = timestamp.substringAfter('T', \"--:--\").take(5),\n                                temperature = hTemps.optDouble(i, Double.NaN),"
new = "                                time = timestamp.substringAfter('T', \"--:--\").take(5),\n                                weatherCode = hCodes?.optInt(i, code) ?: code,\n                                temperature = hTemps.optDouble(i, Double.NaN),"
if old not in s: raise SystemExit("HourlyForecast constructor anchor missing")
s = s.replace(old, new, 1)

old = "                append(\"\\n\")\n            }\n        }\n        renderHourlyForecast(selectedHourlyTable, selectedDayHourly.text.toString())"
new = "                append(\"\\n\")\n            }\n        }\n        renderHourlyForecast(selectedHourlyTable, selectedDayHourly.text.toString())"
# Add icon to each selected-day hourly row.
old_line = '                append("${hour.time} | ${format(hour.temperature)}°C | ${formatMm(hour.precipitation)} mm | ")'
new_line = '                append("${weatherSticker(hour.weatherCode, true)}  ${hour.time}  ${format(hour.temperature)}°C | ${formatMm(hour.precipitation)} mm | ")'
if old_line not in s: raise SystemExit("Selected hourly row anchor missing")
s = s.replace(old_line, new_line, 1)

old = "    private data class HourlyForecast(\n        val time: String, val temperature: Double, val precipitation: Double,"
new = "    private data class HourlyForecast(\n        val time: String, val weatherCode: Int, val temperature: Double, val precipitation: Double,"
if old not in s: raise SystemExit("HourlyForecast data class anchor missing")
s = s.replace(old, new, 1)

main.write_text(s, encoding="utf-8")
print("1.4.10 forecast sticker fix applied: daily cards render the real WMO sticker, hourly cards retain weather icons, and selected-day hourly data now carries each hour's weather code.")

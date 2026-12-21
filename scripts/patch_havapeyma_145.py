import os
from pathlib import Path
root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.4"' not in g or "versionCode = 20" not in g:
    raise SystemExit("Expected exact HavaPeyma 1.4.4 base")
gradle.write_text(g.replace("versionCode = 20", "versionCode = 21", 1).replace('versionName = "1.4.4"', 'versionName = "1.4.5"', 1), encoding="utf-8")
s = main.read_text(encoding="utf-8")
start = s.index("    /** Responsive Persian table:")
end = s.index("    private fun roundedBackground", start)
helper = r'''    /** Hourly forecast: parse the clock first; never split a time at its colon. */
    private fun renderHourlyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
        val timeRegex = Regex("""\b([0-2]?\d:[0-5]\d)\b""")
        val tempRegex = Regex("""(-?\d+(?:\.\d+)?)\s*°""")
        lines.forEachIndexed { index, line ->
            val timeMatch = timeRegex.find(line)
            val time = timeMatch?.groupValues?.get(1) ?: "ساعت \${index + 1}"
            val afterTime = if (timeMatch != null) line.substring(timeMatch.range.last + 1).trim() else line
            val tempMatch = tempRegex.find(afterTime)
            val temperature = tempMatch?.value ?: "—"
            var details = if (tempMatch != null) afterTime.removeRange(tempMatch.range).trim() else afterTime
            details = details.replace(Regex("""^[☀️🌤️🌥️☁️🌧️⛅❄️🌙]+\s*"""), "")
            val metrics = details.split(Regex("""\s*[·|]\s*|\s{2,}""")).map { it.trim().trim('·', '|') }.filter { it.isNotBlank() }
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL; layoutDirection = View.LAYOUT_DIRECTION_RTL
                setPadding(dp(12), dp(10), dp(12), dp(10))
                background = roundedBackground(if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1, 13, 0xFFDCE7EC.toInt())
            }
            val heading = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; layoutDirection = View.LAYOUT_DIRECTION_RTL
            }
            heading.addView(TextView(this).apply {
                text = time; textSize = 15f; setTextColor(0xFF176A83.toInt())
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            }, LinearLayout.LayoutParams(0, -2, 1f))
            heading.addView(TextView(this).apply {
                text = temperature; textSize = 18f; setTextColor(0xFF183D59.toInt())
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            card.addView(heading)
            metrics.forEach { metric ->
                card.addView(TextView(this).apply {
                    text = metric; textSize = 11.5f; setTextColor(0xFF35566A.toInt())
                    gravity = Gravity.START; setPadding(0, dp(4), 0, 0)
                }, LinearLayout.LayoutParams(-1, -2))
            }
            host.addView(card, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
        if (lines.isEmpty()) host.addView(TextView(this).apply {
            text = "اطلاعات ساعتی در دسترس نیست"; textSize = 12f; gravity = Gravity.CENTER
            setTextColor(0xFF718995.toInt()); setPadding(dp(8), dp(12), dp(8), dp(12))
        })
    }

    /** Daily forecast: group the sunrise/sunset continuation under its date. */
    private fun renderDailyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
        val dateRegex = Regex("""\b\d{4}-\d{2}-\d{2}\b""")
        val groups = mutableListOf<Pair<String, MutableList<String>>>()
        lines.forEach { line ->
            val date = dateRegex.find(line)?.value
            if (date != null) groups.add(date to mutableListOf(line))
            else if (groups.isNotEmpty()) groups.last().second.add(line)
            else groups.add("پیش‌بینی" to mutableListOf(line))
        }
        groups.forEachIndexed { index, (date, details) ->
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL; layoutDirection = View.LAYOUT_DIRECTION_RTL
                setPadding(dp(12), dp(10), dp(12), dp(10))
                background = roundedBackground(if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1, 13, 0xFFDCE7EC.toInt())
            }
            card.addView(TextView(this).apply {
                text = date; textSize = 14f; setTextColor(0xFF176A83.toInt())
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            details.forEach { detail ->
                val cleaned = detail.replace(date, "").trim().trim('·', '|')
                if (cleaned.isNotBlank()) card.addView(TextView(this).apply {
                    text = cleaned; textSize = 12f; setTextColor(0xFF35566A.toInt())
                    setPadding(0, dp(5), 0, 0)
                }, LinearLayout.LayoutParams(-1, -2))
            }
            host.addView(card, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
        if (groups.isEmpty()) host.addView(TextView(this).apply {
            text = "اطلاعات روزانه در دسترس نیست"; textSize = 12f; gravity = Gravity.CENTER
            setTextColor(0xFF718995.toInt()); setPadding(dp(8), dp(12), dp(8), dp(12))
        })
    }

    /** Generic key/value renderer retained for non-time-series sections. */
    private fun renderTextTable(host: LinearLayout, source: String) {
        host.removeAllViews()
        source.lines().map { it.trim() }.filter { it.isNotBlank() }.forEachIndexed { index, line ->
            val cut = line.indexOf(": ")
            val label = if (cut > 0) line.substring(0, cut) else "جزئیات"
            val value = if (cut > 0) line.substring(cut + 2) else line
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; layoutDirection = View.LAYOUT_DIRECTION_RTL
                gravity = Gravity.CENTER_VERTICAL; setPadding(dp(10), dp(9), dp(10), dp(9))
                background = roundedBackground(if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1, 9, 0xFFDCE7EC.toInt())
            }
            row.addView(TextView(this).apply {
                text = label; textSize = 11f; setTextColor(0xFF718995.toInt())
            }, LinearLayout.LayoutParams(0, -2, 0.4f))
            row.addView(TextView(this).apply {
                text = value; textSize = 12f; setTextColor(0xFF244354.toInt())
                setTypeface(typeface, android.graphics.Typeface.BOLD); gravity = Gravity.END
            }, LinearLayout.LayoutParams(0, -2, 0.6f))
            host.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(5) })
        }
    }

'''
s = s[:start] + helper + s[end:]
for old, new in {
    "renderTextTable(hourlyTable, hourText)": "renderHourlyForecast(hourlyTable, hourText)",
    "renderTextTable(dailyTable, dayText)": "renderDailyForecast(dailyTable, dayText)",
    "renderTextTable(selectedHourlyTable, selectedDayHourly.text.toString())": "renderHourlyForecast(selectedHourlyTable, selectedDayHourly.text.toString())"
}.items():
    if s.count(old) != 1: raise SystemExit(f"Expected one call site: {old}; found {s.count(old)}")
    s = s.replace(old, new, 1)
main.write_text(s, encoding="utf-8")
print("Applied date-aware and time-aware table rendering for HavaPeyma 1.4.5.")

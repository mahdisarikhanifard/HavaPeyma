import os
from pathlib import Path
root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.5"' not in g or "versionCode = 21" not in g:
    raise SystemExit("Expected exact HavaPeyma 1.4.5 base")
gradle.write_text(g.replace("versionCode = 21", "versionCode = 22", 1).replace('versionName = "1.4.5"', 'versionName = "1.4.6"', 1), encoding="utf-8")
s = main.read_text(encoding="utf-8")
start = s.index("    /** Hourly forecast:")
end = s.index("    private fun roundedBackground", start)
helper = r'''    /** Compact hourly rows: time remains the key and forecast metrics stay separated. */
    private fun renderHourlyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
        val timeRegex = Regex("""\b([0-2]?\d:[0-5]\d)\b""")
        val tempRegex = Regex("""(-?\d+(?:\.\d+)?)\s*°C?""")
        lines.filterNot { it.startsWith("ساعت |", ignoreCase = true) }.forEachIndexed { index, line ->
            val tm = timeRegex.find(line)
            val time = tm?.groupValues?.get(1) ?: "ساعت ${index + 1}"
            val rest = if (tm != null) line.substring(tm.range.last + 1).trim() else line
            val tempMatch = tempRegex.find(rest)
            val temp = tempMatch?.value ?: "—"
            var details = if (tempMatch != null) rest.removeRange(tempMatch.range).trim() else rest
            details = details.replace(Regex("""^[☀️🌤️🌥️☁️🌧️⛅❄️🌙]+\s*"""), "").trim()
            val metrics = details.split(Regex("""\s*[·|]\s*|\s{2,}""")).map { it.trim().trim('·', '|') }.filter { it.isNotBlank() }
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; layoutDirection = View.LAYOUT_DIRECTION_RTL
                gravity = Gravity.CENTER_VERTICAL; setPadding(dp(7), dp(4), dp(7), dp(4))
                background = roundedBackground(if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1, 8, 0xFFDCE7EC.toInt())
            }
            row.addView(TextView(this).apply { text = time; textSize = 11f; setTextColor(0xFF176A83.toInt()); setTypeface(typeface, android.graphics.Typeface.BOLD); gravity = Gravity.CENTER }, LinearLayout.LayoutParams(dp(48), -2))
            row.addView(TextView(this).apply { text = temp; textSize = 12f; setTextColor(0xFF183D59.toInt()); setTypeface(typeface, android.graphics.Typeface.BOLD); gravity = Gravity.CENTER }, LinearLayout.LayoutParams(dp(48), -2))
            row.addView(TextView(this).apply { text = metrics.joinToString("  •  "); textSize = 10f; setTextColor(0xFF35566A.toInt()); gravity = Gravity.START; maxLines = 2 }, LinearLayout.LayoutParams(0, -2, 1f))
            host.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(2) })
        }
        if (lines.isEmpty()) host.addView(TextView(this).apply { text = "اطلاعات ساعتی در دسترس نیست"; textSize = 11f; gravity = Gravity.CENTER; setTextColor(0xFF718995.toInt()); setPadding(0, dp(7), 0, dp(7)) })
    }

    /** Compact daily rows; the date is the leading key. */
    private fun renderDailyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val dateRegex = Regex("""\b\d{4}-\d{2}-\d{2}\b""")
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
        lines.forEachIndexed { index, line ->
            val date = dateRegex.find(line)?.value ?: "روز ${index + 1}"
            val summary = line.replace(dateRegex, "").replace(Regex("""^[☀️🌤️🌥️☁️🌧️⛅❄️🌙]+\s*"""), "").trim()
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; layoutDirection = View.LAYOUT_DIRECTION_RTL; gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(8), dp(5), dp(8), dp(5))
                background = roundedBackground(if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1, 8, 0xFFDCE7EC.toInt())
            }
            row.addView(TextView(this).apply { text = date; textSize = 10.5f; setTextColor(0xFF176A83.toInt()); setTypeface(typeface, android.graphics.Typeface.BOLD); gravity = Gravity.CENTER }, LinearLayout.LayoutParams(dp(88), -2))
            row.addView(TextView(this).apply { text = summary; textSize = 10.5f; setTextColor(0xFF35566A.toInt()); gravity = Gravity.START; maxLines = 2 }, LinearLayout.LayoutParams(0, -2, 1f))
            host.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(2) })
        }
        if (lines.isEmpty()) host.addView(TextView(this).apply { text = "اطلاعات روزانه در دسترس نیست"; textSize = 11f; gravity = Gravity.CENTER; setTextColor(0xFF718995.toInt()); setPadding(0, dp(7), 0, dp(7)) })
    }

    /** Dense key/value rows for current conditions and air quality. */
    private fun renderTextTable(host: LinearLayout, source: String) {
        host.removeAllViews()
        source.lines().map { it.trim() }.filter { it.isNotBlank() }.forEachIndexed { index, line ->
            val cut = line.indexOf(": ")
            val label = if (cut > 0) line.substring(0, cut) else "جزئیات"
            val value = if (cut > 0) line.substring(cut + 2) else line
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; layoutDirection = View.LAYOUT_DIRECTION_RTL; gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(7), dp(4), dp(7), dp(4))
                background = roundedBackground(if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1, 7, 0xFFDCE7EC.toInt())
            }
            row.addView(TextView(this).apply { text = label; textSize = 10f; setTextColor(0xFF718995.toInt()) }, LinearLayout.LayoutParams(0, -2, 0.4f))
            row.addView(TextView(this).apply { text = value; textSize = 10.5f; setTextColor(0xFF244354.toInt()); setTypeface(typeface, android.graphics.Typeface.BOLD); gravity = Gravity.END }, LinearLayout.LayoutParams(0, -2, 0.6f))
            host.addView(row, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(2) })
        }
    }

'''
s = s[:start] + helper + s[end:]
old = 'runOnUiThread { mainWeather.text = "دریافت اطلاعات ناموفق بود"; details.text = "اتصال اینترنت را بررسی کنید و دوباره برنامه را باز کنید.\\n${e.message ?: "خطای شبکه"}" }'
new = 'runOnUiThread { mainWeather.textSize = 18f; mainWeather.text = "دریافت اطلاعات ممکن نشد"; details.textSize = 12f; details.text = "اتصال اینترنت را بررسی کنید و دوباره تلاش کنید.\\n${e.message ?: "خطای شبکه"}" }'
if old not in s:
    raise SystemExit("Network error UI block not found")
s = s.replace(old, new, 1)
main.write_text(s, encoding="utf-8")
print("Applied compact forecast rows and readable network error state for 1.4.6")

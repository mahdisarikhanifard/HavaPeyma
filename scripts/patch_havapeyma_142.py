import os
from pathlib import Path
root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle = root / "app/build.gradle.kts"
src = main.read_text(encoding="utf-8")

def rep(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    src = src.replace(old, new, 1)

g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.1"' not in g or "versionCode = 17" not in g:
    raise SystemExit("Expected exact 1.4.1 base")
gradle.write_text(g.replace("versionCode = 17", "versionCode = 18", 1).replace('versionName = "1.4.1"', 'versionName = "1.4.2"', 1), encoding="utf-8")
rep("    private lateinit var hourly: TextView\n", "    private lateinit var hourly: TextView\n    private lateinit var hourlyChart: TemperatureTrendView\n", "chart field")

a = src.index("    private fun buildUi() {")
b = src.index("    private fun dp(value: Int): Int", a)
ui = r'''    private fun buildUi() {
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFFF2F6FA.toInt()) }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            setPadding(dp(20), dp(18), dp(20), dp(20))
            background = android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
                intArrayOf(0xFF102C46.toInt(), 0xFF176A83.toInt(), 0xFF2597A7.toInt()))
                .apply { cornerRadii = floatArrayOf(0f,0f,0f,0f,dp(30).toFloat(),dp(30).toFloat(),dp(30).toFloat(),dp(30).toFloat()) }
        }
        header.addView(TextView(this).apply { text = "هوا پیما  ·  WEATHER"; textSize = 12f; letterSpacing = .12f; setTextColor(0xFFBCECF0.toInt()); gravity = Gravity.CENTER })
        cityTitle = TextView(this).apply { textSize = 25f; setTextColor(-1); gravity = Gravity.CENTER; setTypeface(typeface, android.graphics.Typeface.BOLD); text = city; setPadding(0, dp(7), 0, dp(2)) }
        header.addView(cityTitle)
        header.addView(TextView(this).apply { text = "پایش وضعیت هوا، پیش‌بینی و کیفیت جو"; textSize = 12f; gravity = Gravity.CENTER; setTextColor(0xFFD9EEF3.toInt()) })
        header.addView(actionButton("☆ ذخیره این شهر", 0xFF0C5268.toInt()) { saveCurrentCity() }, LinearLayout.LayoutParams(-2, dp(38)).apply { topMargin = dp(10) })

        val actions = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER; setPadding(dp(12), dp(12), dp(12), dp(8)) }
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val specs = listOf(
            Triple("↻ تازه‌سازی", 0xFF176A83.toInt()) { loadWeather() },
            Triple("◎ موقعیت من", 0xFF287F91.toInt()) { requestGps() },
            Triple("⌕ جست‌وجو", 0xFF287F91.toInt()) { showCitySearch() },
            Triple("★ شهرهای من", 0xFF287F91.toInt()) { showSavedCities() }
        )
        specs.forEachIndexed { i, item -> row.addView(actionButton(item.first, item.second, item.third), LinearLayout.LayoutParams(0, dp(44), 1f).apply { if (i < 3) marginEnd = dp(5) }) }
        actions.addView(row, LinearLayout.LayoutParams(-1, -2))
        val row2 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        row2.addView(actionButton("⌖ انتخاب نقطه روی نقشه", 0xFF35576C.toInt()) { showMapPicker() }, LinearLayout.LayoutParams(0, dp(42), 1f).apply { marginEnd = dp(5) })
        row2.addView(actionButton("⚙ تنظیمات", 0xFF35576C.toInt()) { showUpdateSettings() }, LinearLayout.LayoutParams(0, dp(42), 1f))
        actions.addView(row2, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(7) })

        val scroll = ScrollView(this).apply { clipToPadding = false }
        content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(14), dp(8), dp(14), dp(28)) }
        mainWeather = sectionText(42f, -1, true).apply { gravity = Gravity.CENTER }
        details = sectionText(13f, 0xFFE4F2F6.toInt()).apply { gravity = Gravity.CENTER; setLineSpacing(dp(3).toFloat(), 1f) }
        hourly = sectionText(13f, 0xFF28485A.toInt()).apply { setLineSpacing(dp(5).toFloat(), 1f) }
        daily = sectionText(13f, 0xFF28485A.toInt()).apply { setLineSpacing(dp(5).toFloat(), 1f) }
        air = sectionText(13f, 0xFF28485A.toInt()).apply { setLineSpacing(dp(5).toFloat(), 1f) }
        multiModel = sectionText(13f, 0xFF28485A.toInt()).apply { setLineSpacing(dp(5).toFloat(), 1f) }

        val hero = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER; setPadding(dp(18), dp(18), dp(18), dp(18))
            background = roundedBackground(0xFF183D59.toInt(), 26, 0xFF2A6680.toInt()); elevation = dp(4).toFloat()
        }
        hero.addView(TextView(this).apply { text = "وضعیت فعلی هوا"; textSize = 13f; setTextColor(0xFFB9DDE7.toInt()); gravity = Gravity.CENTER })
        hero.addView(TextView(this).apply { text = "🌤️"; textSize = 54f; gravity = Gravity.CENTER; tag = "weather_sticker"; setPadding(0, dp(5), 0, dp(2)) })
        hero.addView(mainWeather, LinearLayout.LayoutParams(-1, -2)); hero.addView(details, LinearLayout.LayoutParams(-1, -2))
        content.addView(hero, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(10) })

        addHeading("پیش‌بینی ساعتی", "۲۴ ساعت آینده")
        val hourlyCard = card(); hourlyChart = TemperatureTrendView(this)
        hourlyCard.addView(hourlyChart, LinearLayout.LayoutParams(-1, dp(118)).apply { bottomMargin = dp(10) })
        hourlyCard.addView(hourly); content.addView(hourlyCard)
        addHeading("چشم‌انداز روزهای آینده", "تا ۱۶ روز")
        val dailyCard = card(); dailyCard.addView(daily); content.addView(dailyCard)
        addHeading("تحلیل اختصاصی هر روز", "مقایسه مدل‌ها و بارندگی")
        val dayCard = card()
        val dayScroll = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }
        forecastDayButtons = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        dayScroll.addView(forecastDayButtons); dayCard.addView(dayScroll, LinearLayout.LayoutParams(-1, dp(50)))
        selectedDayAnalysis = sectionText(13f, 0xFF28485A.toInt()).apply { setLineSpacing(dp(4).toFloat(), 1f) }
        dayCard.addView(selectedDayAnalysis)
        dayCard.addView(actionButton("مشاهده در Google Weather", 0xFF2879C7.toInt()) { openGoogleWeather() }, LinearLayout.LayoutParams(-1, dp(42)).apply { topMargin = dp(8) })
        dayCard.addView(TextView(this).apply { text = "گزارش ساعتی روز انتخاب‌شده"; textSize = 14f; setTextColor(0xFF176A83.toInt()); setTypeface(typeface, android.graphics.Typeface.BOLD); setPadding(0, dp(14), 0, dp(5)) })
        selectedDayHourly = sectionText(12f, 0xFF35566A.toInt()).apply { setLineSpacing(dp(4).toFloat(), 1f) }
        dayCard.addView(selectedDayHourly); content.addView(dayCard)

        addHeading("کیفیت هوا و سلامت", "AQI · ذرات معلق · UV")
        val airCard = card(); airCard.addView(air); content.addView(airCard)
        addHeading("تحلیل چندمدلی", "ECMWF · GFS · ICON")
        val analysisCard = card(); analysisCard.addView(multiModel)
        analysisCard.addView(actionButton("⟳ تحلیل دوباره", 0xFF176A83.toInt()) { loadMultiModelAnalysis() }, LinearLayout.LayoutParams(-1, dp(42)).apply { topMargin = dp(8) })
        content.addView(analysisCard)
        content.addView(TextView(this).apply { text = "داده‌ها از Open-Meteo دریافت می‌شوند • پیش‌بینی‌ها ممکن است تغییر کنند"; textSize = 10f; setTextColor(0xFF718995.toInt()); gravity = Gravity.CENTER; setPadding(dp(4), dp(18), dp(4), dp(10)) })
        scroll.addView(content); root.addView(header); root.addView(actions); root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
    }

    private fun roundedBackground(color: Int, radius: Int, stroke: Int = 0): android.graphics.drawable.GradientDrawable =
        android.graphics.drawable.GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat(); if (stroke != 0) setStroke(dp(1), stroke) }

'''
src = src[:a] + ui + src[b:]

old_card = '''    private fun card(): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setPadding(dp(16), dp(14), dp(16), dp(14))
        background = android.graphics.drawable.GradientDrawable().apply {
            setColor(0xFFFFFFFF.toInt()); cornerRadius = dp(18).toFloat()
            setStroke(dp(1), 0xFFE4EDF0.toInt())
        }
        elevation = dp(2).toFloat()
        val lp = LinearLayout.LayoutParams(-1, ViewGroup.LayoutParams.WRAP_CONTENT)
        lp.bottomMargin = dp(6)
        layoutParams = lp
    }
'''
new_card = '''    private fun card(): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL; setPadding(dp(16), dp(15), dp(16), dp(15))
        background = roundedBackground(-1, 20, 0xFFE2EBF0.toInt()); elevation = dp(2).toFloat()
        layoutParams = LinearLayout.LayoutParams(-1, ViewGroup.LayoutParams.WRAP_CONTENT).apply { bottomMargin = dp(8) }
    }
'''
rep(old_card, new_card, "card styling")

old_heading = '''    private fun addHeading(label: String) {
        content.addView(TextView(this).apply {
            text = label; textSize = 16f; setTextColor(0xFF176F86.toInt())
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setPadding(dp(3), dp(16), dp(3), dp(8))
        })
    }
'''
new_heading = '''    private fun addHeading(label: String, detail: String = "") {
        val h = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(3), dp(15), dp(3), dp(7)) }
        h.addView(TextView(this).apply { text = label; textSize = 15f; setTextColor(0xFF183D59.toInt()); setTypeface(typeface, android.graphics.Typeface.BOLD) }, LinearLayout.LayoutParams(0, -2, 1f))
        if (detail.isNotBlank()) h.addView(TextView(this).apply { text = detail; textSize = 10f; setTextColor(0xFF66818E.toInt()) })
        content.addView(h)
    }
'''
rep(old_heading, new_heading, "heading styling")

rep('''                    hourly.text = hourText.ifBlank { "اطلاعات ساعتی در دسترس نیست" }
''', '''                    hourly.text = hourText.ifBlank { "اطلاعات ساعتی در دسترس نیست" }
                    val chartValues = if (hTemps != null) (firstHour until minOf(firstHour + 24, hTemps.length())).map { hTemps.optDouble(it, Double.NaN).toFloat() }.filter { it.isFinite() } else emptyList()
                    if (::hourlyChart.isInitialized) hourlyChart.setValues(chartValues)
''', "chart data")

rep('''/** Inexact repeating alarm for widgets; Android may batch delivery to save battery. */''', '''/** 24-hour temperature trend chart. */
class TemperatureTrendView(context: Context) : android.view.View(context) {
    private var values: List<Float> = emptyList()
    private val line = android.graphics.Paint(3).apply { color = 0xFF1686A0.toInt(); strokeWidth = 5f; style = android.graphics.Paint.Style.STROKE; strokeCap = android.graphics.Paint.Cap.ROUND; strokeJoin = android.graphics.Paint.Join.ROUND }
    private val grid = android.graphics.Paint(3).apply { color = 0xFFE6EEF2.toInt(); strokeWidth = 1.5f }
    private val fill = android.graphics.Paint(3).apply { color = 0x331686A0; style = android.graphics.Paint.Style.FILL }
    private val label = android.graphics.Paint(3).apply { color = 0xFF547180.toInt(); textSize = 27f }
    fun setValues(v: List<Float>) { values = v.filter { it.isFinite() }; invalidate() }
    override fun onDraw(c: android.graphics.Canvas) {
        super.onDraw(c)
        val l = 38f; val r = width - 16f; val t = 18f; val b = height - 25f
        if (r <= l || b <= t) return
        for (i in 0..2) { val y = t + (b - t) * i / 2f; c.drawLine(l, y, r, y, grid) }
        if (values.size < 2) { c.drawText("نمودار دما پس از دریافت اطلاعات نمایش داده می‌شود", l, height / 2f, label); return }
        val low = (values.minOrNull() ?: 0f) - 2f
        val span = ((values.maxOrNull() ?: 1f) - low + 2f).coerceAtLeast(1f)
        val path = android.graphics.Path()
        values.forEachIndexed { i, v ->
            val x = l + (r - l) * i / (values.size - 1).toFloat()
            val y = b - (v - low) / span * (b - t)
            if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
        }
        val area = android.graphics.Path(path); area.lineTo(r, b); area.lineTo(l, b); area.close()
        c.drawPath(area, fill); c.drawPath(path, line)
        c.drawText(values.first().toInt().toString() + "°", l, height - 3f, label)
        label.textAlign = android.graphics.Paint.Align.RIGHT
        c.drawText(values.last().toInt().toString() + "°", r, height - 3f, label)
        label.textAlign = android.graphics.Paint.Align.LEFT
    }
}

/** Inexact repeating alarm for widgets; Android may batch delivery to save battery. */''', "temperature chart")

main.write_text(src, encoding="utf-8")
print("Applied HavaPeyma 1.4.2 redesign.")

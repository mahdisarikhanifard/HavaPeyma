import os
from pathlib import Path
root=Path(os.environ["PROJECT_DIR"])
p=root/"app/src/main/java/com/example/havapeyma/MainActivity.kt"
gp=root/"app/build.gradle.kts"
g=gp.read_text(encoding="utf-8")
if 'versionName = "1.4.3"' not in g or "versionCode = 19" not in g: raise SystemExit("Expected 1.4.3")
gp.write_text(g.replace("versionCode = 19","versionCode = 20",1).replace('versionName = "1.4.3"','versionName = "1.4.4"',1),encoding="utf-8")
s=p.read_text(encoding="utf-8")
def rep(a,b,label):
    global s
    if s.count(a)!=1: raise SystemExit(label+" anchor count "+str(s.count(a)))
    s=s.replace(a,b,1)
rep("import android.widget.TextView\n","import android.widget.TextView\nimport android.widget.TableLayout\nimport android.widget.TableRow\nimport android.view.View\n","imports")
rep("    private lateinit var selectedDayHourly: TextView\n","""    private lateinit var selectedDayHourly: TextView
    private lateinit var currentTable: LinearLayout
    private lateinit var hourlyTable: LinearLayout
    private lateinit var dailyTable: LinearLayout
    private lateinit var airTable: LinearLayout
    private lateinit var selectedTable: LinearLayout
    private lateinit var selectedHourlyTable: LinearLayout
    private lateinit var modelTable: LinearLayout
""","fields")
rep("""        hero.addView(mainWeather, LinearLayout.LayoutParams(-1, -2)); hero.addView(details, LinearLayout.LayoutParams(-1, -2))
        content.addView(hero, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(10) })
""","""        hero.addView(mainWeather, LinearLayout.LayoutParams(-1, -2)); hero.addView(details, LinearLayout.LayoutParams(-1, -2))
        currentTable = newTableHost(); hero.addView(currentTable, LinearLayout.LayoutParams(-1, -2))
        content.addView(hero, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(10) })
""","current host")
rep("        hourlyCard.addView(hourly); content.addView(hourlyCard)\n","        hourlyTable = newTableHost(); hourlyCard.addView(hourlyTable); content.addView(hourlyCard)\n","hourly host")
rep("        val dailyCard = card(); dailyCard.addView(daily); content.addView(dailyCard)\n","        val dailyCard = card(); dailyTable = newTableHost(); dailyCard.addView(dailyTable); content.addView(dailyCard)\n","daily host")
rep("        dayCard.addView(selectedDayAnalysis)\n","        dayCard.addView(selectedDayAnalysis)\n        selectedTable = newTableHost(); dayCard.addView(selectedTable)\n","selected host")
rep("        dayCard.addView(selectedDayHourly); content.addView(dayCard)\n","        selectedHourlyTable = newTableHost(); dayCard.addView(selectedHourlyTable); content.addView(dayCard)\n","selected hourly host")
rep("        val airCard = card(); airCard.addView(air); content.addView(airCard)\n","        val airCard = card(); airTable = newTableHost(); airCard.addView(airTable); content.addView(airCard)\n","air host")
rep("        val analysisCard = card(); analysisCard.addView(multiModel)\n","        val analysisCard = card(); analysisCard.addView(multiModel)\n        modelTable = newTableHost(); analysisCard.addView(modelTable)\n","model host")
anchor="    private fun roundedBackground(color: Int, radius: Int, stroke: Int = 0): android.graphics.drawable.GradientDrawable =\n"
helper=r'''    private fun newTableHost(): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        layoutDirection = View.LAYOUT_DIRECTION_RTL
        setPadding(0, dp(5), 0, dp(5))
    }

    /** Responsive Persian table: compact rows on narrow phones, no horizontal scrolling. */
    private fun renderTextTable(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }
        if (lines.isEmpty()) {
            host.addView(TextView(this).apply {
                text = "اطلاعاتی برای نمایش وجود ندارد."
                textSize = 12f; gravity = Gravity.CENTER; setTextColor(0xFF718995.toInt())
                setPadding(dp(8), dp(12), dp(8), dp(12))
            })
            return
        }
        val pipeRows = lines.map { it.split("|").map { cell -> cell.trim() } }
        val structured = pipeRows.size > 1 && pipeRows.first().size > 2
        val headers = if (structured) pipeRows.first() else listOf("شاخص", "جزئیات")
        val rows = if (structured) pipeRows.drop(1) else lines.mapIndexed { index, line ->
            val cut = line.indexOf(": ")
            if (cut in 1 until line.lastIndex) listOf(line.substring(0, cut), line.substring(cut + 2))
            else listOf((index + 1).toString(), line)
        }
        if (structured && headers.size > 2) {
            rows.forEachIndexed { rowIndex, raw ->
                val values = headers.indices.map { raw.getOrElse(it) { "—" }.ifBlank { "—" } }
                val record = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    layoutDirection = View.LAYOUT_DIRECTION_RTL
                    setPadding(dp(11), dp(9), dp(11), dp(9))
                    background = android.graphics.drawable.GradientDrawable().apply {
                        setColor(if (rowIndex % 2 == 0) 0xFFF0F5F8.toInt() else -1)
                        cornerRadius = dp(11).toFloat()
                        setStroke(dp(1), 0xFFDCE7EC.toInt())
                    }
                }
                record.addView(TextView(this).apply {
                    text = values.firstOrNull() ?: ("ردیف " + (rowIndex + 1))
                    textSize = 13f; setTextColor(0xFF176A83.toInt())
                    setTypeface(typeface, android.graphics.Typeface.BOLD)
                    gravity = Gravity.START
                    setPadding(dp(2), dp(1), dp(2), dp(6))
                }, LinearLayout.LayoutParams(-1, -2))
                for (i in 1 until headers.size) {
                    val pair = LinearLayout(this).apply {
                        orientation = LinearLayout.HORIZONTAL
                        gravity = Gravity.CENTER_VERTICAL
                        layoutDirection = View.LAYOUT_DIRECTION_RTL
                        setPadding(dp(2), dp(3), dp(2), dp(3))
                    }
                    pair.addView(TextView(this).apply {
                        text = headers[i]; textSize = 10f
                        setTextColor(0xFF718995.toInt()); gravity = Gravity.START
                    }, LinearLayout.LayoutParams(0, -2, 0.42f))
                    pair.addView(TextView(this).apply {
                        text = values[i]; textSize = 12f
                        setTextColor(0xFF244354.toInt())
                        setTypeface(typeface, android.graphics.Typeface.BOLD)
                        gravity = Gravity.END
                    }, LinearLayout.LayoutParams(0, -2, 0.58f))
                    record.addView(pair, LinearLayout.LayoutParams(-1, -2))
                }
                host.addView(record, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
            }
            return
        }
        val table = TableLayout(this).apply {
            layoutDirection = View.LAYOUT_DIRECTION_RTL
            isStretchAllColumns = true
            setColumnStretchable(0, true)
            setColumnStretchable(1, true)
        }
        fun addRow(values: List<String>, header: Boolean, index: Int) {
            val tr = TableRow(this).apply { layoutDirection = View.LAYOUT_DIRECTION_RTL }
            for (column in 0..1) {
                val cell = TextView(this).apply {
                    text = values.getOrElse(column) { "—" }.ifBlank { "—" }
                    gravity = Gravity.CENTER_VERTICAL or (if (column == 0) Gravity.START else Gravity.END)
                    textSize = if (header) 11f else 12f
                    setTextColor(if (header) -1 else 0xFF244354.toInt())
                    if (header || column == 0) setTypeface(typeface, android.graphics.Typeface.BOLD)
                    minWidth = 0
                    setPadding(dp(9), dp(10), dp(9), dp(10))
                    background = android.graphics.drawable.GradientDrawable().apply {
                        setColor(if (header) 0xFF176A83.toInt() else if (index % 2 == 0) 0xFFF0F5F8.toInt() else -1)
                        cornerRadius = dp(7).toFloat()
                        setStroke(dp(1), if (header) 0xFF176A83.toInt() else 0xFFDCE7EC.toInt())
                    }
                }
                tr.addView(cell, TableRow.LayoutParams(0, -2, 1f).apply {
                    setMargins(dp(2), dp(2), dp(2), dp(2))
                })
            }
            table.addView(tr, TableLayout.LayoutParams(-1, -2))
        }
        addRow(headers.take(2), true, 0)
        rows.forEachIndexed { i, row -> addRow(row, false, i) }
        host.addView(table, LinearLayout.LayoutParams(-1, -2))
    }



'''
rep(anchor,helper+anchor,"table helper")
rep('                    hourlyReports = hourlyByDate.mapValues','                    renderTextTable(currentTable, detailsText)\n                    hourlyReports = hourlyByDate.mapValues',"current table render")
rep('                    hourly.text = hourText.ifBlank { "اطلاعات ساعتی در دسترس نیست" }','                    hourly.text = hourText.ifBlank { "اطلاعات ساعتی در دسترس نیست" }\n                    renderTextTable(hourlyTable, hourText)',"hourly table render")
rep('                    daily.text = dayText.ifBlank { "اطلاعات روزانه در دسترس نیست" }','                    daily.text = dayText.ifBlank { "اطلاعات روزانه در دسترس نیست" }\n                    renderTextTable(dailyTable, dayText)',"daily table render")
rep('                    air.text = airText','                    air.text = airText\n                    renderTextTable(airTable, airText)',"air table render")
rep("                        multiModel.text = summary\n","                        multiModel.text = summary\n                        renderTextTable(modelTable, summary)\n","model table render")
rep("        val hours = hourlyReports[selectedForecastDate].orEmpty()\n","        renderTextTable(selectedTable, selectedDayAnalysis.text.toString())\n        val hours = hourlyReports[selectedForecastDate].orEmpty()\n","selected day table")
rep("        }\n    }\n\n    private fun fetchAgriculturalYearRainfall","        }\n        renderTextTable(selectedHourlyTable, selectedDayHourly.text.toString())\n    }\n\n    private fun fetchAgriculturalYearRainfall","selected hourly table")
p.write_text(s,encoding="utf-8")
print("Applied HavaPeyma 1.4.4 responsive phone tables.")

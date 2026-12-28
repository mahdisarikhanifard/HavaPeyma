import os
from pathlib import Path
root=Path(os.environ["PROJECT_DIR"])
main=root/"app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle=root/"app/build.gradle.kts"
g=gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.7"' not in g or "versionCode = 23" not in g: raise SystemExit("Expected exact 1.4.7 base")
g=g.replace("versionCode = 23","versionCode = 24",1).replace('versionName = "1.4.7"','versionName = "1.4.8"',1)
gradle.write_text(g,encoding="utf-8")
s=main.read_text(encoding="utf-8")
s=s.replace("import android.icu.util.Calendar","import android.icu.util.Calendar\nimport android.icu.text.SimpleDateFormat as IcuSimpleDateFormat\nimport android.icu.util.ULocale",1)
s=s.replace("    private lateinit var cityTitle: TextView","    private lateinit var cityTitle: TextView\n    private lateinit var currentDate: TextView",1)
old='''        header.addView(cityTitle)
        header.addView(TextView(this).apply { text = "پایش وضعیت هوا، پیش‌بینی و کیفیت جو"; textSize = 12f; gravity = Gravity.CENTER; setTextColor(0xFFD9EEF3.toInt()) })'''
new='''        header.addView(cityTitle)
        currentDate = TextView(this).apply { textSize = 13f; gravity = Gravity.CENTER; setTextColor(0xFFE2F6F7.toInt()); setPadding(0, dp(2), 0, dp(5)); text = todayPersianDate() }
        header.addView(currentDate)
        header.addView(TextView(this).apply { text = "پایش وضعیت هوا، پیش‌بینی و کیفیت جو"; textSize = 12f; gravity = Gravity.CENTER; setTextColor(0xFFD9EEF3.toInt()) })'''
if old not in s: raise SystemExit("Header anchor missing")
s=s.replace(old,new,1)
a=s.index("    /** Compact hourly rows:")
b=s.index("    /** Compact daily rows;",a)
hour='''    /** Visual hourly forecast cards with a prominent weather pictogram. */
    private fun renderHourlyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val lines=source.lines().map{it.trim()}.filter{it.isNotBlank()}
        val timeRegex=Regex("""\\b([0-2]?\\d:[0-5]\\d)\\b""")
        val tempRegex=Regex("""(-?\\d+(?:\\.\\d+)?)\s*°C?""")
        val iconRegex=Regex("""^[☀🌤🌥☁🌧⛅❄🌙🌦🌩🌨🌫]+️?""")
        lines.filterNot{it.startsWith("ساعت |",ignoreCase=true)}.forEachIndexed{index,line->
            val tm=timeRegex.find(line); val time=tm?.groupValues?.get(1)?:"ساعت ${index+1}"
            val rest=if(tm!=null) line.substring(tm.range.last+1).trim() else line
            val tempMatch=tempRegex.find(rest); val temp=tempMatch?.value?:"—"
            val icon=iconRegex.find(line)?.value?.takeIf{it.isNotBlank()}?:"🌤️"
            val details=(if(tempMatch!=null)rest.removeRange(tempMatch.range) else rest).trim().replace(iconRegex,"").trim()
            val row=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL;layoutDirection=View.LAYOUT_DIRECTION_RTL;gravity=Gravity.CENTER_VERTICAL;setPadding(dp(9),dp(6),dp(9),dp(6));background=roundedBackground(if(index%2==0)0xFFEAF3F7.toInt() else -1,12,0xFFDCE7EC.toInt())}
            row.addView(TextView(this).apply{text=icon;textSize=27f;gravity=Gravity.CENTER},LinearLayout.LayoutParams(dp(42),dp(42)))
            val info=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;gravity=Gravity.CENTER_VERTICAL}
            info.addView(TextView(this).apply{text="$time    $temp";textSize=13f;setTextColor(0xFF183D59.toInt());setTypeface(typeface,android.graphics.Typeface.BOLD)})
            info.addView(TextView(this).apply{text=details;textSize=10f;setTextColor(0xFF456477.toInt());maxLines=2})
            row.addView(info,LinearLayout.LayoutParams(0,-2,1f));host.addView(row,LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=dp(4)})
        }
        if(lines.isEmpty())host.addView(TextView(this).apply{text="اطلاعات ساعتی در دسترس نیست";textSize=11f;gravity=Gravity.CENTER;setTextColor(0xFF718995.toInt())})
    }

'''
s=s[:a]+hour+s[b:]
a=s.index("    /** Compact daily rows;")
b=s.index("\n    private fun ",a+10)
daily='''    /** Visual daily forecast cards: pictogram, date, high/low and precipitation. */
    private fun renderDailyForecast(host: LinearLayout, source: String) {
        host.removeAllViews()
        val dateRegex=Regex("""\\b\\d{4}-\\d{2}-\\d{2}\\b""")
        val iconRegex=Regex("""^[☀🌤🌥☁🌧⛅❄🌙🌦🌩🌨🌫]+️?""")
        val lines=source.lines().map{it.trim()}.filter{it.isNotBlank()}
        lines.forEachIndexed{index,line->
            val date=dateRegex.find(line)?.value?:"روز ${index+1}"
            val icon=iconRegex.find(line)?.value?.takeIf{it.isNotBlank()}?:"🌤️"
            val summary=line.replace(dateRegex,"").replace(iconRegex,"").trim()
            val row=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL;layoutDirection=View.LAYOUT_DIRECTION_RTL;gravity=Gravity.CENTER_VERTICAL;setPadding(dp(10),dp(8),dp(10),dp(8));background=roundedBackground(if(index%2==0)0xFFEAF3F7.toInt() else -1,13,0xFFDCE7EC.toInt())}
            row.addView(TextView(this).apply{text=icon;textSize=34f;gravity=Gravity.CENTER},LinearLayout.LayoutParams(dp(52),dp(52)))
            val info=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;gravity=Gravity.CENTER_VERTICAL}
            info.addView(TextView(this).apply{text=persianDateLabel(date);textSize=12f;setTextColor(0xFF176A83.toInt());setTypeface(typeface,android.graphics.Typeface.BOLD)})
            info.addView(TextView(this).apply{text=summary;textSize=11f;setTextColor(0xFF35566A.toInt());maxLines=3})
            row.addView(info,LinearLayout.LayoutParams(0,-2,1f));host.addView(row,LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=dp(5)})
        }
        if(lines.isEmpty())host.addView(TextView(this).apply{text="اطلاعات روزانه در دسترس نیست";textSize=11f;gravity=Gravity.CENTER;setTextColor(0xFF718995.toInt())})
    }

    private fun todayPersianDate(): String = runCatching {
        IcuSimpleDateFormat("EEEE، d MMMM yyyy",ULocale("fa_IR@calendar=persian")).format(java.util.Date())
    }.getOrDefault("امروز")

    private fun persianDateLabel(isoDate:String):String=runCatching {
        val date=java.time.LocalDate.parse(isoDate)
        IcuSimpleDateFormat("EEEE، d MMMM",ULocale("fa_IR@calendar=persian")).format(java.util.Date.from(date.atStartOfDay(java.time.ZoneId.systemDefault()).toInstant()))
    }.getOrDefault(isoDate)
'''
s=s[:a]+daily+s[b:]
s=s.replace("                    cityTitle.text = city","                    cityTitle.text = city\n                    currentDate.text = todayPersianDate()",1)
main.write_text(s,encoding="utf-8")
print("Applied HavaPeyma 1.4.8 Persian date and visual forecast.")


# Remove duplicate daily renderer declarations safely.
# The Kotlin source may omit an explicit ": Unit" return type.
import re

def daily_renderer_spans(source):
    signature = re.compile(
        r"(?m)^    private fun renderDailyForecast\\(host: LinearLayout, source: String\\)(?:\\s*:\\s*Unit)?\\s*\\{"
    )
    spans = []
    for match in signature.finditer(source):
        opening = source.find("{", match.start(), match.end())
        depth, i, state, quote = 0, opening, "code", ""
        while i < len(source):
            ch = source[i]
            nxt = source[i + 1] if i + 1 < len(source) else ""
            if state == "line":
                if ch == "\\n": state = "code"
            elif state == "block":
                if ch == "*" and nxt == "/":
                    state = "code"
                    i += 1
            elif state == "string":
                if ch == "\\\\": i += 1
                elif ch == quote: state = "code"
            elif state == "triple":
                if source.startswith('"""', i):
                    state = "code"
                    i += 2
            else:
                if ch == "/" and nxt == "/":
                    state = "line"
                    i += 1
                elif ch == "/" and nxt == "*":
                    state = "block"
                    i += 1
                elif ch == '"' and source.startswith('"""', i):
                    state = "triple"
                    i += 2
                elif ch in ('"', "'"):
                    state, quote = "string", ch
                elif ch == "{": depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        spans.append((match.start(), i + 1))
                        break
            i += 1
        else:
            raise SystemExit("Unclosed renderDailyForecast body")
    return spans

source = main.read_text(encoding="utf-8")
spans = daily_renderer_spans(source)
while len(spans) > 1:
    # Delete only the complete earlier function; preserve all intervening code.
    start, end = spans[-2]
    source = source[:start] + source[end:]
    spans = daily_renderer_spans(source)
if len(spans) != 1:
    raise SystemExit(f"Expected one daily renderer, found {len(spans)}")
main.write_text(source, encoding="utf-8")
print("Validated exactly one renderDailyForecast declaration.")

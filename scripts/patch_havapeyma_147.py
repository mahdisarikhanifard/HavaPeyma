import os
from pathlib import Path

root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle = root / "app/build.gradle.kts"

g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.6"' not in g or "versionCode = 22" not in g:
    raise SystemExit("Expected exact HavaPeyma 1.4.6 base")
g = g.replace("versionCode = 22", "versionCode = 23", 1)
g = g.replace('versionName = "1.4.6"', 'versionName = "1.4.7"', 1)
gradle.write_text(g, encoding="utf-8")

s = main.read_text(encoding="utf-8")
old = 'runOnUiThread { mainWeather.textSize = 18f; mainWeather.text = "دریافت اطلاعات ممکن نشد"; details.textSize = 12f; details.text = "اتصال اینترنت را بررسی کنید و دوباره تلاش کنید.\\n${e.message ?: "خطای شبکه"}" }'
new = 'runOnUiThread { mainWeather.textSize = 22f; mainWeather.text = "اطلاعات هوا در دسترس نیست"; details.textSize = 12f; details.text = "ارتباط با سرویس هواشناسی برقرار نشد.\\nاینترنت را بررسی کنید و «تازه‌سازی» را بزنید." }'
if old not in s:
    raise SystemExit("Expected 1.4.6 weather error block was not found")
s = s.replace(old, new, 1)

old = '                    } catch (e: Exception) { failures.add("$label: ${e.message ?: "ناموفق"}") }'
new = '                    } catch (_: Exception) { failures.add("$label: پاسخ دریافت نشد") }'
if old not in s:
    raise SystemExit("Expected multi-model failure handler was not found")
s = s.replace(old, new, 1)

old = '                        multiModel.text = "تحلیل هواشناسی دریافت نشد.\\n${e.message ?: "خطای نامشخص"}\\nاتصال اینترنت را بررسی و دوباره تلاش کنید."'
new = '                        multiModel.text = "تحلیل چندمدلی در دسترس نیست.\\nاتصال اینترنت را بررسی کنید و دکمهٔ «تحلیل دوباره» را بزنید."'
if old not in s:
    raise SystemExit("Expected multi-model error message was not found")
s = s.replace(old, new, 1)

main.write_text(s, encoding="utf-8")
print("Applied HavaPeyma 1.4.7: localized compact network-failure states; raw DNS/exception text is no longer shown.")

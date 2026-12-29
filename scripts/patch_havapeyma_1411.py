import os
from pathlib import Path

root = Path(os.environ["PROJECT_DIR"])
main = root / "app/src/main/java/com/example/havapeyma/MainActivity.kt"
gradle = root / "app/build.gradle.kts"

g = gradle.read_text(encoding="utf-8")
if 'versionName = "1.4.10"' not in g or "versionCode = 26" not in g:
    raise SystemExit("Expected exact HavaPeyma 1.4.10 base")
g = g.replace("versionCode = 26", "versionCode = 27", 1)
g = g.replace('versionName = "1.4.10"', 'versionName = "1.4.11"', 1)
gradle.write_text(g, encoding="utf-8")

s = main.read_text(encoding="utf-8")
signature = "    private fun renderDailyForecast("
start = s.find(signature)
if start < 0:
    raise SystemExit("renderDailyForecast not found")
end = s.find("\n    private fun ", start + len(signature))
if end < 0:
    end = len(s)
fn = s[start:end]
old = '        val lines = source.lines().map { it.trim() }.filter { it.isNotBlank() }'
new = '''        // Sunrise/sunset are continuation details for today's forecast, not a separate forecast day.
        val lines = mutableListOf<String>()
        source.lines().map { it.trim() }.filter { it.isNotBlank() }.forEach { line ->
            if (line.startsWith("طلوع ") && lines.isNotEmpty()) {
                lines[lines.lastIndex] = lines.last() + "   " + line
            } else {
                lines.add(line)
            }
        }'''
if old not in fn:
    raise SystemExit("Daily forecast line parser anchor not found")
fn = fn.replace(old, new, 1)
s = s[:start] + fn + s[end:]
main.write_text(s, encoding="utf-8")
print("HavaPeyma 1.4.11: merged sunrise/sunset continuation into today's forecast card; no standalone 'طلوع' row.")

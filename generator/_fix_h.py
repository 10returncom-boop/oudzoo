import io
p = "build.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace("<th style=\"text-align:left;padding:8px;border-bottom:1px solid var(--line)\">原始檔案</th>",
              "<th style=\"text-align:left;padding:8px;border-bottom:1px solid var(--line)\">原始檔案頁面</th>")
s = s.replace('VER = "20261221B"', 'VER = "20261221C"')
io.open(p, "w", encoding="utf-8").write(s)
print("20261221C" in s)

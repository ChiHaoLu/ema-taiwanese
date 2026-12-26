#!/usr/bin/env python3
"""lyrics.txt + template.html → index.html（音檔內嵌，單一檔案即可離線使用）
缺少的發音會向意傳科技的台語語音合成取得，存進 audio/ 之後就不再重抓。
audio/word/ 內的 moe-*.mp3 是教育部辭典的真人錄音，有的話優先使用。"""
import base64, hashlib, json, pathlib, re, shutil, subprocess, unicodedata, urllib.parse

ROOT = pathlib.Path(__file__).parent
TTS = "https://hapsing.ithuan.tw/bangtsam?taibun="

def spoken(t):
    t = re.sub(r"\(([^)]*)\)(?=\w)", r"\1-", t)      # (khuà)sim → khuà-sim
    t = re.sub(r"[^\w\s,\-\u0300-\u036f]", "", t)      # 去掉 ↘️ 之類的旋律記號
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", t)).strip()

def louder(data):
    """合成音比真人錄音小約 15 dB，拉到相近音量。沒有 ffmpeg 就保留原音量。"""
    if not shutil.which("ffmpeg"):
        return data
    ff = ["ffmpeg", "-hide_banner", "-i", "pipe:0"]
    log = subprocess.run(ff + ["-af", "volumedetect", "-f", "null", "-"], input=data, capture_output=True).stderr.decode()
    gain = -16 - float(re.search(r"mean_volume: (-?[\d.]+)", log)[1])
    return subprocess.run(ff + ["-af", f"volume={gain:.1f}dB,alimiter=limit=0.9:level=false", "-b:a", "48k", "-f", "mp3", "pipe:1"],
                          input=data, capture_output=True, check=True).stdout

def clip(kind, text):
    text = spoken(text)
    key = hashlib.sha1(text.encode()).hexdigest()[:10]
    moe = ROOT / "audio" / kind / f"moe-{key}.mp3"
    if moe.exists():
        return moe, "moe"
    f = ROOT / "audio" / kind / f"{key}.mp3"
    if not f.exists():
        data = subprocess.run(["curl", "-sfL", "-m", "60", "--retry", "2", TTS + urllib.parse.quote(text)],
                              capture_output=True).stdout
        if not (data[:3] == b"ID3" or data[:1] == b"\xff"):
            raise SystemExit(f"語音合成失敗：{text}")
        f.write_bytes(louder(data))
        print("取得", text)
    return f, "tts"

def main():
    clips, sections = {}, []
    def add(kind, text):
        f, src = clip(kind, text)
        cid = f"{kind[0]}-{f.stem}"
        clips[cid] = base64.b64encode(f.read_bytes()).decode()
        return {"id": cid, "src": src}
    rows = [l.rstrip() for l in (ROOT / "lyrics.txt").read_text().splitlines() if not l.startswith("#")]
    pending = None
    for l in rows:
        if m := re.fullmatch(r"\[(.+)\]", l):
            sections.append({"name": m[1], "stanzas": [[]]})
        elif not l:
            if sections and sections[-1]["stanzas"][-1]:
                sections[-1]["stanzas"].append([])
        elif pending is None:
            pending = l
        else:
            parts = []
            for p in re.split(r"(\{[^}]+\})", pending):
                if p.startswith("{"):
                    w = p[1:-1].split("|")
                    parts.append({"t": w[0], "r": w[1], "q": w[2] if len(w) > 2 else w[0], **add("word", w[1])})
                elif p:
                    parts.append(p)
            sections[-1]["stanzas"][-1].append({"zh": parts, "r": l.replace("\ufe0f", "\ufe0e"), **add("line", l)})
            pending = None
    for s in sections:
        s["stanzas"] = [x for x in s["stanzas"] if x]
    font = "\n".join(
        f"@font-face{{font-family:Tailo;font-weight:{w};src:url(data:font/woff2;base64,"
        f"{base64.b64encode((ROOT / f'font/noto-tailo-{w}.woff2').read_bytes()).decode()})}}" for w in (400, 600))
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (ROOT / "template.html").read_text().replace("/*FONT*/", font).replace("/*SONG*/null", dump(sections)).replace("/*CLIPS*/null", dump(clips))
    (ROOT / "index.html").write_text(html)
    print(f"index.html {len(html)//1024} KB，{len(clips)} 段發音")

if __name__ == "__main__":
    main()

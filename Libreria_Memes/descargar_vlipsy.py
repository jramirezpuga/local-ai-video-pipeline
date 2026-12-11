import os, re, html, urllib.request, subprocess

urls = [
    "https://vlipsy.com/clips/hQOOp7nb",
    "https://vlipsy.com/clips/bbcT7Pmy",
    "https://vlipsy.com/clips/WqOnIZUB",
    "https://vlipsy.com/clips/LcqaqDJ6",
    "https://vlipsy.com/clips/1Kplqxs6",
    "https://vlipsy.com/clips/gyck95iN",
    "https://vlipsy.com/clips/vlwRevXG",
    "https://vlipsy.com/clips/7e06Pj2f",
    "https://vlipsy.com/clips/9K8CxpwL",
    "https://vlipsy.com/clips/fbjBIzWh",
    "https://vlipsy.com/clips/mJWb9AZ6",
    "https://vlipsy.com/clips/63pdsUAv",
    "https://vlipsy.com/clips/lUWSbabq",
]

headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

for url in urls:
    clip_id = url.rstrip("/").split("/")[-1]
    try:
        req = urllib.request.Request(url, headers=headers)
        page = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")

        m_title = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', page)
        m_video = re.search(r'<meta[^>]+(?:property|name)=["\']og:video(?::url|:secure_url)?["\'][^>]+content=["\']([^"\']+\.mp4[^"\']*)["\']', page)
        if not m_video:
            m_video = re.search(r'https://[^\s"\'<>]+\.mp4', page)

        raw_title = html.unescape(m_title.group(1)) if m_title else clip_id
        raw_title = re.sub(r'\s*[-|]\s*Vlipsy.*$', '', raw_title, flags=re.I).strip()
        slug = re.sub(r'[^a-zA-Z0-9_-]+', '_', raw_title).strip('_').lower()[:45] or clip_id
        out_name = f"meme_{slug}_{clip_id}.mp4"

        if m_video:
            vid_url = html.unescape(m_video.group(1) if m_video.lastindex else m_video.group(0))
            v_req = urllib.request.Request(vid_url, headers=headers)
            with urllib.request.urlopen(v_req, timeout=20) as resp, open(out_name, "wb") as f:
                f.write(resp.read())
            print(f"✓ Descargado: {out_name}")
        else:
            subprocess.run(["yt-dlp", "-f", "mp4", "-o", out_name, url], check=True)
            print(f"✓ Descargado (yt-dlp): {out_name}")
    except Exception as e:
        print(f"✗ Error con {url}: {e}")

"""下载B站视频音频并转录"""
import requests, json, os, subprocess, sys

h = {'User-Agent':'Mozilla/5.0','Referer':'https://www.bilibili.com/'}

def get_cids(bvid):
    r = requests.get(f'https://api.bilibili.com/x/web-interface/view?bvid={bvid}', headers=h, timeout=10)
    data = r.json()['data']
    pages = data.get('pages', [])
    if pages:
        return data['title'], [(p['cid'], p['part']) for p in pages]
    return data['title'], [(data['cid'], '')]

def get_audio_url(bvid, cid):
    r = requests.get(f'https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&qn=16', headers=h, timeout=10)
    d = r.json()['data']
    return d['durl'][0]['url']

def download_file(url, path):
    print(f"  下载中...")
    r = requests.get(url, headers=h, timeout=300, stream=True)
    total = int(r.headers.get('content-length', 0))
    downloaded = 0
    with open(path, 'wb') as f:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = downloaded * 100 // total
                    print(f"\r  进度: {pct}% ({downloaded//1024//1024}MB/{total//1024//1024}MB)", end='')
    print()
    return path

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python bili_download_audio.py {BV号} [集数]")
        sys.exit(1)
    bvid = sys.argv[1]
    pidx = int(sys.argv[2]) - 1 if len(sys.argv) > 2 else 0

    title, cids = get_cids(bvid)
    cid, part = cids[pidx]

    print(f"📹 {title} - P{pidx+1}: {part}")
    print(f"📥 获取音频地址...")
    audio_url = get_audio_url(bvid, cid)

    outdir = os.path.join(os.getcwd(), 'bili_temp')
    os.makedirs(outdir, exist_ok=True)
    video_path = os.path.join(outdir, f'{bvid}_P{pidx+1}.mp4')

    download_file(audio_url, video_path)
    print(f"✅ 下载完成: {video_path}")
    print(f"   文件大小: {os.path.getsize(video_path)//1024//1024}MB")
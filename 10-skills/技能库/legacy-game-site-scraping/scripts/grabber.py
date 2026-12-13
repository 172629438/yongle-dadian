# -*- coding: utf-8 -*-
"""
老页游站资源抓取器 —— oldswf / 17yy / 7k7k 三站统一入口

用法:
    python grabber.py oldswf  --id 83070  [--out DIR]
    python grabber.py 17yy    --id 33650 [--out DIR]
    python grabber.py 7k7k    --id 100000 [--out DIR]
    python grabber.py smoke               # 三站各抓一个做冒烟验证

三站机制的差异（都是实测出来的，别互换）：
  ┌────────┬──────────────────────────┬───────────────────────┬─────────────┐
  │ 站     │ 地址怎么来                │ 防盗链                 │ 额外门槛     │
  ├────────┼──────────────────────────┼───────────────────────┼─────────────┤
  │ oldswf │ 页面 loadSwf("...")       │ **绝不能带 Referer**   │ 令牌+cookie  │
  │ 17yy   │ API vip_ajax.php          │ **必须带 Referer**     │ VIP 账号闸门 │
  │ 7k7k   │ 页面 gameInfo.gamePath    │ **必须带 Referer**     │ 无           │
  └────────┴──────────────────────────┴───────────────────────┴─────────────┘

关键坑：
  * oldswf 不带 cookie 时，服务端会**静默返回一个错的 13,116,555 字节文件**
    （美少女成长计划），HTTP 却仍是 200。所以下载后必须验身份，不能只看状态码。
  * oldswf 连续请求会 429，必须退避重试。
  * 17yy 的 URL 有两种形态，都要试：
      http://{server}/{classes}/{date}/{game_path}
      http://{server}/{classes}/{game_path}
  * 17yy / 7k7k 的 Referer 必须是**对应游戏自己的页面**，不是站点首页。
"""
import argparse
import json
import os
import re
import sys
import time
import zlib

from curl_cffi import requests as creq

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 公共

LOADSWF_RE = re.compile(r"""loadSwf\(\s*['"]([^'"]+)['"]\s*\)""")
GAMEINFO_RE = re.compile(r'var\s+gameInfo\s*=\s*(\{.*?\})\s*;', re.S)

# oldswf 的"错文件"回退体量
OLDswf_TRAP_LEN = 13116555


def S():
    return creq.Session(impersonate='chrome124')


def verify_swf(path):
    """结构级校验：解压 + 走完标签流到 End tag。"""
    d = open(path, 'rb').read()
    if d[:3] not in (b'CWS', b'FWS', b'ZWS'):
        return 'BAD magic %r' % (d[:3],)
    body = zlib.decompress(d[8:]) if d[:3] == b'CWS' else d[8:]
    bits = ''.join(f'{x:08b}' for x in body[:16])
    n = int(bits[:5], 2)
    i = (5 + 4 * n + 7) // 8 + 4
    tags = 0
    while i + 2 <= len(body):
        sh = body[i] | (body[i + 1] << 8)
        code = sh >> 6
        ln = sh & 0x3f
        if ln == 0x3f:
            if i + 6 > len(body):
                break
            length = int.from_bytes(body[i + 2:i + 6], 'little')
            hl = 6
        else:
            if i + 2 + ln > len(body):
                break
            length = ln
            hl = 2
        i += hl + length
        tags += 1
        if code == 0:
            return 'OK %s v%d file=%d raw=%d tags=%d EndTag=True' % (
                d[:3].decode(), d[3], len(d), len(body), tags)
    return 'INCOMPLETE raw=%d tags=%d' % (len(body), tags)


def save_bin(sess, url, headers, dest, timeout=600, tries=4, wait=3.0):
    """下载 + 重试。必须复用带 cookie 的 session（oldswf 丢 cookie 会给错文件）。"""
    for k in range(tries):
        try:
            r = sess.get(url, headers=headers, timeout=timeout)
        except Exception as e:
            print('    try%d %s: %s' % (k + 1, type(e).__name__, str(e)[:70]))
            time.sleep(wait * (k + 1))
            continue
        if r.status_code == 429:
            print('    429 退避 %.0fs' % (wait * (2 ** k)))
            time.sleep(wait * (2 ** k))
            continue
        if r.status_code != 200:
            print('    try%d HTTP %s' % (k + 1, r.status_code))
            time.sleep(wait * (k + 1))
            continue
        with open(dest, 'wb') as f:
            f.write(r.content)
        return len(r.content)
    return 0


# ---------------------------------------------------------------- oldswf

def oldswf_fetch_token():
    """零浏览器取令牌：随机查询串 + Sec-Fetch-Site: same-origin → 个性化版 dyn_patch.js。

    实测判据（2026-09-18）：
      200 / 99,258 B 含令牌   ← ?0.<随机> + Sec-Fetch-Site: same-origin
      404（站点自有 1,818B 页）← 有查询串但缺 Sec-Fetch-Site
      200 / 77,448 B 通用版   ← 无查询串（静默降级，不含令牌）
    """
    import random
    url = 'https://oldswf.com/js/dyn_patch.js?0.%d' % random.randint(10000000, 99999999)
    try:
        r = creq.get(url,
                     headers={'Sec-Fetch-Site': 'same-origin', 'User-Agent': UA},
                     impersonate='chrome124', timeout=60)
    except Exception as e:
        print('  取令牌失败（网络）：%s' % e)
        return None, None
    if r.status_code != 200:
        print('  取令牌失败：HTTP %s' % r.status_code)
        return None, None
    mf = re.search(rb'fromStr=[^;]*?"([A-Za-z0-9]{20,})"', r.content)
    mc = re.search(rb'cstr="([A-Za-z0-9]{20,})"', r.content)
    if not (mf and mc):
        print('  取令牌失败：响应 %d B 未含令牌（疑似静默降级到通用版）' % len(r.content))
        return None, None
    return mf.group(1).decode(), mc.group(1).decode()


def oldswf_creds(refresh=False):
    p = os.path.join(HERE, 'oldswf-token.json')
    if not refresh and os.path.exists(p):
        try:
            j = json.load(open(p, encoding='utf-8'))
            if j.get('from') and j.get('cstr'):
                return j['from'], j['cstr']
        except Exception:
            pass
    tok, cstr = oldswf_fetch_token()
    if tok:
        json.dump({'from': tok, 'cstr': cstr},
                  open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        print('  令牌已自动刷新（零浏览器）→ %s' % p)
    return tok, cstr


def oldswf(gid, out):
    tok, cstr = oldswf_creds()
    if not tok:
        print('缺少 oldswf-token.json（from / cstr），且自动取令牌失败。')
        print('手动兑底：真实浏览器打开任意 oldswf 游戏页，F12 控制台执行：')
        print("""  const s=localStorage.getItem('cachedScript');""")
        print("""  console.log(s.match(/fromStr=[^;]*?"([A-Za-z0-9]{20,})"/)[1], s.match(/cstr="([A-Za-z0-9]{20,})"/)[1]);""")
        print('然后写入 %s' % os.path.join(HERE, 'oldswf-token.json'))
        return None
    base = 'https://oldswf.com'
    s = S()
    # 1) 解析真实路径（带退避）
    path = None
    for k in range(5):
        r = s.get('%s/game/%s' % (base, gid), headers={'User-Agent': UA}, timeout=60)
        if r.status_code == 429:
            time.sleep(3 * (2 ** k))
            continue
        m = LOADSWF_RE.search(r.text)
        if m:
            path = m.group(1)
        break
    if not path:
        print('  解析不到 loadSwf 路径')
        return None
    print('  路径: %s' % path)

    # 2) 下载（三件套 + 不带 Referer + 带 cookie）
    s2 = S()
    s2.cookies.set('oldswf', cstr, domain='.oldswf.com', path='/')
    hdr = {'User-Agent': UA, 'Accept': '*/*',
           'x-requested-with': 'ShockwaveFlash/ruffle_emulator'}
    url = base + path + '?from=' + tok
    head = s2.get(url, headers=dict(hdr, **{'Range': 'bytes=0-0'}), timeout=60)
    total = None
    cr = head.headers.get('content-range') or ''
    if '/' in cr:
        try:
            total = int(cr.split('/')[-1])
        except Exception:
            pass
    if total == OLDswf_TRAP_LEN:
        print('  !! 服务端返回的是"错文件回退"（%d 字节），令牌/cookie 可能已失效' % total)
        return None
    dest = os.path.join(out, 'oldswf-%s.swf' % gid)
    n = save_bin(s2, url, hdr, dest)
    if not n:
        return None
    if n == OLDswf_TRAP_LEN:
        os.remove(dest)
        print('  !! 拿到的是"错文件回退"（%d 字节），说明令牌或 cookie 已失效。' % n)
        print('     令牌有寿命（实测几小时内会过期），需用真浏览器重新取一对。')
        return None
    info = verify_swf(dest)
    print('  下载 %d 字节 | %s' % (n, info))
    return dest if info.startswith('OK') else None


# ---------------------------------------------------------------- 17yy

def gbk(r):
    return r.content.decode('gbk', 'ignore')


def yy17_meta(gid):
    """(server, classes, date)"""
    r = S().get('http://www.17yy.com/f/play/%s.html' % gid,
                headers={'User-Agent': UA}, timeout=40)
    t = gbk(r)
    o = {}
    for k in ('server', 'classes', 'date'):
        m = re.search(r"var\s+%s\s*=\s*'([^']*)'" % k, t) or \
            re.search(r'var\s+%s\s*=\s*"([^"]*)"' % k, t)
        o[k] = m.group(1) if m else None
    return o


def yy17_api(gid):
    r = S().post('http://www.17yy.com/e/payapi/vip_ajax.php',
                 data={'action': 'getStatus', 'id': str(gid)},
                 headers={'User-Agent': UA, 'X-Requested-With': 'XMLHttpRequest',
                          'Referer': 'http://www.17yy.com/f/play/%s.html' % gid},
                 timeout=40)
    return (r.json() or {}).get('data') or {}


def yy17(gid, out):
    d = yy17_api(gid)
    gp = d.get('game_path') or ''
    if d.get('isVip'):
        print('  VIP 闸门：isVip=True deductNum=%s —— 需登录+功勋，属账号级授权，不绕。' % d.get('deductNum'))
        return None
    if not gp:
        print('  接口未下发 game_path（已下架或不存在）')
        return None
    if gp.startswith('http'):
        print('  这是外站资源：%s' % gp)
        return None
    ext = gp.rsplit('.', 1)[-1].lower()
    if ext != 'swf':
        print('  不是 SWF（%s）：%s' % (ext, gp))
        return None
    pv = yy17_meta(gid)
    srv = pv.get('server') or 'img1.17yy.com'
    cls = pv.get('classes') or 'swf'
    date = pv.get('date') or ''
    ref = 'http://www.17yy.com/f/play/%s.html' % gid
    hdr = {'User-Agent': UA, 'Referer': ref}
    for cand in ('http://%s/%s/%s/%s' % (srv, cls, date, gp),
                 'http://%s/%s/%s' % (srv, cls, gp)):
        print('  试: %s' % cand)
        dest = os.path.join(out, '17yy-%s.swf' % gid)
        n = save_bin(S(), cand, hdr, dest, tries=1, wait=1.0) if _ok(cand, hdr) else 0
        if n:
            info = verify_swf(dest)
            print('  下载 %d 字节 | %s' % (n, info))
            return dest if info.startswith('OK') else None
    return None


def _ok(url, hdr):
    try:
        r = S().get(url, headers=dict(hdr, **{'Range': 'bytes=0-63'}), timeout=40)
        return r.status_code in (200, 206) and r.content[:3] in (b'CWS', b'FWS', b'ZWS')
    except Exception:
        return False


# ---------------------------------------------------------------- 7k7k

def k7_parse(html):
    m = GAMEINFO_RE.search(html)
    if not m:
        return None
    body = m.group(1)
    o = {}
    for k in ('gameType', 'gameId', 'gameName', 'gamePath', 'outLink'):
        mm = re.search(r'%s\s*:\s*("([^"]*)"|[^,}\s]+)' % k, body)
        if mm:
            o[k] = mm.group(2) if mm.group(2) is not None else mm.group(1)
    return o


def k7(gid, out):
    page = 'https://www.7k7k.com/swf/%s.htm' % gid
    r = S().get(page, headers={'User-Agent': UA}, timeout=40)
    if r.status_code != 200:
        print('  页面 HTTP %s' % r.status_code)
        return None
    gi = k7_parse(r.text)
    if not gi:
        print('  页面无 gameInfo')
        return None
    gp = gi.get('gamePath') or ''
    name = gi.get('gameName') or ''
    print('  %s | gamePath=%s' % (name, gp))
    if not gp.lower().endswith('.swf'):
        print('  非 flash（H5 或外链），本工具只取 SWF')
        return None
    dest = os.path.join(out, '7k7k-%s-%s.swf' % (gid, re.sub(r'[^\w-]', '', name)[:18]))
    n = save_bin(S(), gp, {'User-Agent': UA, 'Referer': page}, dest)
    if not n:
        return None
    info = verify_swf(dest)
    print('  下载 %d 字节 | %s' % (n, info))
    return dest if info.startswith('OK') else None


# ---------------------------------------------------------------- CLI

SITE_FN = {'oldswf': oldswf, '17yy': yy17, '7k7k': k7}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('site', choices=['oldswf', '17yy', '7k7k', 'smoke'])
    ap.add_argument('--id')
    ap.add_argument('--out', default=os.path.join(os.path.dirname(HERE), 'out'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if a.site == 'smoke':
        for site, gid in (('oldswf', '83070'), ('17yy', '33650'), ('7k7k', '100000')):
            print('=== %s / %s ===' % (site, gid))
            SITE_FN[site](gid, a.out)
            print()
        return

    if not a.id:
        print('需要 --id')
        sys.exit(1)
    print('=== %s / %s ===' % (a.site, a.id))
    SITE_FN[a.site](a.id, a.out)


if __name__ == '__main__':
    main()

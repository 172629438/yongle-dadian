# 来源仓：DSH-company
# 原路径：40-tools/verify_write.py
# 收录日期：2026-12-10
# 收录方式：full
# 脱敏：1 类 / 2 处已替换

# -*- coding: utf-8 -*-
"""verify_write.py — 写操作结果验证器（M3 · GAP-20261028-001 / verification.write-result-unverified）

解决的问题
----------
写操作有三种失败形态，而"成功回执"对三者全都无感：
  1. 写没进去            —— 文件内容没变，但工具报「成功」「written」「exit 0」
  2. 写进去但不对        —— 内容是旧的、缺了某段、字节数不对
  3. 写进去又被覆盖      —— 内容对了一瞬，随后被异步进程（如插件 renderer）重写

本工具做两件事：
  阶段 1  换一条路径重读，逐条校验期望特征（内容对不对）
  阶段 2  settle 后再次独立重读，比对内容指纹（它待不待得住）

用法
----
    python verify_write.py --file <path>
        [--expect-contains "子串"]    # 可重复多次，全部必须命中
        [--expect-lines N]
        [--expect-bytes N]            # 字节数，等价于 len(content.encode("utf-8"))
        [--expect-sha256 HEX]         # 可给前 N 位（>=8）
        [--settle MS]                 # 复查等待毫秒，默认 800；0 = 跳过复查
        [--describe]                  # 只描述当前状态，不做判定
        [--selftest]                  # 自检：正对照 + 三类阴性 + 元检查

退出码
------
    0  通过（含阶段 2 复查）
    2  用法错误 / 文件不存在
    3  内容不符（期望未命中、行数/字节数/指纹不匹配）
    4  被覆盖（写入后内容发生变化）

字节数坑（内建，不是注释提醒）
------------------------------
字节数一律用 len(content.encode("utf-8"))，不是 len(content)。
  · len(str) 是【字符数】：Python 3 的 str 是码点序列，"中文" = 2
  · len(encode) 是【字节数】：UTF-8 下 "中文" = 6

真实案例 1：p4_backup.py 报「读取 42 字节」，文件实际 82 字节
            —— 82 字节的纯中文文件正好 42 个字符，len(str) 冒充了 len(bytes)
真实案例 2：build_confidence_stats.py 报 "SYNC_WRITTEN ... 7624 bytes"，实际 12550 字节
            —— 同一根因，同日复发

已知局限（六条，详见课程 VERIFYWRITE-001 §3.4.1）
------------------------------------------------
  1. 覆盖晚于 settle 窗口 → 仍会漏报（无限等待不现实）
  2. 抓到覆盖，但分不清"我的改动还在不在"
  3. 抖动型覆盖 A→B→A，两次采样都读到 A
  4. 写入完全未发生、但原文件恰好已符合期望 → 报 PASS（主动取舍）
  5. 期望本身写错 → 工具忠诚地验证了错误标准（任何验证器的天花板）
  6. 验证器退出后才发生的覆盖 → 无从得知
"""
import argparse
import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

DEFAULT_SETTLE_MS = 800

# 生成物登记表（方向 C 最小可用）：优先读这个文件，读不到才回落内建
REGISTRY_PATH = r"%AGENT_HOME%\ARTIFACT-REGISTRY.json"

# 回落值：与登记表同源。登记表存在时不使用本表。
DEFAULT_RISKY = [
    {"pattern": "hanako-runtime-learner\\skills\\",
     "source": "lib/skill-renderer.js 异步重写", "settle_ms": 1500},
    {"pattern": "agents\\hanako\\models.json",
     "source": "server 启动时由 provider-catalog.json 重建", "settle_ms": 1500},
    {"pattern": "TOOLS-INDEX.md",
     "source": "tools_root_scan.py + tools_index_build.py", "settle_ms": 1500},
    {"pattern": "skills\\INDEX.md",
     "source": "skill_index.py", "settle_ms": 1500},
    {"pattern": "agents\\hanako\\confidence-map.yaml",
     "source": "build_confidence_stats.py --sync", "settle_ms": 1500},
]

_risk_cache = None

EXIT_PASS = 0
EXIT_USAGE = 2
EXIT_MISMATCH = 3
EXIT_OVERWRITTEN = 4


# ---------------------------------------------------------------- 读取

def read_bytes(path):
    """独立重新打开文件，不复用任何写入句柄 / 对象 / 内存缓存。

    这是本工具的核心纪律：验证方不能和被验证方共享中间状态，
    否则验的是自己的记忆，不是磁盘。
    """
    with open(path, "rb") as fh:
        return fh.read()


def fingerprint(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(raw):
    """解码。**必须先剥 UTF-8 BOM（EF BB BF）**。

    BOM 不剥会被当成一个 `\ufeff` 字符计入：字符数 +1、内容字节数 +3，
    导致 `--expect-bytes` 必然失配。

    这是 T-A（seq_stats.py）首跑三组全挂的**同一个坑**——当时是 PowerShell
    管道传入的 stdin 带 BOM，今天是文件带 BOM。同一类错误，不同入口。
    实测：带 BOM 文件「第一行\n目标字符串\n」报字符数 11 / 字节数 29；
    剥 BOM 后应为字符数 10 / 内容字节数 26。
    """
    return raw.decode("utf-8-sig", errors="replace")


def byte_len(text):
    """字节数：必须 encode 后再 len。见文件头「字节数坑」。"""
    return len(text.encode("utf-8"))


# ---------------------------------------------------------------- 风险识别

def load_registry():
    """读生成物登记表。失败则回落内建默认值（不阻断验证）。"""
    global _risk_cache
    if _risk_cache is not None:
        return _risk_cache
    try:
        with open(REGISTRY_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
        items = data.get("artifacts") or []
        rows = []
        for it in items:
            p = it.get("pattern")
            if not p:
                continue
            rows.append({"pattern": p,
                         "source": it.get("source") or it.get("source_type") or "未标注",
                         "settle_ms": int(it.get("settle_ms") or 1500)})
        if rows:
            _risk_cache = (rows, REGISTRY_PATH)
            return _risk_cache
    except (OSError, ValueError, TypeError):
        pass
    _risk_cache = (DEFAULT_RISKY, "<内建默认>")
    return _risk_cache


def detect_risk(path):
    rows, _src = load_registry()
    low = path.replace("/", "\\").lower()
    for it in rows:
        if it["pattern"].lower() in low:
            return (it["pattern"], it["source"], it["settle_ms"])
    return None


def check_registry():
    """校验登记表自身：格式、必填字段、settle 合理区间；source_type=script 时核路径存在。"""
    if not os.path.isfile(REGISTRY_PATH):
        print("RESULT: FAIL   登记表不存在: %s" % REGISTRY_PATH)
        return EXIT_USAGE
    try:
        with open(REGISTRY_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError as e:
        print("RESULT: FAIL   登记表不是合法 JSON: %s" % e)
        return EXIT_USAGE
    items = data.get("artifacts")
    if not isinstance(items, list) or not items:
        print("RESULT: FAIL   登记表缺少 artifacts 数组或为空")
        return EXIT_USAGE

    bad = 0
    print("%-42s %-8s %-9s %s" % ("pattern", "settle", "源存在", "说明"))
    print("-" * 96)
    for it in items:
        pat = it.get("pattern", "<缺失>")
        settle = it.get("settle_ms")
        stype = it.get("source_type", "")
        src = it.get("source", "")
        problems = []
        if not it.get("pattern"):
            problems.append("缺 pattern")
        if not it.get("source"):
            problems.append("缺 source")
        if not isinstance(settle, int) or not (0 <= settle <= 10000):
            problems.append("settle_ms 非整数或越界(0-10000)")
        if not it.get("evidence"):
            problems.append("缺 evidence（没有事故背书不许进）")
        src_ok = "n/a"
        if stype == "script" and src:
            # source 可能是「脚本 参数」或「脚本A + 脚本B」；取第一个可解析的路径
            candidates = []
            for piece in src.split(" + "):
                candidates.append(piece.strip())
                candidates.append(piece.strip().split(" ")[0])
            src_ok = "NO"
            for cand in candidates:
                sp = os.path.join(r"%AGENT_HOME%",
                                  cand.replace("/", "\\"))
                if os.path.exists(sp):
                    src_ok = "YES"
                    break
            if src_ok == "NO":
                problems.append("源脚本不存在: %s" % src)
        print("%-42s %-8s %-9s %s"
              % (pat[:42], str(settle), src_ok, "OK" if not problems else "; ".join(problems)))
        if problems:
            bad += 1
    print("-" * 96)
    if bad:
        print("RESULT: FAIL   %d 条有问题" % bad)
        return EXIT_MISMATCH
    print("RESULT: PASS   %d 条全部合法" % len(items))
    return EXIT_PASS


# ---------------------------------------------------------------- 校验

def check_expectations(text, raw, args):
    """返回 list of (label, expected, actual, hit_bool)

    raw 用于字节数判据：**文件在磁盘上的真实字节数 = len(raw)**，
    这才是 `ls` / `Get-Item` 看到的数字。
    带 BOM 时 len(raw) = 内容字节数 + 3；无 BOM 时两者相等。
    """
    rows = []
    for sub in (args.expect_contains or []):
        rows.append(("contains", sub, ("命中" if sub in text else "未命中"), sub in text))

    if args.expect_lines is not None:
        n = text.count("\n") + (0 if text.endswith("\n") or text == "" else 1)
        if text == "":
            n = 0
        rows.append(("lines", args.expect_lines, n, n == args.expect_lines))

    if args.expect_bytes is not None:
        b = len(raw)
        rows.append(("bytes", args.expect_bytes, b, b == args.expect_bytes))

    if args.expect_sha256:
        h = fingerprint(text.encode("utf-8"))
        want = args.expect_sha256.lower()
        rows.append(("sha256", want, h, h.startswith(want)))

    return rows


def describe(path):
    raw = read_bytes(path)
    text = decode(raw)
    st = os.stat(path)
    lines = 0 if text == "" else text.count("\n") + (0 if text.endswith("\n") else 1)
    print("文件: %s" % path)
    print("  存在: YES   字符数: %d   文件字节数: %d   内容字节数(剥BOM): %d   行数: %d"
          % (len(text), len(raw), byte_len(text), lines))
    print("  指纹: %s" % fingerprint(raw))
    print("  mtime: %s" % time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)))
    risk = detect_risk(path)
    if risk:
        print("  [!] 该路径属生成物：覆盖源 = %s（建议 settle %dms）" % (risk[1], risk[2]))
    return EXIT_PASS


def verify(args):
    path = args.file

    if not os.path.isfile(path):
        print("文件: %s" % path)
        print("  存在: NO")
        print("RESULT: FAIL(内容缺失)   文件不存在")
        return EXIT_MISMATCH

    # settle 决议：显式参数优先 > 风险清单建议 > 默认
    settle = args.settle
    risk = detect_risk(path)
    if settle is None:
        settle = risk[2] if risk else DEFAULT_SETTLE_MS
        if risk:
            print("[!] 该路径属生成物：覆盖源 = %s → settle 自动提到 %dms"
                  % (risk[1], settle))
            print("    提示：手改生成物可能被覆盖，先确认是否应改生成器")

    # ---------- 阶段 1：立即读，校验期望 ----------
    raw1 = read_bytes(path)
    text1 = decode(raw1)
    print("文件: %s" % path)
    print("  存在: YES   字符数: %d   文件字节数: %d   内容字节数(剥BOM): %d"
          % (len(text1), len(raw1), byte_len(text1)))

    rows = check_expectations(text1, raw1, args)
    if rows:
        print("期望:")
        for label, want, got, hit in rows:
            print("  %-10s %-24s %-24s %s"
                  % (label, str(want)[:24], str(got)[:24], "命中" if hit else "未命中  <<"))

    bad = [r for r in rows if not r[3]]
    if bad:
        print("RESULT: FAIL(内容不符)   共 %d 条期望未命中" % len(bad))
        for label, want, got, _ in bad:
            print("  - %s 期望=%r 实际=%r" % (label, want, got))
        return EXIT_MISMATCH

    h1 = fingerprint(raw1)
    print("阶段1 通过   指纹 H1 = %s…" % h1[:16])

    # ---------- 阶段 2：settle 后复查 ----------
    if settle and settle > 0:
        print("复查 settle=%dms …" % settle)
        time.sleep(settle / 1000.0)
        raw2 = read_bytes(path)
        h2 = fingerprint(raw2)
        if h2 != h1:
            print("阶段2 失败   指纹 H2 = %s…（与 H1 不同）" % h2[:16])
            print("RESULT: FAIL(被覆盖)   写入后内容发生变化")
            print("  建议：检查是否有生成器在重写该路径；若属生成物，改生成器而非产物")
            return EXIT_OVERWRITTEN
        print("阶段2 通过   指纹 H2 = %s…（未变化）" % h2[:16])
    else:
        print("复查已跳过（settle=0）——本次不检查覆盖，结果只代表「此刻内容相符」")

    print("RESULT: PASS")
    return EXIT_PASS


# ---------------------------------------------------------------- selftest

def _cli(args):
    """以子进程方式跑自己，模拟真实调用。"""
    cmd = [sys.executable, os.path.abspath(__file__)] + args
    p = subprocess.run(cmd, capture_output=True)
    return p.returncode, decode(p.stdout), decode(p.stderr)


def case_overwrite(tmp, settle, tag):
    """构造异步覆盖：后台 0.4s 后把文件改成 VERSION-Y。"""
    target = os.path.join(tmp, "cover_%s.txt" % tag)
    with open(target, "w", encoding="utf-8") as fh:
        fh.write("VERSION-X\n")
    code = ("import time;time.sleep(0.4);"
            "open(r'%s','w',encoding='utf-8').write('VERSION-Y\\n')" % target)
    proc = subprocess.Popen([sys.executable, "-c", code])
    try:
        rc, out, err = _cli(["--file", target,
                             "--expect-contains", "VERSION-X",
                             "--settle", str(settle)])
    finally:
        proc.wait(timeout=15)
    return rc, out


def selftest():
    tmp = tempfile.mkdtemp(prefix="vw_selftest_")
    results = []
    try:
        # ---- T0 正对照 ----
        p0 = os.path.join(tmp, "p0.txt")
        body = "第一行\n第二行\n目标字符串\n"
        with open(p0, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
        want_bytes = len(body.encode("utf-8"))
        rc, out, _ = _cli(["--file", p0,
                           "--expect-contains", "目标字符串",
                           "--expect-lines", "3",
                           "--expect-bytes", str(want_bytes),
                           "--settle", "300"])
        results.append(("T0 正对照·内容与复查全通过", 0, rc, out))

        # ---- T1 阴性：期望字符串不存在 ----
        rc, out, _ = _cli(["--file", p0,
                           "--expect-contains", "这个字符串绝对不存在于文件中",
                           "--settle", "0"])
        results.append(("T1 阴性·期望字符串不存在", 3, rc, out))

        # ---- T2 阴性：写入失败（只读文件，写不进，内容仍是旧值） ----
        p2 = os.path.join(tmp, "p2.txt")
        with open(p2, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("ORIGINAL\n")
        os.chmod(p2, stat.S_IREAD)
        wrote = None
        try:
            with open(p2, "w", encoding="utf-8") as fh:
                fh.write("NEW\n")
            wrote = True
        except (PermissionError, OSError):
            wrote = False
        try:
            rc, out, _ = _cli(["--file", p2,
                               "--expect-contains", "NEW",
                               "--settle", "0"])
        finally:
            os.chmod(p2, stat.S_IWRITE | stat.S_IREAD)
        results.append(("T2 阴性·写入失败内容未变（只读=%s）" % ("写成功" if wrote else "被拒"),
                        3, rc, out))

        # ---- T3 阴性：字面量与实际不同（字节数判据） ----
        rc, out, _ = _cli(["--file", p0,
                           "--expect-bytes", str(len(body)),   # 故意用字符数冒充字节数
                           "--settle", "0"])
        results.append(("T3 阴性·字节数用字符数冒充（应被识破）", 3, rc, out))

        # ---- T4 核心：异步覆盖，settle=1200 ----
        rc, out = case_overwrite(tmp, 1200, "long")
        results.append(("T4 核心·被异步覆盖 settle=1200", 4, rc, out))

        # ---- T6 边界：带 BOM 的文件必须被正确剥离 ----
        p6 = os.path.join(tmp, "p6_bom.txt")
        body6 = "第一行\n目标字符串\n"
        with open(p6, "wb") as fh:
            fh.write(b"\xef\xbb\xbf" + body6.encode("utf-8"))
        file_bytes = 3 + len(body6.encode("utf-8"))
        rc, out, _ = _cli(["--file", p6,
                           "--expect-contains", "目标字符串",
                           "--expect-lines", "2",
                           "--expect-bytes", str(file_bytes),
                           "--settle", "0"])
        results.append(("T6 边界·带 BOM 文件（若不剥会全挂）", 0, rc, out))

        # ---- T5 元检查：同场景 settle=0 故意漏报 ----
        rc, out = case_overwrite(tmp, 0, "zero")
        results.append(("T5 元检查·settle=0 漏报（反证阶段2必要）", 0, rc, out))

    finally:
        # 清理（先恢复写权限）
        for dirpath, _, files in os.walk(tmp, topdown=False):
            for f in files:
                fp = os.path.join(dirpath, f)
                try:
                    os.chmod(fp, stat.S_IWRITE | stat.S_IREAD)
                except OSError:
                    pass
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    print("=" * 78)
    print("verify_write.py --selftest")
    print("=" * 78)
    allok = True
    for name, want, got, out in results:
        ok = (want == got)
        allok = allok and ok
        print("%-46s got=%d want=%d  %s" % (name, got, want, "PASS" if ok else "**FAIL**"))
        if not ok:
            for line in out.strip().split("\n")[-6:]:
                print("      | %s" % line)
    print("-" * 78)
    print("SELFTEST: %s" % ("ALL PASS" if allok else "FAIL"))
    return 0 if allok else 3


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(add_help=True, description="写操作结果验证器")
    ap.add_argument("target", nargs="?", help="目标文件路径（位置参数，--file 的简写）")
    ap.add_argument("--file")
    ap.add_argument("--expect-contains", action="append", default=None)
    ap.add_argument("--expect-lines", type=int, default=None)
    ap.add_argument("--expect-bytes", type=int, default=None)
    ap.add_argument("--expect-sha256", default=None)
    ap.add_argument("--settle", type=int, default=None)
    ap.add_argument("--describe", action="store_true")
    ap.add_argument("--check-registry", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if args.check_registry:
        return check_registry()
    if not args.file and args.target:
        args.file = args.target
    if not args.file:
        print("用法: verify_write.py <path> [--expect-contains ...] [--settle MS]")
        print("       verify_write.py --file <path> [--expect-bytes N] ...")
        print("       verify_write.py --describe <path>   |   --check-registry   |   --selftest")
        return EXIT_USAGE
    if args.describe:
        return describe(args.file)
    return verify(args)


if __name__ == "__main__":
    sys.exit(main())

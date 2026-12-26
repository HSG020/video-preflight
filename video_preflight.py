#!/usr/bin/env python3
"""Deterministic Pre-Flight Linter for AI Video Production (0.1s local check).

Consolidates hard-won lessons from real-world commercial AI video production, smixs/visual-skills,
shuohao-skills, and HiAPIAI commercial ad compliance before spending any credit.

Exit codes:
  0 = PASS (no errors; may include warnings)
  2 = BLOCK (one or more ERROR findings — fix before submitting paid generation)
"""
import argparse
import json
import os
import re
import sys


SLOP_WORDS_EN = [
    r"\bcinematic\b", r"\bepic\b", r"\bstunning\b", r"\bmasterpiece\b",
    r"\bbeautiful lighting\b", r"\bdynamic camera\b", r"\bhyper[- ]?realistic\b",
    r"\baward[- ]?winning\b", r"\bhe is sad\b", r"\bshe is sad\b",
]
SLOP_WORDS_ZH = [
    "电影感", "史诗级", "震撼人心", "唯美灯光", "大片质感", "高级感满满", "极致视觉",
]

GLUE_MOTION_WORDS = [
    r"\bsingle unbroken\b", r"\bslow[- ]?motion\b", r"\bslowly\b",
    "缓慢轻微", "全部不变", "慢动作", "一镜到底不动",
]

FLOW_UNSAFE_WORDS = [
    "救命", "救人", "毁车", "挤死", "困死", "活命", "挂链", "流血",
    r"\bkid\b", r"\bkids\b", r"\bchild\b", r"\bchildren\b",
    r"\bpull chain\b", r"\bblood\b", r"\bbleeding\b", r"\bsuicide\b",
]

FLOW_PRONUNCIATION_TRAPS = {
    "最后一班": "Google Flow 中文原生配音易吞字，建议拆分或改写",
    "十四": "易读成 sì-sì，建议改用更清晰的表述",
    "刹不住": "易读成 chà 不住，建议改为“停不住”或动作表达",
    "暂停键": "易吞字，建议改为“按停”",
    "前杠明早": "连读易糊，建议拆短句",
    "调头": "中文配音易读 diào/tiáo 混淆，建议改写为“掉头”",
}

FLOW_IMAGE_TRAPS = [
    r"2\.39\s*:\s*1", r"\bletterbox\b", r"\bblack bars\b", "上下黑边",
]

FLOW_RETIRED_MODELS = [
    r"\bomni[_-]?1[_.-]?1[_-]?flash\b",
    r"\bveo[_-]?3[_.-]?1[_-]?fast\b",
    r"\bveo[_-]?3[_.-]?1[_-]?quality\b",
    r"\bimagen[_-]?4\b",
]

AD_COMPLIANCE_TRAPS = [
    "全网第一", "全网最低", "绝对有效", "100%有效", "根治", "永久有效",
    "销量第一", "国家级", "最顶尖", "包治",
    r"\b100%\s*guaranteed\b", r"\bcures?\b", r"\b#1\s+best\b",
]

AD_BARE_HAND_TRAPS = [
    r"\bbare hand(s)?\b", r"\bnaked hand(s)?\b", "裸手", "徒手", "手指直接捏", "手指直接拿",
]

AD_WHITE_FOOD_WORDS = [
    "厚酸奶", "干巴酪", "酸奶", "奶油", "鲜奶", "牛奶", "白奶昔",
    r"\bwhipped cream\b", r"\byogurt\b", r"\bmilk foam\b",
]

AD_PURE_WHITE_BG_WORDS = [
    "纯白背景", "纯白底", "全白背景", r"\bpure white background\b", r"\bwhite seamless\b",
]

AD_DRY_ITEM_WORDS = [
    "咖啡豆", "坚果", "核桃", "杏仁", "巴旦木", "可颂", "面包",
    r"\bcoffee bean(s)?\b", r"\broasted bean(s)?\b", r"\bcroissant\b",
]

AD_WATER_BUBBLE_WORDS = [
    "泡进水", "水柱", "水下冒泡", "水中冒泡", "浸入水中",
    r"\bsubmerged in water\b", r"\bunderwater bubbles\b", r"\bfloating in water\b",
]

SEEDANCE_HARD_CHINESE = ["螭", "饕", "餮", "耄", "耋", "氤", "氲", "踽", "彳", "亍"]


def load_payload(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    if path.endswith(".json"):
        try:
            obj = json.loads(raw)
            return json.dumps(obj, ensure_ascii=False)
        except json.JSONDecodeError:
            return raw
    return raw


def find_hits(text: str, patterns: list[str], ignore_case: bool = True) -> list[str]:
    flags = re.IGNORECASE if ignore_case else 0
    hits = []
    for p in patterns:
        if p.startswith("\\b") or "\\" in p or "[" in p:
            m = re.search(p, text, flags)
            if m:
                hits.append(m.group(0))
        else:
            if (p.lower() in text.lower()) if ignore_case else (p in text):
                hits.append(p)
    return hits


def run_checks(text: str, platform: str, genre: str, mode: str,
               duration: float | None, refs: int | None, is_image: bool,
               multi_person: bool) -> list[dict]:
    findings = []

    def add(level: str, code: str, msg: str, fix: str):
        findings.append({"level": level, "code": code, "message": msg, "fix": fix})

    # 1. Universal AI-slop check (smixs/visual-skills)
    slop_hits = find_hits(text, SLOP_WORDS_EN) + find_hits(text, SLOP_WORDS_ZH, ignore_case=False)
    if slop_hits:
        add(
            "WARN", "SLOP-01",
            f"检出空洞AI形容词: {', '.join(sorted(set(slop_hits)))}",
            "替换为具体物理事实：焦段(35mm/85mm)、光源方向、材质反光、具体动作与心理停顿。"
        )

    # 2. Glue slow-motion / static camera trap (Obsidian P0-03)
    if not is_image:
        glue_hits = find_hits(text, GLUE_MOTION_WORDS)
        if glue_hits:
            add(
                "WARN", "MOTION-01",
                f"检出胶水慢动作/死视角雷词: {', '.join(sorted(set(glue_hits)))}",
                "删除 slow-motion/Single unbroken；沉稳用“动作之间更长停顿”，多景别用显式切镜驱动。"
            )

    # 3. Platform-specific checks
    if platform == "flow":
        if "omni12flash" in text.lower():
            add("ERROR", "FLOW-MODEL", "误写模型名 omni12flash", "精确模型名必须为 omni_1_2_flash。")
        retired = find_hits(text, FLOW_RETIRED_MODELS)
        if retired:
            add(
                "ERROR", "FLOW-OMNI-RETIRED",
                f"命中 Google Flow 已下线模型名: {', '.join(sorted(set(retired)))}",
                "改用现役主力 omni_1_2_flash（视频，最长15s/7图参考）、veo_3_1_lite 或 nano3（0积分生图）。"
            )
        unsafe = find_hits(text, FLOW_UNSAFE_WORDS)
        if unsafe:
            add(
                "ERROR", "FLOW-SAFE",
                f"命中 Google Flow 高危安全词: {', '.join(sorted(set(unsafe)))}",
                "改为非暴力/非低龄的物理间接表达，防触发 UNSAFE_GENERATION / AUDIO_FILTERED。"
            )
        for word, reason in FLOW_PRONUNCIATION_TRAPS.items():
            if word in text:
                add("WARN", "FLOW-TTS", f"命中 Flow 中文吞字/误读词「{word}」: {reason}", "改写为清晰短句或同音常用词。")
        if is_image:
            img_traps = find_hits(text, FLOW_IMAGE_TRAPS)
            if img_traps:
                add("ERROR", "FLOW-BLACKBAR", f"生图提示词含假黑边词: {', '.join(img_traps)}", "删除 2.39:1 / letterbox，靠画幅参数控制比例。")
        if mode == "i2v" and duration is not None and duration > 10:
            add("ERROR", "FLOW-I2V-DUR", f"Flow 首尾帧 i2v 时长 {duration}s 超过 10s 上限", "压缩至 <=10s，否则服务端会静默丢弃尾帧。")
        if not is_image and duration is not None and duration > 15:
            add("ERROR", "FLOW-OMNI-DUR", f"Flow omni_1_2_flash 单段时长 {duration}s 超过 15s 上限", "切分为 <=15s（商业肉片通常只需 6–10s 后截最稳 2s）。")
        if refs is not None and refs > 7:
            add("ERROR", "FLOW-REFS", f"Flow r2v 参考图数量 {refs} 超过上限 7", "精简至核心 3–5 张参考图（主景+反景+角色）。")
        if not is_image and genre == "ad":
            audio_guards = ["no background music", "no music", "diegetic", "仅同期声", "无配乐", "纯物理音效", "禁配乐", "不要背景音乐"]
            if not any(k in text.lower() for k in audio_guards):
                add(
                    "WARN", "FLOW-AUDIO-GUARD",
                    "商业广告 Flow 视频未显式加「控音咒语」（禁 BGM/人声）",
                    "末尾补上 Pure diegetic physical foley sound only. Strictly no background music, no piano, no voiceover. 以便剥离纯净原生音效。"
                )

    if platform in ("seedance20", "seedance25", "seedance26"):
        if not is_image:
            # Check subtitle suppression
            if not any(k in text for k in ["无字幕", "禁止出现字幕", "避免生成任何文字", "no subtitles", "no text"]):
                add("WARN", "SD-NOSUB", "未显式声明禁字幕约束", "末尾补上“保持无字幕，避免生成任何文字或水印”。")
            # Check twin prevention for multi-person shots
            if multi_person and not any(k in text for k in ["禁双胞胎", "外形、着装、配饰完全一致", "distinct appearance"]):
                add("WARN", "SD-TWIN", "多人同框未声明防双胞胎约束", "末尾补上“视频全程禁止出现外形、着装、配饰完全一致的人物”。")
            # Check turnaround sheet misuse in video refs
            if any(k in text for k in ["三视图", "turnaround sheet", "multi-view sheet"]):
                add("WARN", "SD-TURNAROUND", "视频提示词疑似直接引用三视图/多视图", "Seedance 会把三视图识别为多个主体引发双胞胎，应改为单视角大头照+全身照。")
            if platform == "seedance20" and refs is not None and refs > 9:
                add("ERROR", "SD20-REFS", f"Seedance 2.0 参考图数量 {refs} 超出上限 9", "精简至 4–5 张核心参考图。")
            if refs is not None and refs > 5:
                add("WARN", "SD-REFS-OPT", f"参考图 {refs} 张偏多（最佳为 4–5 张）", "越需精准还原的素材放越靠前，删除次要图防稀释权重。")
            if platform == "seedance20" and duration is not None and duration > 15:
                add("ERROR", "SD20-DUR", f"Seedance 2.0 单段时长 {duration}s 超出 15s", "切分为 <=15s 段落或改走 Seedance 2.5。")
            rare = [ch for ch in SEEDANCE_HARD_CHINESE if ch in text]
            if rare:
                add("WARN", "SD-RARECHAR", f"台词含生僻字: {', '.join(rare)}", "中文台词可换同音常用字避免模型念错。")

    if platform == "muse":
        if refs is not None and refs > 5:
            add("ERROR", "MUSE-REFS", f"Muse 图参考数 {refs} 超过上限 5", "精简至 <=5 张（单张 <=10MB）。")

    if platform == "h3":
        if duration is not None and duration > 15:
            add("WARN", "H3-SEG", f"分镜段时长 {duration}s 超过推荐 15s", "按 shuohao 规范将每段控制在 <=15s（切点 2–5s）。")

    # 4. Genre-specific checks
    if genre == "ad":
        comp_hits = find_hits(text, AD_COMPLIANCE_TRAPS)
        if comp_hits:
            add("ERROR", "AD-COMPLIANCE", f"命中商业广告违禁/绝对化宣称词: {', '.join(sorted(set(comp_hits)))}", "对照 Product Truth Sheet 改为可验证的物理事实描述。")
        if not is_image and not any(k in text.lower() for k in ["包装", "商标", "logo", "产品", "外形", "packaging", "product", "bottle", "cup"]):
            add("WARN", "AD-FIDELITY", "广告视频提示词未明确锁定产品外观/包装保真约束", "写明“严格保持参考图产品轮廓、配色与商标拼写零畸变”。")
        hand_hits = find_hits(text, AD_BARE_HAND_TRAPS)
        if hand_hits:
            add("WARN", "AD-FOOD-HAND", f"命中食品广告裸手风险词: {', '.join(sorted(set(hand_hits)))}", "默认 0 裸手入画（器皿手柄出画驱动）；必须扶签时写死佩戴食品级手套高握顶端零触碰。")
        if find_hits(text, AD_WHITE_FOOD_WORDS) and find_hits(text, AD_PURE_WHITE_BG_WORDS):
            add("WARN", "AD-WHITE-ON-WHITE", "检出白色食品配纯白背景（易糊成一片）", "改为暖砂岩、深摩卡或深石板反差底突出质地轮廓。")
        if find_hits(text, AD_DRY_ITEM_WORDS) and find_hits(text, AD_WATER_BUBBLE_WORDS):
            add("WARN", "AD-DRY-IN-WATER", "检出干态咖啡豆/坚果/烘焙被泡进水柱冒泡", "改为 100% 干态翻滚/坠落微距镜头。")

    if genre == "event":
        if not is_image and any(k in text for k in ["活动时间", "报名二维码", "主办方：", "2026年", "2027年"]):
            add("WARN", "EVENT-TEXT", "疑似让视频模型直接生成大量活动细字/日期", "画面留白干净区域，活动主题字/时间/主办方一律留给后期 Remotion/FFmpeg 矢量压制。")

    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description="Pre-flight linter for AI video prompts & storyboards")
    ap.add_argument("--platform", choices=["flow", "seedance26", "seedance25", "seedance20", "muse", "h3", "any"], default="any")
    ap.add_argument("--genre", choices=["drama", "manju", "ad", "event", "any"], default="any")
    ap.add_argument("--mode", choices=["t2v", "i2v", "r2v", "t2i", "i2i"], default="r2v")
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--refs", type=int, default=None)
    ap.add_argument("--multi-person", action="store_true")
    ap.add_argument("--input", required=True, help="Prompt/storyboard file path, or '-' for stdin")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--self-test", action="store_true", help="Run internal self-tests")
    args = ap.parse_args()

    if args.self_test:
        return run_selftest()

    text = load_payload(args.input)
    is_image = args.mode in ("t2i", "i2i")
    findings = run_checks(text, args.platform, args.genre, args.mode, args.duration, args.refs, is_image, args.multi_person)
    errors = [f for f in findings if f["level"] == "ERROR"]
    warns = [f for f in findings if f["level"] == "WARN"]

    if args.as_json:
        print(json.dumps({
            "ok": len(errors) == 0,
            "errors": len(errors),
            "warnings": len(warns),
            "findings": findings,
        }, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if not errors else "BLOCK"
        print(f"[video-preflight] {status} | platform={args.platform} genre={args.genre} mode={args.mode} | errors={len(errors)} warnings={len(warns)}")
        for f in findings:
            print(f"  [{f['level']}] {f['code']}: {f['message']}")
            print(f"          -> {f['fix']}")

    return 2 if errors else 0


def run_selftest() -> int:
    # Case 1: Flow unsafe + i2v>10s + slop -> must BLOCK
    f1 = run_checks("cinematic slow-motion 救命 孩子流血", "flow", "drama", "i2v", 12, 4, False, False)
    assert any(x["code"] == "FLOW-SAFE" for x in f1), f1
    assert any(x["code"] == "FLOW-I2V-DUR" for x in f1), f1
    assert any(x["code"] == "SLOP-01" for x in f1), f1
    assert any(x["code"] == "MOTION-01" for x in f1), f1

    # Case 2: Commercial ad illegal claim -> must BLOCK
    f2 = run_checks("这款饮品全网第一，100%有效根治疲劳", "seedance25", "ad", "r2v", 10, 4, False, False)
    assert any(x["code"] == "AD-COMPLIANCE" for x in f2), f2

    # Case 3: Clean Seedance 2.5 prompt -> 0 errors, 0 warnings
    clean = (
        "50mm标准镜头，窗边冷灰自然光。男主捏紧皮箱提手指节发白，放下杯子抬眼看对方。"
        "严格保持产品包装外形与商标拼写。保持无字幕。视频全程禁止出现外形、着装、配饰完全一致的人物。"
    )
    f3 = run_checks(clean, "seedance25", "ad", "r2v", 10, 4, False, True)
    assert len(f3) == 0, f3

    # Case 4: Muse refs overflow -> BLOCK
    f4 = run_checks("干净镜头描述", "muse", "drama", "r2v", 10, 6, False, False)
    assert any(x["code"] == "MUSE-REFS" for x in f4), f4

    # Case 5: Flow image blackbar -> BLOCK
    f5 = run_checks("35mm medium shot, 2.39:1 letterbox", "flow", "drama", "t2i", None, 0, True, False)
    assert any(x["code"] == "FLOW-BLACKBAR" for x in f5), f5

    # Case 6: Flow retired model + >15s -> BLOCK
    f6 = run_checks("Use veo-3.1-fast for amber bottle", "flow", "ad", "t2v", 18, 0, False, False)
    assert any(x["code"] == "FLOW-OMNI-RETIRED" for x in f6), f6
    assert any(x["code"] == "FLOW-OMNI-DUR" for x in f6), f6
    assert any(x["code"] == "FLOW-AUDIO-GUARD" for x in f6), f6

    # Case 7: Commercial TVC visual/hygiene traps -> WARN
    f7 = run_checks("厚酸奶淋面，纯白背景，咖啡豆泡进水柱冒泡，裸手捏住苹果糖", "flow", "ad", "r2v", 8, 2, False, False)
    assert any(x["code"] == "AD-FOOD-HAND" for x in f7), f7
    assert any(x["code"] == "AD-WHITE-ON-WHITE" for x in f7), f7
    assert any(x["code"] == "AD-DRY-IN-WATER" for x in f7), f7

    # Case 8: Clean Aesop Omni 1.2 Flash TVC prompt -> 0 errors, 0 warnings
    clean_tvc = (
        "Macro 85mm lens, dark stone basin, warm directional side key light. "
        "Amber glass bottle pump dispenses thick translucent botanical gel onto wet slate, strict product silhouette and label fidelity. "
        "Pure diegetic physical foley sound only. Strictly no background music, no piano, no voiceover."
    )
    f8 = run_checks(clean_tvc, "flow", "ad", "i2v", 8, 1, False, False)
    assert len(f8) == 0, f8

    print("✓ video-preflight: 8/8 self-tests passed")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(run_selftest())
    sys.exit(main())

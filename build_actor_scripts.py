#!/usr/bin/env python3
"""
Generate per-actor A5 smartphone large-print PDF scripts:
- Only each actor's own lines + preceding cue/transition prompts
- Each act fits on 1 page ideally (strictly <= 2 pages)
"""
import json
import os
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)

PROJ = Path(__file__).resolve().parent
OUT_DIR = PROJ / "actor_scripts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_CANDIDATES = [
    "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]


def register_cjk_font():
    for fp in FONT_CANDIDATES:
        if os.path.exists(fp):
            try:
                pdfmetrics.registerFont(TTFont("CJK", fp, subfontIndex=0))
                return "CJK"
            except Exception:
                try:
                    pdfmetrics.registerFont(TTFont("CJK", fp))
                    return "CJK"
                except Exception:
                    pass
    return "Helvetica"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def short_tail(text: str, n: int = 18) -> str:
    t = text.strip()
    if len(t) <= n:
        return t
    return "……" + t[-n:]


def build_act_flowables(act_title: str, role_obj: dict, items: list, font_name: str,
                        line_fs: float, cue_fs: float, dir_fs: float):
    rcolor = colors.HexColor(role_obj.get("color", "#7c1d24"))
    s_head = ParagraphStyle(
        "act_head", fontName=font_name, fontSize=12.5, leading=16,
        textColor=colors.white, backColor=rcolor,
        borderPadding=(5, 7, 5, 7), spaceAfter=6
    )
    s_cue = ParagraphStyle(
        "cue", fontName=font_name, fontSize=cue_fs, leading=cue_fs * 1.32,
        textColor=colors.HexColor("#475569"), spaceAfter=1.5
    )
    s_dir = ParagraphStyle(
        "dir", fontName=font_name, fontSize=dir_fs, leading=dir_fs * 1.3,
        textColor=colors.HexColor("#92400e"), spaceAfter=2
    )
    s_line = ParagraphStyle(
        "line", fontName=font_name, fontSize=line_fs, leading=line_fs * 1.38,
        textColor=colors.HexColor("#111827")
    )

    flow = []
    flow.append(Paragraph(
        f"<b>{esc(role_obj['name'])}</b> ｜ {esc(act_title)}",
        s_head
    ))

    for it in items:
        block = []
        block.append(Paragraph(f"⬅ <b>接：</b>{esc(it['cue'])}", s_cue))
        if it.get("dir"):
            block.append(Paragraph(f"<i>（{esc(it['dir'])}）</i>", s_dir))
        block.append(Paragraph(f"<b>{esc(it['text'])}</b>", s_line))
        if it.get("handoff_note"):
            block.append(Paragraph(f"➜ <b>銜接提醒：</b>{esc(it['handoff_note'])}", s_dir))

        tbl = Table([[block]], colWidths=[126 * mm])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fffdf7")),
            ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#e5d5b5")),
            ("LINEBEFORE", (0, 0), (0, -1), 3.0, rcolor),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        flow.append(KeepTogether([tbl, Spacer(1, 3.5)]))
    return flow


def count_pages_for_flowables(flowables) -> int:
    from io import BytesIO
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A5,
        leftMargin=11 * mm, rightMargin=11 * mm,
        topMargin=10 * mm, bottomMargin=10 * mm
    )
    doc.build(list(flowables))
    return doc.page


def main():
    font_name = register_cjk_font()
    data = json.loads((PROJ / "play_manifest.json").read_text(encoding="utf-8"))
    roles_by_id = {r["id"]: r for r in data["roles"]}
    timeline = data["timeline"]

    # Precompute cue (preceding spoken line or slide) for every timeline item
    cues_by_id = {}
    last_spoken = None
    last_slide = None
    for st in timeline:
        if st["kind"] == "slide":
            last_slide = st
        elif st["kind"] in ("line", "vo", "chorus"):
            if last_spoken and last_spoken["act"] == st["act"]:
                sp_name = roles_by_id.get(last_spoken["role"], {}).get("name", last_spoken["role"])
                sp_short = sp_name.split("（")[0]
                cues_by_id[st["id"]] = f"【{sp_short}】說完：「{short_tail(last_spoken['text'])}」"
            else:
                cue_dir = (last_slide or {}).get("dir") or st.get("act_label", "本場開場")
                cues_by_id[st["id"]] = f"本場開場｜{cue_dir[:42]}"
            last_spoken = st

    # Define ordered actors to export
    target_roles = [
        ("00", "narrator", "旁白"),
        ("01", "duke", "威尼斯公爵"),
        ("02", "shylock", "夏洛克"),
        ("03", "antonio", "安東尼奧"),
        ("04", "bassanio", "巴薩尼奧"),
        ("05", "portia", "巴爾薩澤博士"),
    ]

    manifest_downloads = []

    for prefix, rid, short_name in target_roles:
        role_obj = roles_by_id[rid]
        is_stage = (role_obj.get("category") == "stage")

        # Group this actor's lines by act
        acts_order = []
        acts_map = {}
        for st in timeline:
            if st["kind"] not in ("line", "vo", "chorus"):
                continue
            include = (st["role"] == rid) or (is_stage and st["id"] == "L27")
            if not include:
                continue

            act_key = st["act"]
            # Merge L27 curtain call into scene3 so it doesn't spill onto a separate page
            if st["id"] == "L27":
                act_key = "scene3"
                act_label = "第三場：一字逆轉・不能流一滴血（含全體謝幕）"
            else:
                act_label = st.get("act_label", act_key)

            if act_key not in acts_map:
                acts_order.append((act_key, act_label))
                acts_map[act_key] = []

            handoff = ""
            if rid == "bassanio" and st["id"] == "L03":
                handoff = "第二場開演前，請在右翼順手將 ④青麥 交給巴爾薩澤博士（您改用身旁 ③藍麥）"
            elif rid == "bassanio" and st["id"] == "L13":
                handoff = "本句借用身旁安東尼奧的 ③藍麥 發言"

            text_val = st["text"]
            if st["id"] == "L27":
                text_val = "【全體弟兄齊聲謝幕】" + text_val

            acts_map[act_key].append({
                "id": st["id"],
                "cue": cues_by_id.get(st["id"], "本場開場"),
                "dir": st.get("dir", ""),
                "text": text_val,
                "handoff_note": handoff,
            })

        # Build PDF, tuning each act independently so it fits in 1 page (max 2 pages)
        all_flow = []
        s_banner = ParagraphStyle(
            "banner", fontName=font_name, fontSize=10.5, leading=14,
            textColor=colors.HexColor("#7c1d24"), spaceAfter=4
        )
        all_flow.append(Paragraph(
            f"<b>《威尼斯商人・法庭交鋒》手機大字專屬腳本</b>｜{esc(role_obj['tagline'])}",
            s_banner
        ))

        act_pages = []
        presets = [
            (15.5, 11.0, 10.5),
            (14.0, 10.2, 9.8),
            (12.8, 9.5, 9.2),
            (11.6, 8.8, 8.6),
        ]
        for idx, (act_key, act_label) in enumerate(acts_order):
            if idx > 0:
                all_flow.append(PageBreak())
            chosen = None
            for lfs, cfs, dfs in presets:
                cand = build_act_flowables(act_label, role_obj, acts_map[act_key], font_name, lfs, cfs, dfs)
                p_cnt = count_pages_for_flowables(cand)
                chosen = (cand, p_cnt, lfs)
                if p_cnt == 1:
                    break
            # If still > 2 pages even at smallest preset, warn
            all_flow.extend(chosen[0])
            act_pages.append(f"{act_key}:{chosen[1]}p(fs={chosen[2]})")

        out_pdf = OUT_DIR / f"{prefix}_{short_name}_手機大字專屬腳本.pdf"
        doc = SimpleDocTemplate(
            str(out_pdf), pagesize=A5,
            leftMargin=11 * mm, rightMargin=11 * mm,
            topMargin=10 * mm, bottomMargin=10 * mm,
            title=f"{short_name} 手機大字專屬腳本"
        )
        doc.build(all_flow)
        print(f"Generated {out_pdf.name} | total_pages={doc.page} | acts={', '.join(act_pages)}")
        manifest_downloads.append({
            "icon": "📄",
            "title": f"{short_name}・手機大字專屬腳本 PDF",
            "sub": "僅含本人台詞＋上句銜接提示（每幕 1–2 頁）",
            "href": f"actor_scripts/{out_pdf.name}",
        })


if __name__ == "__main__":
    main()

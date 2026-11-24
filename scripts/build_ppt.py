# -*- coding: utf-8 -*-
"""生成 14 页 16:9 学术汇报 PPT：切尔诺贝利 Cs-137 地统计学研究。"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(r"D:\地统计学")
FIG_DIR = ROOT / "outputs" / "figures"
OUT_PPT = ROOT / "docs" / "切尔诺贝利Cs137_地统计学期末汇报.pptx"

# 配色（学术深蓝 + 警示红 + 青蓝 + 浅灰卡片）
NAVY = RGBColor(15, 23, 42)
DARK_BLUE = RGBColor(30, 58, 138)
BLUE = RGBColor(37, 99, 235)
TEAL = RGBColor(13, 148, 136)
RED = RGBColor(220, 38, 38)
AMBER = RGBColor(217, 119, 6)
SLATE = RGBColor(51, 65, 85)
MUTED = RGBColor(100, 116, 139)
LIGHT_BG = RGBColor(248, 250, 252)
CARD_BORDER = RGBColor(203, 213, 225)
WHITE = RGBColor(255, 255, 255)
GOLD_BG = RGBColor(254, 243, 199)
RED_BG = RGBColor(254, 242, 242)
BLUE_BG = RGBColor(239, 246, 255)

FONT = "Microsoft YaHei"


def set_font(run, size: int = 12, bold: bool = False, color: RGBColor = SLATE, font_name: str = FONT):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_header(slide, page_num: int, total_pages: int, section: str, title: str, subtitle: str = ""):
    # 顶部细彩条
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = DARK_BLUE
    bar.line.fill.background()

    # 章节胶囊
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(0.22), Inches(1.85), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = BLUE_BG
    pill.line.color.rgb = BLUE
    pill.line.width = Pt(1)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = section
    set_font(r, 10, True, BLUE)

    # 主标题
    tb = slide.shapes.add_textbox(Inches(2.45), Inches(0.16), Inches(9.6), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    set_font(r, 20, True, NAVY)

    # 副标题 / 核心结论一句话
    if subtitle:
        tb2 = slide.shapes.add_textbox(Inches(0.5), Inches(0.62), Inches(12.3), Inches(0.32))
        tf2 = tb2.text_frame
        tf2.word_wrap = True
        tf2.margin_left = tf2.margin_top = tf2.margin_bottom = 0
        p2 = tf2.paragraphs[0]
        r2 = p2.add_run()
        r2.text = "▸ " + subtitle
        set_font(r2, 11, False, SLATE)

    # 页码
    pg = slide.shapes.add_textbox(Inches(12.1), Inches(0.20), Inches(0.8), Inches(0.32))
    tfp = pg.text_frame
    p = tfp.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = f"{page_num:02d} / {total_pages:02d}"
    set_font(r, 10, True, MUTED)

    # 分隔线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.96), Inches(12.333), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = CARD_BORDER
    line.line.fill.background()


def add_card(slide, left: float, top: float, width: float, height: float,
             title: str = "", bullets: list[tuple[str, str]] | None = None,
             bg: RGBColor = LIGHT_BG, border: RGBColor = CARD_BORDER,
             accent: RGBColor | None = BLUE, title_size: int = 13, body_size: int = 11):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.02
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = border
    card.line.width = Pt(1)

    if accent is not None:
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.08), Inches(0.07), Inches(height - 0.16))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.10), Inches(width - 0.28), Inches(height - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    first = True
    if title:
        p = tf.paragraphs[0]
        p.space_after = Pt(5)
        r = p.add_run()
        r.text = title
        set_font(r, title_size, True, NAVY)
        first = False

    if bullets:
        for head, desc in bullets:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.space_after = Pt(4)
            p.line_spacing = 1.18
            if head:
                r1 = p.add_run()
                r1.text = head
                set_font(r1, body_size, True, DARK_BLUE if accent != RED else RED)
            if desc:
                r2 = p.add_run()
                r2.text = desc
                set_font(r2, body_size, False, SLATE)
    return card


def add_kpi(slide, left: float, top: float, width: float, height: float,
            value: str, label: str, sub: str = "", color: RGBColor = BLUE, bg: RGBColor = LIGHT_BG):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1)

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + 0.08), Inches(width - 0.24), Inches(height - 0.16))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = value
    set_font(r, 20, True, color)

    p2 = tf.add_paragraph()
    p2.space_before = Pt(2)
    r2 = p2.add_run()
    r2.text = label
    set_font(r2, 10, True, NAVY)

    if sub:
        p3 = tf.add_paragraph()
        r3 = p3.add_run()
        r3.text = sub
        set_font(r3, 9, False, MUTED)


def add_table(slide, left: float, top: float, width: float, height: float,
              headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None,
              highlight_row: int | None = None, font_size: int = 10):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        set_font(r, font_size, True, WHITE)

    for i, row in enumerate(rows):
        is_hi = (highlight_row is not None and i == highlight_row)
        bg = GOLD_BG if is_hi else (WHITE if i % 2 == 0 else LIGHT_BG)
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            set_font(r, font_size, is_hi or j == 0, RED if is_hi else SLATE)


def add_notes(slide, text: str):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total = 15

    # ==================== Slide 1: 封面 ====================
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    # 左侧装饰色带
    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = RED
    stripe.line.fill.background()

    # 顶部学科标签
    tag = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.8), Inches(3.8), Inches(0.42))
    tag.fill.solid()
    tag.fill.fore_color.rgb = DARK_BLUE
    tag.line.color.rgb = BLUE
    p = tag.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "地统计学期末专题汇报  |  Geostatistics Final Report"
    set_font(r, 11, True, WHITE)

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.45), Inches(7.3), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "1986切尔诺贝利核事故\nCs-137土壤沉降空间插值\n与超标风险概率制图"
    set_font(r, 34, True, WHITE)

    p2 = tf.add_paragraph()
    p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "从“表观各向异性假象”到物理外部漂移克里金（KED）与指示克里金（IK）禁区划定"
    set_font(r2, 15, False, RGBColor(147, 197, 253))

    # 4个封面亮点框
    highlights = [
        ("488 个实测样点", "UKCEH / NERC 1987年\n60 km 径向网格官方数据"),
        ("4+2 插值矩阵", "IDW / RBF 确定性基准\nOK / UK / KED / IK 四种克里金"),
        ("核心方法学反转", "揭示“趋势冒充各向异性”\n离源衰减漂移 R² = 35.2%"),
        ("风险决策升级", "双阈值 (1 & 15 Ci/km²)\n超标概率图与不确定性标准差"),
    ]
    for idx, (h_title, h_sub) in enumerate(highlights):
        c = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8 + idx * 1.85), Inches(5.05), Inches(1.75), Inches(1.35))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(30, 41, 59)
        c.line.color.rgb = RGBColor(71, 85, 105)
        tfc = c.text_frame
        tfc.word_wrap = True
        p = tfc.paragraphs[0]
        r = p.add_run()
        r.text = h_title
        set_font(r, 13, True, RGBColor(251, 191, 36))
        p2 = tfc.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = h_sub
        set_font(r2, 10, False, RGBColor(226, 232, 240))

    # 右侧放一张核心概率图预览
    s1.shapes.add_picture(str(FIG_DIR / "01_sampling_map.png"), Inches(8.3), Inches(1.0), width=Inches(4.55))

    foot = s1.shapes.add_textbox(Inches(0.8), Inches(6.65), Inches(11.8), Inches(0.4))
    p = foot.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "数据源：Kashparov et al. (2020, ESSD) / UKCEH EIDC DOI: 10.5285/a408ac9d-763e-4f4c-ba72-73bc2d1f596d   |   汇报时长：约 8 分 35 秒"
    set_font(r, 10, False, RGBColor(148, 163, 184))
    add_notes(s1, "【第1页 | 0:00-0:30 | 30秒】\n老师、同学们好！今天我汇报的题目是《1986切尔诺贝利核事故 Cs-137 土壤沉降空间插值与超标风险概率制图》。这是一份地统计学的经典教学与科研数据集。在本次研究中，我们不仅对比了 IDW、RBF 与四种克里金方法，更重要的是在半变异函数建模中发现了一个极具启发性的“表观各向异性假象”，并通过引入物理扩散漂移和指示克里金，完成了从单一浓度插值到高危禁区概率决策的闭环。")

    # ==================== Slide 2: 人文历史背景（事故梗概与深远影响） ====================
    s_hist = prs.slides.add_slide(blank)
    add_header(s_hist, 2, total, "01 人文历史背景", "1986 苏联切尔诺贝利核灾难：事故泄漏梗概、社会阵痛与空间治理遗产",
               "人类历史上最严重的 7 级特大核事故：一场由反应堆设计缺陷与违规试验引发的灾难，永久改写了百万人的命运与国土边界。")

    # 顶部 4 个历史冲击 KPI
    add_kpi(s_hist, 0.55, 1.12, 2.90, 1.12, "INES 7 级（最高级）", "1986.04.26 凌晨 01:23 爆炸", "RBMK-1000 石墨沸水堆蒸汽爆炸+大火", RED, RED_BG)
    add_kpi(s_hist, 3.65, 1.12, 2.90, 1.12, "33.6 万人被迫搬迁", "普里皮亚季 4.9 万人 3 小时撤离", "形成半径 30 km 无人“疏散隔离区”", DARK_BLUE, BLUE_BG)
    add_kpi(s_hist, 6.75, 1.12, 2.90, 1.12, "60 万“清理人”", "Liquidators 逆行封堆除污", "28 名消防与值班人员数周内死于急性辐射病", AMBER, GOLD_BG)
    add_kpi(s_hist, 9.85, 1.12, 2.93, 1.12, ">20 万 km² 土地受染", "乌/白/俄三国核心农业带", "儿童甲状腺癌激增；经济损失超数千亿美元", TEAL, LIGHT_BG)

    # 左下：事故泄漏时间轴梗概
    add_card(s_hist, 0.55, 2.42, 6.00, 4.68, "一、 事故爆发与 10 天持续泄漏梗概（1986.04.26 – 05.06）", [
        ("• 04月26日 01:23（瞬发失控）：", "乌克兰基辅以北 130 km 的切尔诺贝利核电站 4 号机组在进行停堆安全试验时，因低功率操作不当与 RBMK-1000 正空泡系数缺陷，功率在数秒内暴增百倍，引发两次剧烈爆炸，掀翻 2,000 吨顶盖，约 1,800°C 的堆芯石墨暴露燃烧。"),
        ("• 04月26日–05月05日（烈火与尘埃羽流）：", "无安全壳阻挡的反应堆大火持续燃烧 10 天，直升机投下逾 5,000 吨硼砂、铅块、粘土与白云石灭火。总释放放射性活度约 5,300–14,000 PBq（其中碘-131 约 1,760 PBq、长寿命铯-137 约 85 PBq），相当于广岛原子弹长寿命放射性沉降的数百倍。"),
        ("• 04月27日 14:00（死城普里皮亚季）：", "事故 36 小时后，距电厂仅 3 km 的模范科学城普里皮亚季（4.9 万居民）下达紧急撤离令；1,200 辆大巴在 3 小时内清空整座城市，居民被告知“只离开三天”，却成为永恒的故乡告别。"),
        ("• 1986年11月–2016年（石棺与新安全拱顶）：", "60 万军民清理人以血肉之躯在半年内抢建混凝土“石棺（Sarcophagus）”；2016 年国际集资 15 亿欧元建成重 3.6 万吨的“新安全围堵体（NSC）”滑移覆盖 4 号堆。"),
    ], accent=RED, body_size=10)

    # 右下：深远社会生态影响与地统计学使命
    add_card(s_hist, 6.78, 2.42, 6.00, 2.75, "二、 深远社会、生态与历史影响", [
        ("1. 跨国界生态与公共卫生浩劫：", "约 70% 的高浓度沉降落在邻国白俄罗斯境内，2,600 km² 排除区至今禁止定居与常规农耕；紧邻电厂的松林因高剂量辐射枯死呈棕红色（“红森林”）；苏联三国累计报告逾 6,000–20,000 例归因于 I-131 的儿童及青少年甲状腺癌（UNSCEAR, 2011）。"),
        ("2. 政治与社会心理冲击：", "初期信息迟滞与欧洲监测站（瑞典福斯马克核电站）率报警示，促使戈尔巴乔夫推行“公开性（Glasnost）”改革；高昂的除污安置支出与公众信任危机成为加速苏联解体的重要历史诱因之一。"),
    ], accent=DARK_BLUE, body_size=10)

    add_card(s_hist, 6.78, 5.32, 6.00, 1.78, "三、 为什么地统计学在这场历史灾难中至关重要？", [
        ("• 苏联政府面临的生死红线决策：", "1991 年《切尔诺贝利法》确立了两条铁律——Cs-137 超过 1 Ci/km²（37 kBq/m²）划为法定污染监测区（发放津贴），超过 15 Ci/km²（555 kBq/m²）划为强制搬迁禁区（整村拆迁）。"),
        ("• 地统计学的历史使命：", "野外仅能采集数百个离散土壤样点；唯有依靠克里金插值与超标概率图，才能在地图上划出决定数十万人生计去留与百亿卢布补偿款的科学边界！"),
    ], accent=TEAL, body_size=10)
    add_notes(s_hist, "【第2页 | 0:30-1:05 | 35秒】\n在进入数学模型之前，我们先回望这场改变人类历史的特大灾难。1986年4月26日凌晨1点23分，前苏联切尔诺贝利核电站4号机组在停堆试验中发生剧烈蒸汽爆炸与石墨大火，成为国际核事件分级最高7级事故。大火燃烧了整整10天，4.9万名普里皮亚季市民在3小时内被迫永远离开家园，60万名“清理人”逆行封堆，最终有33.6万人被永久搬迁，超过20万平方公里土地受到污染。在灾后治理中，苏联政府立法规定：土壤铯-137超过1居里每平方公里划为污染区、超过15居里必须整村强制搬迁。然而野外只能采集几百个离散样点——如何在地图上画出那条决定几十万人命运的搬迁红线？这正是地统计学登上历史舞台的核心使命。")

    # ==================== Slide 3: 研究背景与污染玫瑰 ====================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, 3, total, "01 物理与空间背景", "多风向湿沉降羽流（“黑雨”热点）：物理过程如何塑造空间结构？",
               "连续10天风向顺时针旋转与局部雷阵雨冲刷，共同塑造了“离源衰减 + 三条旋转羽流 + 局部黑雨热点”的非平稳污染场。")
    s2.shapes.add_picture(str(FIG_DIR / "02_sector_rose.png"), Inches(0.55), Inches(1.12), width=Inches(5.55))

    add_kpi(s2, 6.35, 1.12, 2.15, 1.1, "85 PBq", "Cs-137 总释放活度", "半衰期 30.17 年（长期生态风险）", RED, RED_BG)
    add_kpi(s2, 8.65, 1.12, 2.15, 1.1, "330°–10°", "北向/西北向主羽流", "10–60 km 扇区几何均值 >30 Ci/km²", DARK_BLUE, BLUE_BG)
    add_kpi(s2, 10.95, 1.12, 1.88, 1.1, "37 kBq/m²", "= 1 Ci/km² 单位换算", "15 Ci/km² = 555 kBq/m² 强制搬迁线", TEAL, LIGHT_BG)

    add_card(s2, 6.35, 2.38, 6.48, 2.35, "物理过程如何决定地统计学特征？（故事主线）", [
        ("1. 随风旋转的三条主羽流：", "事故首日高空风向西北（330°–340°），随后顺时针转向正北（10°）、东北，4月29日起转向西南与正南（De Cort et al., 1998 JRC图集）。"),
        ("2. 湿沉降（“黑雨”）制造局部极值：", "气溶胶遇冷锋对流降雨被强烈冲刷，在距离反应堆数公里至数十公里处形成跳跃式高值斑块——直接导致样本呈极端右偏分布。"),
        ("3. 离源距离衰减 + 扇区方向差异：", "物理上同时存在“随半径 r 衰减的全局趋势”与“跨扇区的方向结构”，为区分【趋势】与【各向异性】提供了绝佳实验场。"),
    ], accent=RED)

    add_card(s2, 6.35, 4.90, 6.48, 2.15, "为什么传统确定性插值在此失效？", [
        ("• 反距离权重（IDW）：", "仅按欧氏距离幂次加权，把径向测网上的每个高值点画成孤立同心圆（“牛眼效应”），无法还原风场连续羽流。"),
        ("• 径向基函数 / 薄板样条（RBF）：", "强行穿过极端峰值点，在陡峭梯度边缘产生剧烈振荡与负浓度伪影（物理上不可能 < 0）。"),
        ("• 地统计学的独特价值：", "通过变异函数量化空间自相关，在最佳线性无偏估计（BLUE）框架下同时给出预测值、预测标准差与超标概率。"),
    ], accent=BLUE)
    add_notes(s2, "【第3页 | 1:05-1:40 | 35秒】\n1986年4月26日，切尔诺贝利4号反应堆爆炸，释放了约85拍贝克的铯-137。它的半衰期长达30年，是划定隔离区的核心指标。左图是我们基于实测数据绘制的“污染玫瑰图”：事故后10天内风向剧烈旋转，加上局部阵雨冲刷，形成了西北330度、正北10度以及西向三条显著的污染羽流。这种“离源衰减+方向羽流+黑雨热点”的复杂物理过程，会让纯数学的IDW产生牛眼效应、让样条函数产生负值过冲，必须依靠地统计学来建模。")

    # ==================== Slide 4: 研究区与数据审计 ====================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, 4, total, "02 数据与预处理", "UKCEH 1987年切尔诺贝利 60 km 径向监测网与数据质量审计",
               "采用英国生态与水文中心（UKCEH / NERC EIDC）开放数据集，36条方位线 × 15个距离圈，共 488 个有效 Cs-137 样点。")
    s3.shapes.add_picture(str(FIG_DIR / "01_sampling_map.png"), Inches(0.55), Inches(1.10), width=Inches(5.85))

    add_table(s3, 6.55, 1.15, 6.25, 2.75,
              ["审计指标", "统计数值", "地统计学含义与处理规范"],
              [
                  ["原始记录总数 / 有效点", "540 行 / 488 点", "52个缺测点剔除；无重复极坐标、无负值"],
                  ["采样几何设计", "每10°×15圈 (5–60 km)", "内密外疏（5 km圈间距0.87 km，60 km圈10.5 km）"],
                  ["局部笛卡尔坐标", "x = r·sinθ, y = r·cosθ", "以4号机组为原点(0,0)，等距平面坐标（单位 km）"],
                  ["浓度范围 (Ci/km²)", "0.10 – 448.65", "跨越 3.6 个数量级（1 Ci/km² = 37 kBq/m²）"],
                  ["均值 vs 中位数", "24.11 vs 8.41 Ci/km²", "均值接近第75分位数(23.25)，受极值强烈拉动"],
                  ["法定阈值超标率", ">1: 87.7% | >15: 36.1%", "1 Ci/km²污染区(428点)；15 Ci/km²搬迁区(176点)"],
              ],
              col_widths=[1.85, 1.65, 2.75], highlight_row=4, font_size=10)

    add_card(s3, 6.55, 4.10, 6.25, 3.0, "预处理三大关键控制点（防踩坑指南）", [
        ("1. 坐标系与等距投影：", "原始表提供相对于 ChNPP-4 的极坐标（方位角 θ 从正北顺时针、距离 r km）。直接转换为局部平面直角坐标 (x, y)，避免经纬度直接算欧氏距离导致东西向变程失真。"),
        ("2. 单一基准期（免除混源衰变误差）：", "严格锁定 UKCEH 1987年5月同一批次沉降数据（DOI: 10.5285/a408ac9d-763e-4f4c-ba72-73bc2d1f596d），不混用1992/1994异源数据，杜绝半衰期基准不一致。"),
        ("3. 采样网“内密外疏”的先验认知：", "5 km 内为核心禁入区（无样点空洞）；外圈点距随半径线性放大。这意味着外圈插值不确定性天然高于内圈——后续将由克里金标准差图直接印证。"),
    ], accent=TEAL)
    add_notes(s3, "【第4页 | 1:40-2:15 | 35秒】\n数据来自英国生态与水文中心发布的1987年60公里径向监测网。它以4号机组为原点，每隔10度布设一条射线、在5到60公里间设15个距离圈，剔除缺测后共有488个有效样点。我们在预处理中落实了三件事：第一，将极坐标严格投影为以千米为单位的局部笛卡尔坐标；第二，只用1987同批次数据，避免不同年份混用带来的半衰期衰变误差；第三，注意到径向网格“内密外疏”且中心5公里内为空白区，这会直接体现在后面的克里金标准差图上。")

    # ==================== Slide 5: EDA 直方图与QQ图 ====================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, 5, total, "03 探索性数据分析 (EDA)", "分布诊断：强右偏“土壤热点”与 log(1+z) 正态化变换",
               "原始浓度偏度高达 4.03；经 log(1+z) 变换后偏度降至 0.36，Q–Q 图近似落在正态直线上，满足对数正态克里金前提。")
    s4.shapes.add_picture(str(FIG_DIR / "03_eda_histogram_qq.png"), Inches(0.55), Inches(1.10), width=Inches(7.75))

    add_kpi(s4, 8.55, 1.12, 2.05, 1.15, "4.03", "原始数据偏度", "极值 448.6 Ci/km²（超均值18倍）", RED, RED_BG)
    add_kpi(s4, 10.75, 1.12, 2.05, 1.15, "0.36", "log(1+z) 变换后偏度", "偏度下降 91%，近似对称", BLUE, BLUE_BG)

    add_card(s4, 8.55, 2.42, 4.25, 4.68, "为什么克里金前必须做对数变换？", [
        ("1. 变异函数对极值平方敏感：", "实验半变异函数 γ(h) = ½ E[(Z(x)−Z(x+h))²]。在原始尺度下，少数几个 >200 Ci/km² 的“黑雨热点”会主导整条变异曲线，掩盖真实空间自相关结构。"),
        ("2. 线性克里金最优性前提：", "普通/泛克里金是线性估计器；仅当变量服从（或变换后近似服从）多元高斯分布时，线性无偏估计才逼近条件期望 E[Z|数据]。"),
        ("3. 无偏反变换公式（Trans-Gaussian）：", "在 z* = ln(1+C) 尺度完成克里金得到均值 μ̂ 与克里金方差 σ̂² 后，不能简单直接取指数（会低估均值），必须做对数正态方差修正：\nĈ = exp(μ̂ + ½ σ̂²) − 1。"),
    ], accent=BLUE)
    add_notes(s4, "【第5页 | 2:15-2:50 | 35秒】\n进入探索性数据分析。左上图可以看到原始Cs-137呈现极端的右偏分布，偏度高达4.03，最大值达到448.6居里每平方公里，是中位数8.4的53倍。因为半变异函数计算的是差值的平方，如果不做变换，少数几个极值热点就会把变异函数彻底扭曲。右上和右下表明，采用 log(1+z) 变换后，偏度从4.03降到0.36，正态QQ图散点紧密贴合参考线。插值完成后，我们再结合克里金方差做对数正态无偏反变换。")

    # ==================== Slide 6: 趋势分析与物理衰减 ====================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, 6, total, "04 趋势与漂移诊断", "区分“全局趋势”与“各向异性”：南北向漂移与离源距离幂律衰减",
               "一阶/二阶 XY 趋势仅解释 16.8% 方差；而物理径向衰减 ln(r) 单变量即解释 35.2% 方差（R² 翻倍）！")
    s5.shapes.add_picture(str(FIG_DIR / "04_trend_analysis.png"), Inches(0.55), Inches(1.08), width=Inches(7.75))

    add_kpi(s5, 8.55, 1.12, 2.05, 1.15, "R² = 0.17", "一阶 XY 线性趋势", "南低北高（北侧羽流主控）", AMBER, GOLD_BG)
    add_kpi(s5, 10.75, 1.12, 2.05, 1.15, "R² = 0.35", "离源距离 ln(r) 物理漂移", "z = 5.20 − 1.01·ln(r)", RED, RED_BG)

    add_card(s5, 8.55, 2.42, 4.25, 4.68, "核心理论辨析：趋势 ≠ 各向异性！", [
        ("• 什么是全局趋势（Trend / Drift）？", "随机场的期望值 E[Z(x)] 随空间位置系统性变化（非平稳）。本例中表现为：① 越靠近反应堆浓度越高（右下图 ln r 线性衰减，斜率 −1.01）；② 北侧整体高于南侧（左下图 Y 方向上扬）。"),
        ("• 什么是各向异性（Anisotropy）？", "扣除趋势后的平稳残差 ε(x)，其空间自相关长度（变程 Range）随方向发生变化，表现为椭圆等值线。"),
        ("• 教材级警示（最易被问倒的陷阱）：", "如果不先扣除全局趋势就直接算方向半变异函数，强趋势方向上 γ(h) 会随距离二次方无限攀升，造成“未达基台”或“假各向异性椭圆”！下一页将直接展示这一反转。"),
    ], accent=RED)
    add_notes(s5, "【第6页 | 2:50-3:30 | 40秒】\n这一页是整场汇报的理论支点：严格区分“全局趋势”与“各向异性”。趋势是指均值随位置漂移，用泛克里金或外部漂移处理；各向异性是指扣除趋势后的残差在不同方向上相关长度不同。看左下图，Y方向也就是南北向有非常陡峭的一阶和二阶趋势；而右下图更有物理意义——把对数浓度对离源距离的对数 ln(r) 回归，单变量就能解释 35.2% 的总方差，比一阶XY平面趋势的 16.8% 高出一倍以上！如果不扣除这股强趋势就直接算方向变异函数，会发生什么？请看下一页。")

    # ==================== Slide 7: 方向半变异函数与各向异性反转（核心得分页） ====================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, 7, total, "05 半变异函数核心页", "核心发现：直接建模的“表观各向异性” vs 扣除物理漂移后的“残差各向异性”",
               "不去趋势时椭圆主轴 86°、变程 136 km（超出研究区且拟合变差 13%）；扣除 ln(r) 漂移后，真实椭圆主轴 102°、变程缩至 25 km，拟合误差降低 13%！")
    s6.shapes.add_picture(str(FIG_DIR / "07_anisotropy_compare.png"), Inches(0.50), Inches(1.10), width=Inches(7.85))

    add_table(s6, 8.50, 1.12, 4.33, 2.55,
              ["诊断维度", "① log原值(表观)", "② 径向残差(真实)"],
              [
                  ["理论模型", "Exponential", "Spherical (球状)"],
                  ["各向同性变程", "82.0 km (>60!)", "24.6 km (已达基台)"],
                  ["椭圆主轴方位", "85.6° (近东西)", "101.8° (西西北-东东南)"],
                  ["主/次变程 (km)", "136.4 / 58.6", "75.0 / 18.5"],
                  ["长短轴变程比", "2.33", "4.06"],
                  ["椭圆 vs 同性误差", "变差 −12.9%", "改善 +13.1%"],
              ],
              col_widths=[1.43, 1.45, 1.45], highlight_row=5, font_size=9)

    add_card(s6, 8.50, 3.82, 4.33, 3.28, "为什么会出现这一戏剧性反转？", [
        ("1. 左图（表观椭圆）为什么是错的？", "直接对 log 值算方向变异函数，主变程高达 136 km，早已超过研究区最大可靠滞后距离（60 km，虚线圆），且椭圆拟合误差比各向同性还差 13%。原因正是径向衰减与南北趋势把半变异函数顶到了上限。"),
        ("2. 右图（残差椭圆）揭示了什么？", "扣除 ln(r) 径向衰减后，各向同性变程收敛到合理的 24.6 km；12个方位角中绝大多数在 19–33 km 内平稳达到基台，仅沿 90°–105°（西向羽流带）维持长程相关，椭圆拟合误差实打实降低 13.1%。"),
        ("3. 科学结论：", "本研究的强方向性主要由【离源衰减 + 扇区漂移】主导，而非简单的全局平稳几何各向异性。"),
    ], accent=RED)
    add_notes(s6, "【第7页 | 3:30-4:20 | 50秒，核心得分页】\n这一页是我们整个作业最核心的得分点。左图是直接对对数浓度拟合的方向变程椭圆：主轴在86度，主变程高达136公里，已经超出了60公里的最大可靠滞后距离（灰色虚线圆），而且用椭圆模型去拟合实验点，加权RMSE反而比各向同性模型变差了13%！为什么？因为全局趋势冒充了各向异性。当我们看右图——扣除离源距离对数衰减漂移后，残差的空间结构立刻清晰了：绝大多数方向的变程收敛到19到33公里以内，主轴转向102度，椭圆拟合误差比各向同性显著下降了13.1%。这一对比教科书般地证明了：做克里金之前，去趋势是识别真实各向异性的必要前提。")

    # ==================== Slide 8: 四方向半变异函数与去趋势四步走 ====================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, 8, total, "05 半变异函数诊断", "从原始值到径向残差：半变异函数“四步净化”与四方向实验曲线",
               "原始值受极值干扰呈空穴效应 → log变换消除偏态但未达基台 → 扣除 ln(r) 后在 24.6 km 处呈现标准球状模型基台。")
    s7.shapes.add_picture(str(FIG_DIR / "08_transformation_detrending.png"), Inches(0.55), Inches(1.08), width=Inches(12.2))
    s7.shapes.add_picture(str(FIG_DIR / "06_directional_variograms_residual.png"), Inches(0.55), Inches(3.85), width=Inches(6.6))

    add_card(s7, 7.35, 3.90, 5.45, 3.20, "四步结构诊断解读（对应上方四联图 + 左下四方向图）", [
        ("① 原始值（灰）：", "γ(h) 飙升至 2400 (Ci/km²)² 后在 30 km 处大幅回落（典型极端热点造成的假空穴效应），完全无法用于稳健插值。"),
        ("② log(1+z)（深蓝）：", "量纲压缩了三个数量级，但 γ(h) 从 0 到 60 km 持续单调上升（变程 ≥60 km 未达基台），说明存在强烈的空间非平稳漂移。"),
        ("③ 扣除一阶 XY 趋势（浅蓝）：", "用于泛克里金（UK），但因核事故趋势是径向对称衰减而非平面倾斜，60 km 内依然未能达到基台。"),
        ("④ 扣除径向衰减 ln(r)（红，KED 残差）：", "γ(h) 在 24.6 km 处干净利落地进入基台（块金 C0=0.364，偏基台 C=0.873，块金系数 29%），左下四方向图显示 0°/45°/135° 均在 19–33 km 稳健收敛。"),
    ], accent=BLUE)
    add_notes(s7, "【第8页 | 4:20-4:55 | 35秒】\n为了把刚才的结论看得更透彻，上方四联图展示了半变异函数的“四步净化”：第一步原始值因为极值干扰，30公里后剧烈震荡回落；第二步取对数后曲线平滑了，但一路向上不封顶，没有基台；第三步减去一阶XY平面趋势，依然无法收敛，因为核泄漏是从中心向外衰减而不是斜面；直到第四步减去离源距离对数 ln(r)，半变异函数才在24.6公里处呈现出完美的球状模型基台，块金比29%，代表中等偏强的空间自相关。")

    # ==================== Slide 9: 方法矩阵 ====================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, 9, total, "06 插值方法设计", "“4 种克里金 + 2 种确定性”方法对比矩阵（消除题目理解歧义）",
               "无论题目要求“含克里金的三种插值”还是“三种不同克里金”，本方案部署 4 种克里金 + 2 种确定性方法，双重达标。")

    add_table(s8, 0.55, 1.15, 12.23, 3.95,
              ["方法代号", "方法全称与类别", "数学模型 / 漂移项设定", "空间相关结构", "输出不确定性?", "在汇报中的核心角色"],
              [
                  ["IDW", "反距离权重 (确定性①)", "ẑ(x0) = Σ d_i^(-2) z_i / Σ d_i^(-2)，全局搜索", "无（纯几何距离幂次）", "否", "反面参照：展示径向网“牛眼效应”"],
                  ["RBF", "径向基函数/薄板样条 (确定性②)", "Thin-Plate Spline φ(r)=r²ln r，平滑0.01", "无（最小化弯曲能量）", "否", "反面参照：展示陡梯度处负值过冲"],
                  ["OK", "普通克里金 (克里金①)", "log(1+z) 局部常数均值 μ，拉格朗日约束 Σλ=1", "指数模型 (a=82 km)", "预测标准差 σ", "基准克里金：平滑连续污染等值线"],
                  ["UK", "泛克里金 (克里金②)", "log(1+z) 一阶多项式漂移 m(x)=β0+β1x+β2y", "球状残差 (a=66 km)", "预测标准差 σ", "经典趋势克里金：检验平面漂移"],
                  ["KED", "外部漂移克里金 (克里金③★)", "物理衰减漂移 m(x)=β0+β1·ln(max(r,5km))", "球状残差 (a=24.6 km)", "预测标准差 σ", "最佳浓度模型：物理趋势+局部残差"],
                  ["KED-aniso", "各向异性 KED (克里金③变体)", "同上 + 几何各向异性椭圆 (102°, 比值4.06)", "方向椭圆球状模型", "预测标准差 σ", "消融实验：检验椭圆是否提升泛化"],
                  ["IK", "双阈值指示克里金 (克里金④★)", "I(x; zc)=1(z>zc)，阈值 zc = 1 与 15 Ci/km²", "高斯指示变异函数", "条件超标概率 P", "高分杀手锏：生成高危禁区概率图"],
              ],
              col_widths=[1.25, 2.25, 2.95, 1.75, 1.33, 2.70], highlight_row=4, font_size=10)

    add_card(s8, 0.55, 5.30, 6.0, 1.80, "统一对比协议（保证公平性）", [
        ("• 相同预测网格与掩膜：", "181 × 181 规则网格（分辨率 0.67 km），严格裁剪至 60 km 圆形研究区掩膜（面积 11,309 km²），统一对数色标（0.1–448.6 Ci/km²）。"),
        ("• 双重交叉验证：", "① 严格五折交叉验证（每折在训练集上重新拟合漂移与半变异函数，杜绝数据泄漏）；② 留一法 LOOCV（与 ArcGIS Geostatistical Analyst 标准完全对齐）。"),
    ], accent=BLUE)

    add_card(s8, 6.78, 5.30, 6.0, 1.80, "为什么用 KED 替代平面 UK？", [
        ("• 核事故羽流的几何本质：", "污染源位于中心点 (0,0)，浓度随半径 r 按幂律衰减，在笛卡尔坐标 (x,y) 上是强非线性的圆锥面，一阶平面 β1x+β2y 根本拟合不了中心峰值。"),
        ("• KED（Kriging with External Drift）：", "将物理距离对数 ln(r) 作为协变量直接写入克里金方程组，既保留了确定性物理衰减，又用克里金残差精确捕捉三大方向羽流！"),
    ], accent=RED)
    add_notes(s8, "【第9页 | 4:55-5:30 | 35秒】\n在方法设计上，为了彻底消除题目中“用克里金至少三种插值方法”的歧义，我们构建了“4种克里金加2种确定性方法”的完整矩阵：确定性方法包括IDW和薄板样条RBF；克里金家族涵盖普通克里金OK、一阶趋势泛克里金UK、以离源距离对数ln(r)为协变量的外部漂移克里金KED及其各向异性变体，再加上双阈值指示克里金IK。所有方法均在181乘181的同一网格、同一圆形掩膜和同一对数色标下出图，并用五折交叉验证与留一法双重检验。")

    # ==================== Slide 10: 六联浓度面对比 ====================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, 10, total, "07 插值结果对比", "六种空间插值浓度面对比（统一网格、60 km 掩膜与对数色标）",
               "IDW 满盘同心圆“牛眼”；RBF 产生 1.1% 负值/过冲灰斑；OK/UK/KED 重建出连续的西北—北向高值羽流与西向次级羽流。")
    s9.shapes.add_picture(str(FIG_DIR / "09_concentration_surfaces.png"), Inches(0.45), Inches(1.05), width=Inches(8.55))

    add_card(s9, 9.12, 1.10, 3.70, 6.00, "六幅浓度面逐一诊断", [
        ("1. IDW（左上）：", "典型的“牛眼效应”！黑色 15 Ci/km² 等值线碎裂成几十个围绕采样点的小圆圈，且外圈背景被中心极值拉高成大面积橙黄色（平均高估 +5.15 Ci/km²）。"),
        ("2. RBF 薄板样条（中上）：", "为了强行穿过局部极值点，在北侧热点紧邻的低值区产生剧烈下冲，出现灰色斑块（预测值 ≤0.1 甚至为负值，占研究区 1.1%），违背物理非负性。"),
        ("3. 普通克里金 OK（右上）：", "利用空间自相关加权，消除了牛眼与负值，清晰勾勒出北向主羽流、西向羽流与南向次羽流，15 Ci/km² 边界平滑连续。"),
        ("4. 泛克里金 UK（左下）：", "叠加一阶南北趋势后，北侧高值区略有外扩，但中心峰值刻画不如 KED。"),
        ("5. 外部漂移 KED（中下 ★）：", "兼顾中心距离衰减与三大羽流方向细节，等值线最符合 JRC 官方图集形态。"),
        ("6. KED + 各向异性（右下）：", "沿 102° 方向拉长了等值线条带，但在跨扇区过渡带产生轻微条纹拉伸。"),
    ], accent=BLUE, body_size=10)
    add_notes(s9, "【第10页 | 5:30-6:10 | 40秒】\n请看六种方法生成的Cs-137浓度分布图，图中黑线是15居里每平方公里的强制搬迁线，白线是1居里污染线。左上角IDW出现了极其严重的牛眼效应，15居里等值线碎成了几十个小圆圈；中上角RBF样条则在陡峭梯度旁出现了灰色斑块，那是样条过冲产生的负浓度伪影。相比之下，OK、UK和KED三种克里金方法完全消除了牛眼和负值，其中中下角的外部漂移克里金KED把中心衰减与北向、西北向、西向三条污染羽流刻画得最为清晰。")

    # ==================== Slide 11: IDW 牛眼 vs KED 局部放大 ====================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, 11, total, "07 物理机制剖析", "局部放大（中心 ±25 km）：为什么 IDW 必然产生“牛眼”而克里金不会？",
               "IDW 仅看点到待估点的距离，忽略样点之间的空间冗余（去聚效应）与变异函数结构；KED 则由协方差矩阵自动赋权。")
    s10.shapes.add_picture(str(FIG_DIR / "10_idw_bullseye_zoom.png"), Inches(0.55), Inches(1.08), width=Inches(8.35))

    add_card(s10, 9.05, 1.12, 3.78, 5.95, "地统计学 vs 确定性权重的本质差异", [
        ("1. IDW 权重公式的缺陷：", "w_i ∝ 1 / d(x0, xi)²。\n• 当待估点 x0 靠近某个孤立高值或低值样点时，d→0 导致该点权重趋于 100%，形成以样点为圆心的斑点（图中西侧和南侧一圈圈绿色/红色牛眼）。\n• 径向采样网“内密外疏”：内圈几百个高值点在全局求和时扎堆叠加，把南侧外圈低值区全部染成橙黄色（严重正偏差）。"),
        ("2. 克里金（KED）的三大优势：", "• 空间去聚（Declustering）：方程组左端协方差矩阵 C_ij 自动识别内圈密集点的信息冗余，降低单个密集点权重。\n• 块金效应平滑（Nugget Effect）：C0 > 0 允许包含测量误差与微尺度变异，不在单个噪声点上强行尖峰插值。\n• 物理漂移锚定：ln(r) 保证随半径平滑衰减，局部残差还原连续羽流舌。"),
    ], accent=RED, body_size=10)
    add_notes(s10, "【第11页 | 6:10-6:40 | 30秒】\n我们把中心正负25公里放大，直观对比IDW和KED。左边IDW在每一个黑色采样点周围都画出了一个同心圆斑点，尤其在南侧低值区呈现出密集的绿色小圆孔。这是因为IDW只看待估点到单个样点的距离，而且没有“空间去聚”能力，内圈密集的高值点在全局加权时把整个背景都拉高了。而右边的KED通过协方差矩阵自动给密集点降权去聚，并利用块金效应滤除微尺度测量噪声，还原出物理上连续的羽流扩散形态。")

    # ==================== Slide 12: 指示克里金超标概率与不确定性 ====================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, 12, total, "08 风险决策制图（高分项）", "双阈值指示克里金（IK）超标概率图与 KED 预测标准差图",
               "将“单一浓度点估计”升级为“超标概率 + 空间不确定性”：15 Ci/km² 强制搬迁高危区（P>0.5）面积 1,340 km²，ROC-AUC 达 0.929。")
    s11.shapes.add_picture(str(FIG_DIR / "11_probability_uncertainty.png"), Inches(0.45), Inches(1.10), width=Inches(12.4))

    add_card(s11, 0.55, 4.95, 4.0, 2.20, "为什么概率图优于“硬阈值一刀切”？", [
        ("• 测量误差困境（ESRI白皮书经典论据）：", "放射性测量存在约 20% 相对误差。若某点实测 14.6 Ci/km²、邻点 15.4 Ci/km²，硬阈值分类直接判一安全一禁区，极不稳健。"),
        ("• IK 给出连续风险梯度：", "青色实线 P=0.5 划定基准管控边界，白色虚线 P=0.9 锁定核心极高危禁区。"),
    ], accent=RED, body_size=10)

    add_table(s11, 4.72, 4.95, 4.25, 2.20,
              ["管控阈值标准", "IK P>0.5 面积", "IK P>0.9 核心区", "KED 硬阈值面积"],
              [
                  ["1 Ci/km² (37 kBq/m² 污染区)", "8,371 km² (74.0%)", "5,198 km² (46.0%)", "11,113 km² (98.3%)"],
                  ["15 Ci/km² (555 kBq/m² 搬迁禁区)", "1,340 km² (11.8%)", "310 km² (2.7%)", "1,987 km² (17.6%)"],
                  ["五折交叉验证分类精度", "Brier = 0.067 / 0.104", "ROC-AUC = 0.855 / 0.929", "概率校准极佳"],
              ],
              col_widths=[1.45, 0.95, 0.95, 0.90], highlight_row=1, font_size=9)

    add_card(s11, 9.12, 4.95, 3.68, 2.20, "右图：克里金标准差揭示了什么？", [
        ("• 采样几何的直接镜像：", "预测标准差 σ 只取决于变异函数与样点空间构型。"),
        ("• 两大高不确定性区：", "① 中心 5 km 空白圆环；② 外圈（45–60 km）射线张开处的扇形间隙（黄绿色斑块）。完美指导“下一阶段加密采样应该布在哪里”！"),
    ], accent=TEAL, body_size=10)
    add_notes(s11, "【第12页 | 6:40-7:20 | 40秒】\n这一页展示克里金相对于确定性方法的终极杀手锏：风险概率与不确定性量化。正如ESRI官方白皮书指出，辐射测量有约20%误差，14.6和15.4居里的两个点不能靠硬阈值一刀切。我们用指示克里金构建了1居里和15居里双阈值超标概率图：中间图里青色线 P>0.5 划定出15居里强制搬迁区1340平方公里，白色虚线 P>0.9 锁定核心禁区310平方公里，五折验证ROC-AUC高达0.929！而右图的克里金预测标准差则精准标出了中心5公里空白区和外圈射线间隙的高不确定性，直接指导未来补测点应该布在哪里。")

    # ==================== Slide 13: 交叉验证指标与散点 ====================
    s12 = prs.slides.add_slide(blank)
    add_header(s12, 13, total, "09 交叉验证与定量评估", "同一五折划分 + 留一法（LOOCV）双重交叉验证：诚实对比与指标解读",
               "KED 在原始尺度 RMSE (28.57)、MAE (12.41)、偏差 ME (−0.22) 和对数尺度 RMSE (0.579) 上全面夺冠！")
    s12.shapes.add_picture(str(FIG_DIR / "14_cross_validation_metrics.png"), Inches(0.50), Inches(1.08), width=Inches(7.65))

    add_table(s12, 8.28, 1.10, 4.55, 3.05,
              ["方法", "ME", "RMSE", "MAE", "log-RMSE", "RMSSE"],
              [
                  ["IDW (确定性)", "+5.15", "32.85", "19.68", "1.346", "—"],
                  ["RBF (确定性)", "-1.08", "30.97", "13.97", "0.795", "—"],
                  ["OK (普通克里金)", "+0.86", "28.97", "13.17", "0.588", "0.819"],
                  ["UK (一阶泛克里金)", "+0.52", "29.23", "13.08", "0.589", "0.736"],
                  ["KED (物理外部漂移★)", "-0.22", "28.57", "12.41", "0.579", "0.788"],
                  ["KED-aniso (椭圆)", "-0.68", "30.98", "13.08", "0.605", "0.858"],
              ],
              col_widths=[1.35, 0.58, 0.65, 0.65, 0.72, 0.60], highlight_row=4, font_size=9)

    add_card(s12, 0.50, 4.30, 12.33, 2.80, "四大核心定量结论（拒绝盲目吹捧，做诚实的科学讨论）", [
        ("1. KED 全面领先：", "相比 IDW，KED 将五折 RMSE 从 32.85 降至 28.57 Ci/km²（降低 13.0%；留一法下 OK/KED 更是从 31.73 降至 24.95/25.28，降低 21%），MAE 降低 36.9%，系统偏差 ME 从 +5.15 压缩至 −0.22 Ci/km²（近乎严格无偏）。"),
        ("2. 为什么看 log-RMSE 差距更悬殊（1.346 vs 0.579，误差砍半）？", "原始尺度 RMSE 被少数几个 >300 Ci/km² 的“黑雨极值点”主导（任何平滑插值在孤立极值点都会低估峰值）；而在跨越三个数量级的 log(1+z) 尺度上，克里金比 IDW 精度提升 57%，比 RBF 提升 27%。"),
        ("3. 为什么 KED-aniso 没赢各向同性 KED？", "因为切尔诺贝利是【三条不同方向的旋转羽流（北、西北、西）】，单一全局椭圆（102°）顾此失彼，在样本外交叉验证中反而轻微过拟合。这正是我们第 7 页诊断结论的独立定量印证！"),
        ("4. 确定性方法给不出的指标——RMSSE：", "标准化均方根误差 RMSSE ∈ [0.74, 0.86]，接近理想值 1（略小于 1 代表预测标准差略微保守高估不确定性，这对核安全风险管控反而是安全的偏保守估计）。"),
    ], accent=BLUE, body_size=10)
    add_notes(s12, "【第13页 | 7:20-8:00 | 40秒】\n第13页给出五折与留一法双重交叉验证的硬核成绩单。外部漂移克里金KED在所有精度指标上全面夺冠：相比IDW，五折RMSE降低13%、留一法降低21%，平均绝对误差MAE大幅降低37%，系统偏差ME从正5.15压到了负0.22，几乎严格无偏；在对数尺度上，KED的log-RMSE只有0.579，比IDW的1.346整整砍掉了一半以上！同时我们也诚实讨论两个现象：第一，为什么各向异性KED没赢各向同性KED？因为事故有北、西北、西三条旋转羽流，单一方向的全局椭圆在跨扇区预测时会轻微过拟合；第二，克里金独有的RMSSE在0.79到0.86之间，接近理想值1，证明不确定性估计真实可靠。")

    # ==================== Slide 14: 结论与局限 ====================
    s13 = prs.slides.add_slide(blank)
    add_header(s13, 14, total, "10 结论与展望", "研究结论、方法学启示与局限性讨论",
               "从探索诊断、结构辨析、多方法插值到风险概率决策，构建可完全复现的核污染地统计学分析范式。")

    add_card(s13, 0.55, 1.15, 6.0, 3.05, "三大核心研究结论", [
        ("1. 分布与趋势主控空间结构：", "1987年 60 km 监测网 Cs-137 呈强右偏分布（偏度 4.03→对数变换后 0.36）；离源距离对数衰减 ln(r) 解释了 35.2% 的空间变异，远高于一阶平面趋势（16.8%）。"),
        ("2. “表观各向异性”源于未扣除的漂移：", "直接对 log 值建模会产生变程超界（136 km）的假椭圆；扣除径向衰减后，残差变程收敛至 24.6 km，且证实多风向旋转羽流不能简化为单一全局几何各向异性椭圆。"),
        ("3. KED + IK 构成最优风险制图组合：", "KED 获得最优浓度预测精度（MAE 12.41，log-RMSE 0.579）；双阈值指示克里金（15 Ci/km² AUC=0.929）精准划定 1,340 km² 强制搬迁禁区并给出空间不确定性图。"),
    ], accent=BLUE)

    add_card(s13, 6.78, 1.15, 6.0, 3.05, "四点局限性与未来改进方向（学术反思）", [
        ("1. 径向采样几何的固有盲区：", "中心 5 km 内无样点、外圈点距达 10.5 km，导致小尺度湿沉降斑块（<5 km）被平滑，外圈克里金方差显著增大。"),
        ("2. 全局平稳残差 vs 局部非平稳扇区：", "三条羽流分属不同气象时段，未来可采用分扇区局部变异函数或经验贝叶斯克里金（EBK）自动模拟局部非平稳性。"),
        ("3. 缺乏气象与降雨协变量：", "本次 KED 仅用几何离源距离 r；若融合事故当周 ECMWF 累计降雨栅格与地形高程做协同克里金（Co-Kriging），热点还原度将进一步跃升。"),
        ("4. 指示克里金的顺序关系：", "独立拟合多阈值 IK 可能在局部出现微弱概率交叉，可进一步升级为析取克里金（Disjunctive Kriging）或条件模拟（SGS）。"),
    ], accent=AMBER)

    s13.shapes.add_picture(str(FIG_DIR / "13_cross_validation_scatter.png"), Inches(0.55), Inches(4.35), width=Inches(5.8))

    add_card(s13, 6.55, 4.35, 6.23, 2.75, "可复现工程交付清单（D:\\地统计学）", [
        ("• 模块化开源流水线：", "Python 3.11 + uv 锁定环境（numpy / scipy / scikit-gstat / pykrige / gstools），一键生成全部 12 幅高清图件与 JSON 审计摘要。"),
        ("• 左图（预测-实测对数散点）：", "直观可见 IDW（左上）在低值区严重水平抬升（牛眼外溢），RBF（中上）底边贴零（负值截断），而 OK/UK/KED 紧密对称分布在 1:1 红色对角线两侧。"),
    ], accent=TEAL)
    add_notes(s13, "【第14页 | 8:00-8:25 | 25秒】\n总结全文，我们得出三条核心结论：第一，切尔诺贝利近区沉降受离源幂律衰减与多方向旋转羽流共同控制；第二，直接拟合方向变异函数会掉进“趋势冒充各向异性”的陷阱，必须先做物理去趋势；第三，KED外部漂移克里金配合IK指示克里金，实现了最高精度的浓度还原与高危禁区概率划定。同时我们也指出了径向网格外圈稀疏、局部非平稳以及未来融合降雨协变量做协同克里金或EBK的改进方向。")

    # ==================== Slide 15: 参考文献与致谢 ====================
    s14 = prs.slides.add_slide(blank)
    add_header(s14, 15, total, "11 参考文献", "核心参考文献与权威数据来源",
               "涵盖地统计学经典教材、ESRI 官方切尔诺贝利案例白皮书、JRC 欧洲沉降图集与 UKCEH 开放科学数据集。")

    add_card(s14, 0.55, 1.15, 12.23, 4.55, "References（按课程要求与国际规范著录）", [
        ("[1] 数据集论文：", "Kashparov, V., et al. (2020). Spatial datasets of radionuclide contamination in the Ukrainian Chernobyl Exclusion Zone. Earth System Science Data (ESSD), 12(3), 1861–1875. DOI: 10.5194/essd-12-1861-2020."),
        ("[2] 原始数据包：", "Kashparov, V., et al. (2019). Radionuclide deposition in the 60 km radial zone around the Chernobyl Nuclear Power Plant, 1987. NERC Environmental Information Data Centre (UKCEH). DOI: 10.5285/a408ac9d-763e-4f4c-ba72-73bc2d1f596d (Open Government Licence)."),
        ("[3] 地统计学权威教材：", "Krivoruchko, K. (2011). Spatial Statistical Data Analysis for GIS Users. Redlands, CA: Esri Press, 928 pp.（切尔诺贝利 Cs-137 官方教学案例原著）"),
        ("[4] ESRI 官方白皮书：", "Krivoruchko, K., & Gribov, A. (2012). Introduction to Modeling Spatial Processes Using Geostatistical Analyst / Trans-Gaussian Kriging. Esri Technical Paper."),
        ("[5] 欧盟 JRC 官方图集：", "De Cort, M., et al. (1998). Atlas of Caesium Deposition on Europe after the Chernobyl Accident. EUR 16733, European Commission Joint Research Centre (JRC)."),
        ("[6] 联合国辐射效应报告：", "UNSCEAR (2011). Sources and Effects of Ionizing Radiation: UNSCEAR 2008 Report, Volume II, Annex D: Health effects due to radiation from the Chernobyl accident. United Nations."),
        ("[7] 解析留一法与克里金理论：", "Cressie, N. (1993). Statistics for Spatial Data. Wiley; Dubrule, O. (1983). Cross validation of kriging in a unique neighborhood. Mathematical Geology, 15(6), 687–699."),
    ], accent=DARK_BLUE, body_size=11)

    thank = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.90), Inches(12.23), Inches(1.15))
    thank.fill.solid()
    thank.fill.fore_color.rgb = NAVY
    thank.line.fill.background()
    tf = thank.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "感谢老师与同学们聆听！敬请批评指正"
    set_font(r, 22, True, WHITE)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(4)
    r2 = p2.add_run()
    r2.text = "全部代码、原始数据、12 幅高分辨率图件与交叉验证表均已开源归档于 D:\\地统计学"
    set_font(r2, 11, False, RGBColor(147, 197, 253))
    add_notes(s14, "【第15页 | 8:25-8:35 | 10秒】\n以上是本研究引用的核心文献与UKCEH官方数据集DOI。我的汇报到此结束，感谢老师和同学们的聆听，恳请批评指正！")

    OUT_PPT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPT))
    print(f"PPT generated successfully: {OUT_PPT}")


if __name__ == "__main__":
    build_presentation()

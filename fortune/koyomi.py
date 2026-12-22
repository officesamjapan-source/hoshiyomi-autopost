"""暦（こよみ）の計算。インターネットや外部サービスは使わず、計算だけで出す。

- 日の干支（四柱推命の「日柱」と同じ）
- 吉日：天赦日・一粒万倍日・己巳の日・巳の日・寅の日・甲子の日・天一天上
- 新月・満月、二十四節気

太陽と月の位置は簡易式（誤差は数分〜数十分）で計算する。
境目ぎりぎりの日だけ、暦の本と1日ずれることがありうる。
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEM_YOMI = ["きのえ", "きのと", "ひのえ", "ひのと", "つちのえ", "つちのと", "かのえ", "かのと", "みずのえ", "みずのと"]
BRANCH_YOMI = ["ね", "うし", "とら", "う", "たつ", "み", "うま", "ひつじ", "さる", "とり", "いぬ", "い"]

# 2000年1月1日は戊午（60干支の55番目＝0始まりで54）
_ANCHOR = date(2000, 1, 1)
_ANCHOR_INDEX = 54

# 二十四節気（太陽の黄経 0° = 春分 から 15° ごと）
SOLAR_TERMS = ["春分", "清明", "穀雨", "立夏", "小満", "芒種", "夏至", "小暑", "大暑", "立秋", "処暑", "白露",
               "秋分", "寒露", "霜降", "立冬", "小雪", "大雪", "冬至", "小寒", "大寒", "立春", "雨水", "啓蟄"]
_TERM_NOTE = {
    "立春": "暦の上で春が始まる日", "春分": "昼と夜の長さがほぼ同じになる日",
    "立夏": "暦の上で夏が始まる日", "夏至": "一年でいちばん昼が長い日",
    "立秋": "暦の上で秋が始まる日", "秋分": "昼と夜の長さがほぼ同じになる日",
    "立冬": "暦の上で冬が始まる日", "冬至": "一年でいちばん夜が長い日",
}

# 一粒万倍日：節月（0 = 立春〜、1 = 啓蟄〜 … 11 = 小寒〜）ごとの十二支
_ICHIRYU = {0: "丑午", 1: "酉寅", 2: "子卯", 3: "卯辰", 4: "巳午", 5: "酉午",
            6: "子未", 7: "卯申", 8: "酉午", 9: "酉戌", 10: "亥子", 11: "卯子"}
# 天赦日：季節（節月で判定）ごとの干支
_TENSHA = {0: "戊寅", 1: "戊寅", 2: "戊寅", 3: "甲午", 4: "甲午", 5: "甲午",
           6: "戊申", 7: "戊申", 8: "戊申", 9: "甲子", 10: "甲子", 11: "甲子"}


# ---------------- 干支 ----------------
def kanshi_index(day: date) -> int:
    return (_ANCHOR_INDEX + (day - _ANCHOR).days) % 60


def kanshi(day: date) -> tuple[str, str]:
    """(漢字, 読み) 例: ("癸巳", "みずのとみ")"""
    i = kanshi_index(day)
    return STEMS[i % 10] + BRANCHES[i % 12], STEM_YOMI[i % 10] + BRANCH_YOMI[i % 12]


# ---------------- 太陽と月の位置 ----------------
def _jd(dt: datetime) -> float:
    """ユリウス日（UTC）。"""
    dt = dt.astimezone(timezone.utc)
    return dt.timestamp() / 86400.0 + 2440587.5


def sun_longitude(dt: datetime) -> float:
    t = (_jd(dt) - 2451545.0) / 36525
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    m = math.radians(357.52911 + 35999.05029 * t - 0.0001537 * t * t)
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(m)
         + (0.019993 - 0.000101 * t) * math.sin(2 * m) + 0.000289 * math.sin(3 * m))
    omega = math.radians(125.04 - 1934.136 * t)
    return (l0 + c - 0.00569 - 0.00478 * math.sin(omega)) % 360


def moon_longitude(dt: datetime) -> float:
    t = (_jd(dt) - 2451545.0) / 36525
    lp = 218.3164477 + 481267.88123421 * t
    d = math.radians(297.8501921 + 445267.1114034 * t)
    m = math.radians(357.5291092 + 35999.0502909 * t)
    mp = math.radians(134.9633964 + 477198.8675055 * t)
    f = math.radians(93.2720950 + 483202.0175233 * t)
    lon = (lp + 6.288774 * math.sin(mp) + 1.274027 * math.sin(2 * d - mp) + 0.658314 * math.sin(2 * d)
           + 0.213618 * math.sin(2 * mp) - 0.185116 * math.sin(m) - 0.114332 * math.sin(2 * f)
           + 0.058793 * math.sin(2 * d - 2 * mp) + 0.057066 * math.sin(2 * d - m - mp)
           + 0.053322 * math.sin(2 * d + mp) + 0.045758 * math.sin(2 * d - m)
           - 0.040923 * math.sin(m - mp) - 0.034720 * math.sin(d) - 0.030383 * math.sin(m + mp))
    return lon % 360


def _day_bounds(day: date) -> tuple[datetime, datetime]:
    start = datetime(day.year, day.month, day.day, tzinfo=JST)
    return start, start + timedelta(days=1)


def setsu_month(day: date) -> int:
    """節月。0 = 寅月（立春〜）… 9 = 亥月（立冬〜）、10 = 子月（大雪〜）、11 = 丑月（小寒〜）。
    節入りの日は新しい月として数える（その日の終わりの太陽の位置で判定）。"""
    _, end = _day_bounds(day)
    return int(((sun_longitude(end) - 315) % 360) // 30)


def solar_term(day: date) -> str | None:
    """その日（日本時間）に二十四節気が始まるなら名前を返す。"""
    start, end = _day_bounds(day)
    a, b = sun_longitude(start), sun_longitude(end)
    if b < a:
        b += 360
    ka, kb = int(a // 15), int(b // 15)
    return SOLAR_TERMS[kb % 24] if kb != ka else None


def moon_phase(day: date) -> str | None:
    """その日（日本時間）に新月・満月の瞬間があれば "新月" / "満月"。"""
    start, end = _day_bounds(day)
    e1 = (moon_longitude(start) - sun_longitude(start)) % 360
    e2 = (moon_longitude(end) - sun_longitude(end)) % 360
    if e1 > 300 and e2 < 60:
        return "新月"
    if e1 < 180 <= e2:
        return "満月"
    return None


# ---------------- 旧暦と六曜 ----------------
ROKUYO = ["大安", "赤口", "先勝", "友引", "先負", "仏滅"]


def _new_moon_on_or_before(day: date) -> date:
    for back in range(0, 32):
        d = day - timedelta(days=back)
        if moon_phase(d) == "新月":
            return d
    raise RuntimeError("新月が見つかりません")


def _chuki_month(start: date) -> int | None:
    """旧暦の月（新月の日から次の新月の前日まで）に含まれる中気から、月の番号を出す。中気がなければ None（閏月）。"""
    for k in range(0, 31):
        d = start + timedelta(days=k)
        if k > 0 and moon_phase(d) == "新月":
            break
        term = solar_term(d)
        if term:
            idx = SOLAR_TERMS.index(term)
            if idx % 2 == 0:  # 中気（春分・穀雨・小満…冬至・大寒・雨水）
                return (idx // 2 + 1) % 12 + 1
    return None


def lunar_date(day: date) -> tuple[int, int, bool]:
    """旧暦の (月, 日, 閏月か)。簡易計算なので、新月や中気が日付の境目ぎりぎりの月は1日ずれることがある。"""
    start = _new_moon_on_or_before(day)
    month = _chuki_month(start)
    leap = month is None
    if leap:  # 閏月は前の月と同じ番号
        month = _chuki_month(_new_moon_on_or_before(start - timedelta(days=1))) or 1
    return month, (day - start).days + 1, leap


def rokuyo(day: date) -> str:
    """六曜（大安・赤口・先勝・友引・先負・仏滅）。旧暦の (月 + 日) を 6 で割った余りで決まる。"""
    month, d, _ = lunar_date(day)
    return ROKUYO[(month + d) % 6]


# ---------------- 年中行事（Threads のトレンドに出やすい日） ----------------
_GYOUJI = {
    (1, 1): ("元日", "一年の始まりの日"), (1, 7): ("七草", "七草がゆで一年の無病息災を願う日"),
    (1, 11): ("鏡開き", "お供えの鏡餅をいただいて、福を分けてもらう日"),
    (2, 14): ("バレンタイン", "想いを伝える日"), (3, 3): ("ひな祭り", "女の子の健やかな成長を願う日"),
    (5, 5): ("こどもの日", "端午の節句"), (7, 7): ("七夕", "願いごとを星に託す日"),
    (12, 24): ("クリスマスイブ", "大切な人を想う夜"), (12, 25): ("クリスマス", "大切な人を想う日"),
    (12, 31): ("大晦日", "一年を締めくくる日"),
}


def gyouji(day: date) -> tuple[str, str] | None:
    """その日の年中行事。節分（立春の前日）も含める。"""
    if solar_term(day + timedelta(days=1)) == "立春":
        return ("節分", "季節の分かれ目。鬼を払って福を呼び込む日")
    return _GYOUJI.get((day.month, day.day))


# ---------------- 吉日・暦のできごと ----------------
def events(day: date) -> list[tuple[str, str]]:
    """その日の暦のできごと（名前, ひと言）。大事なものから順に並べる。"""
    i = kanshi_index(day)
    kan, _ = kanshi(day)
    branch = BRANCHES[i % 12]
    sm = setsu_month(day)
    out: list[tuple[str, str]] = []
    if _TENSHA[sm] == kan:
        out.append(("天赦日", "暦の上でいちばんの吉日と言われる日"))
    if branch in _ICHIRYU[sm]:
        out.append(("一粒万倍日", "始めたことが大きく実ると言われる日"))
    if kan == "己巳":
        out.append(("己巳の日", "60日に一度の、弁財天さまの特別なご縁日"))
    elif branch == "巳":
        out.append(("巳の日", "弁財天さまのご縁日"))
    if branch == "寅":
        out.append(("寅の日", "金運招来の日と言われる日"))
    if kan == "甲子":
        out.append(("甲子の日", "60日に一度の、始まりの日"))
    phase = moon_phase(day)
    if phase == "新月":
        out.append(("新月", "新しい願いごとを始めるのにぴったりのタイミング"))
    elif phase == "満月":
        out.append(("満月", "感謝と手放しにぴったりのタイミング"))
    term = solar_term(day)
    if term:
        out.append((term, _TERM_NOTE.get(term, "季節の節目")))
    try:
        if rokuyo(day) == "大安":
            out.append(("大安", "何をするにも良いと言われる日"))
    except Exception:  # 六曜の計算に失敗しても、ほかの暦は出す
        pass
    if 29 <= i <= 44:  # 癸巳〜戊申の16日間
        out.append(("天一天上", "どの方角へ出かけても良いと言われる期間"))
    return out


def koyomi_line(day: date) -> str:
    """投稿に入れる1行。吉日があれば吉日、なければその日の干支。"""
    ev = events(day)
    if ev:
        names = "・".join(n for n, _ in ev[:3])
        return f"今日の暦：{names}（{ev[0][1]}）"
    kan, yomi = kanshi(day)
    return f"今日の干支：{kan}（{yomi}）"

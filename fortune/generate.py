"""今日の12星座ランキングを作る（テーマ: 総合運 / 恋愛運）。

順位は日付とテーマから決まる乱数で決定（同じ日・同じテーマなら何度実行しても同じ結果）。
文章は ANTHROPIC_API_KEY があれば Claude が書き、なければテンプレートで作る。
"""
from __future__ import annotations

import json
import os
import random
from datetime import date

SIGNS = [
    ("aries", "牡羊座", "♈"),
    ("taurus", "牡牛座", "♉"),
    ("gemini", "双子座", "♊"),
    ("cancer", "蟹座", "♋"),
    ("leo", "獅子座", "♌"),
    ("virgo", "乙女座", "♍"),
    ("libra", "天秤座", "♎"),
    ("scorpio", "蠍座", "♏"),
    ("sagittarius", "射手座", "♐"),
    ("capricorn", "山羊座", "♑"),
    ("aquarius", "水瓶座", "♒"),
    ("pisces", "魚座", "♓"),
]

THEMES = {
    "general": {
        "title": "今日の12星座ランキング",
        "theme_label": "今日のテーマ",
        "focus": "総合運",
        "default_theme": "星のメッセージを受け取って、すてきな一日を",
    },
    "love": {
        # 夜21時に投稿するので「今夜」
        "title": "今夜の恋愛運ランキング",
        "theme_label": "今夜のテーマ",
        "focus": "今夜の恋愛運（夜21時に読まれる。片思い中・恋人がいる・出会いを探している、どの人にも当てはまる助言にする）",
        "default_theme": "言葉にしない優しさが、ちゃんと伝わる夜",
    },
}

MODEL = "claude-opus-5-5"


def rank_signs(day: date, theme: str) -> list[tuple[str, str, str]]:
    """日付＋テーマ＋任意のソルトから順位を決める。"""
    salt = os.environ.get("RANKING_SALT") or "hoshiyomi-planet"
    rng = random.Random(f"{salt}-{theme}-{day.isoformat()}")
    order = SIGNS[:]
    rng.shuffle(order)
    return order


# ---------- テンプレート（API キーがないとき用） ----------
_TEMPLATES = {
    "general": {
        "high": [
            ("勘が冴えてる日よ。迷ったら最初に浮かんだほうを選びなさい", "最初の勘を信じて"),
            ("あんたの評価が上がる日。黙ってないで一言いいなさい", "黙らず一言"),
            ("いい知らせが来そうよ。眉間のしわ、伸ばしときなさい", "いい知らせの予感"),
            ("出会い運ありよ。今日はいつもと違う道で帰りなさい", "違う道で帰る"),
        ],
        "mid": [
            ("積み重ねが形になる日。焦らなくていいの、あんたのペースで", "自分のペースで"),
            ("机の上を片づけなさい。散らかってると運も迷子になるのよ", "まず片づけ"),
            ("今日は聞き役に回りなさい。人の話にヒントが落ちてるわ", "聞き役が吉"),
            ("午後から流れが良くなるわ。お昼にちょっといいもの食べなさい", "午後から好調"),
            ("寄り道しなさい。いつもの道に飽きた運が待ってるわよ", "寄り道に発見"),
            ("挨拶は丁寧にね。それだけで今日の運は守れるのよ", "挨拶が運を呼ぶ"),
        ],
        "low": [
            ("今日は無理しないで、早く帰って寝なさい。それも立派な仕事よ", "早く寝なさい"),
            ("うっかりに注意。送る前にもう一回読み直しなさい", "読み直しが吉"),
            ("言葉がとがりやすい日。言う前にひと呼吸おきなさい", "ひと呼吸おいて"),
        ],
    },
    "love": {
        "high": [
            ("距離が縮まる夜よ。今夜はあんたから一言送ってみなさい", "あんたから一言"),
            ("あんたの魅力がちゃんと伝わる夜。飾らなくていいのよ", "飾らない魅力"),
            ("ふとした連絡から恋が動くわ。通知、見逃さないで", "通知を見逃すな"),
            ("大事な人と心が通う夜。ありがとうは口に出しなさい", "ありがとうを口に"),
        ],
        "mid": [
            ("今夜は自然体が一番。笑ってるあんたがいちばん綺麗よ", "自然体が一番"),
            ("今夜は聞き役になりなさい。相手の本音がこぼれてくるわ", "聞けば本音が"),
            ("返事は短く、あったかく。長文は明日の朝に読み直してから", "短くあったかく"),
            ("今夜は自分磨き。お風呂でゆっくり、自分を甘やかしなさい", "自分を甘やかす夜"),
            ("友だちとのおしゃべりに、恋のヒントが落ちてるわよ", "おしゃべりにヒント"),
        ],
        "low": [
            ("すれ違いやすい夜。返事を急がないの、明日でも間に合うわ", "返事は明日でいい"),
            ("今夜は自分をいたわりなさい。流れは明日から変わるのよ", "自分をいたわって"),
            ("思い込みは毒よ。気になるなら、素直に聞いてみなさい", "素直に聞いて"),
        ],
    },
}
_DAY_THEMES = {
    "general": [
        "迷ってる時点で、答えはもう半分出てるのよ",
        "小さな一歩でいいの。明日の流れはそこから",
        "迷ったら、心が軽くなるほうを選びなさい",
        "あんたのペースが、いちばんの近道よ",
        "丁寧に過ごした日には、運がついてくるわ",
        "いつもの景色に、答えが落ちてることもあるの",
        "頑張りすぎないのも、運を整える仕事よ",
    ],
    "love": [
        "言わない優しさも、ちゃんと伝わってるわよ",
        "素直な一言が、距離を縮める夜",
        "自分を大事にできる子が、大事にされるのよ",
        "小さな勇気が、ときめきを連れてくる夜",
        "おやすみの一言で、心はあったまるの",
    ],
}
_ITEMS = ["ハンカチ", "手帳", "ミントガム", "腕時計", "観葉植物", "温かい紅茶",
          "イヤホン", "キーホルダー", "リップクリーム", "チョコレート", "ブックカバー", "折りたたみ傘"]
_COLORS = ["ラベンダー", "ネイビー", "ゴールド", "ミントグリーン", "コーラルピンク", "シルバー",
           "ホワイト", "ワインレッド", "スカイブルー", "ベージュ", "オレンジ", "ブラウン"]


def _template_texts(order, day: date, theme: str) -> dict:
    rng = random.Random(f"text-{theme}-{day.isoformat()}")
    items = rng.sample(_ITEMS, 12)
    colors = rng.sample(_COLORS, 12)
    # 同じ日に同じ文が重ならないよう、段階ごとにシャッフルして順に使う
    pools = {tier: rng.sample(lst, len(lst)) for tier, lst in _TEMPLATES[theme].items()}
    used = {tier: 0 for tier in pools}
    result = {}
    for i, (key, _, _) in enumerate(order):
        tier = "high" if i < 4 else ("mid" if i < 9 else "low")
        pool = pools[tier]
        message, short = pool[used[tier] % len(pool)]
        used[tier] += 1
        result[key] = {"message": message, "short": short,
                       "lucky_item": items[i], "lucky_color": colors[i]}
    return {"theme": rng.choice(_DAY_THEMES[theme]), "signs": result}


# ---------- Claude で文章を作る ----------
_SCHEMA = {
    "type": "object",
    "properties": {
        "theme": {"type": "string"},
        "signs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "key": {"type": "string"},
                    "message": {"type": "string"},
                    "short": {"type": "string"},
                    "lucky_item": {"type": "string"},
                    "lucky_color": {"type": "string"},
                },
                "required": ["key", "message", "short", "lucky_item", "lucky_color"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["theme", "signs"],
    "additionalProperties": False,
}


def _claude_texts(order, day: date, theme: str) -> dict:
    import anthropic

    client = anthropic.Anthropic()
    focus = THEMES[theme]["focus"]
    ranking = "\n".join(f"{i + 1}位: {name}（key={key}）" for i, (key, name, _) in enumerate(order))
    prompt = f"""あなたは「スナック天眼」のれいこママです。
50代の女性。辛口だけど、最後は必ず温かく背中を押す。一人称は「ママ」か「アタシ」、相手は「あんた」。
口調は「〜なさい」「〜のよ」「〜わよ」。方言は使わない。上品さは残し、下品な言葉や人を傷つける言い方はしない。
{day.year}年{day.month}月{day.day}日の12星座「{focus}」ランキングは次のとおりです（順位は確定済みなので変えないこと）。

{ranking}

各星座について、SNS投稿用に次を日本語で、ママの口調で書いてください。
- message: 今日の{focus}。30〜40文字。順位に合ったトーンで、下位でも前向きな助言で締める
- short: 画像用の一言。12文字以内
- lucky_item: ラッキーアイテム。8文字以内
- lucky_color: ラッキーカラー。8文字以内
- theme: 全体の今日のテーマ。25文字以内。ママのひとことのように

毎日読まれるので、ありきたりな定型句の繰り返しは避け、季節感（{day.month}月）を少し入れてください。
断定的な不安をあおる表現、健康・お金についての具体的な断言は避けてください。
自分の経歴・実績・体験談は作らない。「霊視」「視えた」は使わない。"""

    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": _SCHEMA}},
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"Claude の応答が完了しませんでした: stop_reason={response.stop_reason}")
    text = next(b.text for b in response.content if b.type == "text")
    data = json.loads(text)
    signs = {s["key"]: s for s in data["signs"]}
    missing = [key for key, _, _ in order if key not in signs]
    if missing:
        raise RuntimeError(f"Claude の応答に星座が足りません: {missing}")
    return {"theme": data["theme"], "signs": signs}


# ---------- お昼の「誕生月 TOP5」（Threads に文章だけで投稿） ----------
_MONTH_MESSAGES = [
    "思いがけないいい知らせが来るわよ", "人のご縁が運を運んでくる日", "勘で選んだほうが正解よ",
    "財布の中を整えなさい、巡りが変わるわ", "丁寧な言葉が幸運の鍵よ", "小さな挑戦が実を結ぶ日",
    "懐かしい人から便りが来そうよ", "笑ってなさい、それがお守りよ", "迷ったら心が軽いほうへ",
    "ほしかった答えが見つかる日", "頑張りがちゃんと認められるわ", "ふと始めたことが流れを変えるの",
]
_NOON_HOOKS = [
    "ここで手を止めたあんたへ", "お昼にひと息ついてる子へ", "今日もよく頑張ってる子へ",
    "この投稿が目に入ったあんたへ", "午後もうひと踏んばりの子へ",
]
_NOON_CALLS = [
    "受け取ったしるしに『🍶』をひとつ置いていきなさい",
    "この流れに乗りたい子は『🍶』をひとつ置いていきなさい",
    "読んだしるしに『🍶』を置いていって。ママ、ちゃんと見てるわよ",
]


def build_birthmonth(day: date) -> dict:
    """誕生月の TOP5。順位・言葉は日付から決まる（何度実行しても同じ）。"""
    salt = os.environ.get("RANKING_SALT") or "hoshiyomi-planet"
    rng = random.Random(f"{salt}-birthmonth-{day.isoformat()}")
    months = rng.sample(range(1, 13), 12)
    messages = rng.sample(_MONTH_MESSAGES, 5)
    return {
        "date": day.isoformat(), "kind": "birthmonth", "title": "運が味方する誕生月 TOP5",
        "source": "template",
        "hook": rng.choice(_NOON_HOOKS), "call": rng.choice(_NOON_CALLS),
        "ranking": [{"rank": i + 1, "month": m, "message": messages[i]} for i, m in enumerate(months[:5])],
    }


# ---------- 言霊と暦（2026年12月21日から Threads はランキングをやめて、この形にした） ----------
# 実績：短い言霊（2〜4行・案内なし）はいいね14〜70、ランキングは0〜1だった
KOTODAMA = {
    "kotodama": {"title": "朝の言霊", "focus": "人生・仕事・自分自身（朝7時に読まれる。今日を始める人の背中を押す）"},
    "kotodama_love": {"title": "夜の恋の言霊",
                      "focus": "恋愛・ご縁（夜21時に読まれる。片思い・恋人がいる・出会いを探している・別れた、どの人にも届く）"},
}
_KOTODAMA_SEEDS = {
    "kotodama": ["頑張れない日", "遠回り", "報われない努力", "人に合わせすぎる癖", "自分を責める夜", "始めるのが遅いという不安",
                 "比べてしまう気持ち", "休むこと", "続けること", "言いたいことを飲み込む", "年の瀬・季節の変わり目",
                 "迷っている時間", "小さな一歩", "人の機嫌", "自分を大事にすること"],
    "kotodama_love": ["既読のまま返事がない", "重いと思われたくない", "復縁したい気持ち", "片思いが長い", "連絡の頻度",
                      "比べてしまう元恋人", "好きな人に合わせすぎる", "出会いがない", "大事にされない恋",
                      "会いたい夜", "別れたあとの寂しさ", "素直になれない", "待つ恋"],
}
_KOTODAMA_TEMPLATES = {
    "kotodama": [
        "頑張れない日があったっていいのよ。\n止まってる間にも、根っこはちゃんと伸びてるんだから。",
        "遠回りした道は、無駄じゃないの。\nその道でしか拾えなかったものが、これからのあんたを支えるのよ。",
        "報われる人はね、運がいい人じゃないの。\n報われるまで、自分を見捨てなかった人よ。",
        "「もう遅い」と思った日が、いちばん早い始まりの日。\n暦は、あんたの年齢なんて数えてないわよ。",
        "人に合わせて疲れたなら、今日は自分に合わせなさい。\nそれも立派な仕事よ。",
        "比べる相手を間違えないの。\n比べていいのは、昨日のあんただけよ。",
    ],
    "kotodama_love": [
        "連絡が来ないことと、あんたの価値は関係ないの。\n待つ時間は、自分を磨く時間にしなさい。",
        "「重いと思われたくない」って我慢してる時点で、あんたは十分やさしいのよ。\n一回くらい、用件ひとつだけ送ってごらんなさい。",
        "大事にしてくれない人を、大事にしすぎないの。\nその分のやさしさは、まず自分に使いなさい。",
        "縁がなかったんじゃないの。\nもっと深い縁のために、道が空けられただけよ。",
        "会いたい夜は、会いたいって思っていいのよ。\n気持ちに嘘をつく夜のほうが、ずっと長いんだから。",
    ],
}
_KOTODAMA_SCHEMA = {
    "type": "object",
    "properties": {"text": {"type": "string"}},
    "required": ["text"],
    "additionalProperties": False,
}


def _claude_kotodama(day: date, theme: str, seed: str) -> str:
    import anthropic

    from . import koyomi

    ev = koyomi.events(day)
    koyomi_hint = ("／今日の暦：" + "・".join(n for n, _ in ev[:2])) if ev else ""
    focus = KOTODAMA[theme]["focus"]
    prompt = f"""あなたは「スナック天眼」のれいこママです。
50代の女性。辛口だけど、最後は必ず温かく背中を押す。一人称は「ママ」か「アタシ」、相手は「あんた」。
口調は「〜なさい」「〜のよ」「〜わよ」。方言は使わない。上品さは残し、下品な言葉や人を傷つける言い方はしない。

Threads に投稿する「言霊」を1つ書いてください。
- 日付：{day.year}年{day.month}月{day.day}日（季節感を少し入れてよい）{koyomi_hint}
- テーマ：{focus}
- 今日の切り口：{seed}

# 書き方
- 2〜4行、全体で40〜110文字。改行で区切る。読んだ人が「私のことだ」と感じて、保存したくなる一言にする
- 1行目で心をつかむ（逆説・言い切り・よくある思い込みをひっくり返す）。最後の行でそっと背中を押す
- 絵文字・ハッシュタグ・URL・宣伝・鑑定の勧誘は入れない
- 自分の経歴・実績・体験談は作らない。「霊視」「視えた」は使わない
- 不安をあおらない。健康・お金・法律について断定しない
- 有名な格言の言い換えだけにしない。ママ自身の言葉にする

text に本文だけを入れてください。"""

    client = anthropic.Anthropic()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": _KOTODAMA_SCHEMA}},
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"Claude の応答が完了しませんでした: stop_reason={response.stop_reason}")
    text = json.loads(next(b.text for b in response.content if b.type == "text"))["text"].strip()
    if not 20 <= len(text) <= 300:
        raise RuntimeError(f"言霊の長さがおかしい（{len(text)}字）")
    return text


def build_kotodama(day: date, theme: str) -> dict:
    """朝の言霊・夜の恋の言霊。文章だけ（画像なし）。3日に1回だけ、朝の投稿に無料診断の案内を付ける。"""
    salt = os.environ.get("RANKING_SALT") or "hoshiyomi-planet"
    rng = random.Random(f"{salt}-{theme}-{day.isoformat()}")
    seed = rng.choice(_KOTODAMA_SEEDS[theme])
    text, source = None, "template"
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            text = _claude_kotodama(day, theme, seed)
            source = "claude"
        except Exception as e:  # 文章生成に失敗しても投稿は止めない
            print(f"[warn] Claude での言霊作成に失敗したためテンプレートを使います: {e}")
    if text is None:
        text = rng.choice(_KOTODAMA_TEMPLATES[theme])
    return {
        "date": day.isoformat(), "kind": theme, "title": KOTODAMA[theme]["title"],
        "text": text, "source": source, "seed": seed,
        "with_guide": theme == "kotodama" and day.toordinal() % 3 == 0,
    }


# お昼の「暦のひとこと＋参加型（番号をコメント）」。テンプレートだけで作る（AIの費用なし）
_QUESTIONS = [
    ("来年いちばん流れを変えたいのは、どれ？", ["仕事", "お金", "恋・ご縁", "家族", "自分自身"]),
    ("いま、いちばんほしいのはどれ？", ["休み", "お金", "愛情", "自信", "時間"]),
    ("いまの自分に、いちばん近いのは？", ["走り続けてる", "立ち止まってる", "迷ってる", "整えてる"]),
    ("先に手放したいのは、どっち？", ["言いたいことを飲み込む癖", "人の機嫌を先回りして取る癖"]),
    ("いま、いちばん気になってる人は？", ["好きな人", "家族", "職場の人", "友だち", "自分自身"]),
    ("いちばん疲れてるのは、どこ？", ["体", "心", "人間関係", "お財布"]),
    ("いま、いちばん言ってほしい言葉は？",["よく頑張ったね", "大丈夫よ", "あんたは悪くない", "そのままでいいの"]),
]


def build_koyomi(day: date) -> dict:
    from . import koyomi

    salt = os.environ.get("RANKING_SALT") or "hoshiyomi-planet"
    rng = random.Random(f"{salt}-koyomi-{day.isoformat()}")
    ev = koyomi.events(day)
    if ev:
        names = "・".join(n for n, _ in ev[:2])
        why = f"今日は{names}。{ev[0][1]}よ。"
    else:
        kan, yomi = koyomi.kanshi(day)
        why = f"今日の干支は{kan}（{yomi}）。"
    question, options = rng.choice(_QUESTIONS)
    lines = [f"{day.month}/{day.day}（{'月火水木金土日'[day.weekday()]}）お昼のカウンターから", why, "",
             question]
    lines += [f"{i + 1} {o}" for i, o in enumerate(options)]
    lines += ["", "番号だけ置いていきなさい。ママがひと言返すわ🍶"]
    return {"date": day.isoformat(), "kind": "koyomi", "title": "お昼の暦", "source": "template",
            "text": "\n".join(lines)}


def build_fortune(day: date, theme: str = "general") -> dict:
    if theme == "birthmonth":
        return build_birthmonth(day)
    if theme in KOTODAMA:
        return build_kotodama(day, theme)
    if theme == "koyomi":
        return build_koyomi(day)
    if theme not in THEMES:
        raise ValueError(f"未対応のテーマ: {theme}（{', '.join(THEMES)} のどれか）")
    order = rank_signs(day, theme)
    texts = None
    source = "template"
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            texts = _claude_texts(order, day, theme)
            source = "claude"
        except Exception as e:  # 文章生成に失敗しても投稿は止めない
            print(f"[warn] Claude での文章生成に失敗したためテンプレートを使います: {e}")
    if texts is None:
        texts = _template_texts(order, day, theme)

    ranking = []
    for i, (key, name, symbol) in enumerate(order):
        t = texts["signs"][key]
        ranking.append({
            "rank": i + 1, "key": key, "name": name, "symbol": symbol,
            "message": t["message"], "short": t["short"],
            "lucky_item": t["lucky_item"], "lucky_color": t["lucky_color"],
        })
    return {
        "date": day.isoformat(), "kind": theme, "title": THEMES[theme]["title"],
        "theme_label": THEMES[theme]["theme_label"],
        "theme": texts["theme"], "source": source, "ranking": ranking,
    }

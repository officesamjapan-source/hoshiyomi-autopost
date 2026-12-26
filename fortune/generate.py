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
# AI を使わない（費用なし）ので、日付で順番に回す（同じ文が近い日に重ならないように）
_KOTODAMA_TEMPLATES = {
    "kotodama": [
        "頑張れない日があったっていいのよ。\n止まってる間にも、根っこはちゃんと伸びてるんだから。",
        "遠回りした道は、無駄じゃないの。\nその道でしか拾えなかったものが、これからのあんたを支えるのよ。",
        "報われる人はね、運がいい人じゃないの。\n報われるまで、自分を見捨てなかった人よ。",
        "人に合わせて疲れたなら、今日は自分に合わせなさい。\nそれも立派な仕事よ。",
        "比べる相手を間違えないの。\n比べていいのは、昨日のあんただけよ。",
        "全部うまくやろうとしなくていいの。\nひとつ丁寧にやれた日は、ちゃんと勝ちよ。",
        "「ちゃんとしなきゃ」が口ぐせの人ほど、もう十分ちゃんとしてるのよ。\n今日は少し肩の力を抜きなさい。",
        "嫌われないように生きると、自分に嫌われるわよ。\nたまには「いやです」って言っていいの。",
        "迷ってるってことは、どっちも大事ってこと。\n焦らなくていい、答えは顔を洗ってるうちに出るものよ。",
        "あんたが笑ってると、周りが楽になるの。\nだからまず、あんたが楽になりなさい。",
        "失くしたものを数える夜より、\n残ってるものを数える朝のほうが、運はよく回るのよ。",
        "誰かの期待に応える前に、\n自分の「こうしたい」を一回聞いてあげなさい。",
        "小さな一歩をバカにしないの。\n大きな一歩も、最初はみんな小さかったんだから。",
        "人の機嫌はあんたの責任じゃないのよ。\nあんたが守るのは、あんたの機嫌。",
        "休むのも、立派な前進よ。\n疲れた体で走っても、運は逃げていくだけ。",
        "今のしんどさは、器が大きくなってる途中の痛みよ。\nちゃんと、広がってるからね。",
        "言いたいことを飲み込んでばかりいると、心が胸やけするの。\nひとつだけ、やさしく言ってごらんなさい。",
        "続けてきたことは、裏切らないわよ。\nたとえ誰も見てなくても、暦はちゃんと見てる。",
        "「私なんて」は、今日でおしまい。\nその言葉、ママが預かっとくわ。",
        "朝が来たってことは、やり直していいってことよ。\n昨日の自分は、昨日に置いてきなさい。",
    ],
    "kotodama_love": [
        "連絡が来ないことと、あんたの価値は関係ないの。\n待つ時間は、自分を磨く時間にしなさい。",
        "「重いと思われたくない」って我慢してる時点で、あんたは十分やさしいのよ。\n一回くらい、用件ひとつだけ送ってごらんなさい。",
        "大事にしてくれない人を、大事にしすぎないの。\nその分のやさしさは、まず自分に使いなさい。",
        "縁がなかったんじゃないの。\nもっと深い縁のために、道が空けられただけよ。",
        "会いたい夜は、会いたいって思っていいのよ。\n気持ちに嘘をつく夜のほうが、ずっと長いんだから。",
        "追いかける恋に疲れたら、一回立ち止まりなさい。\n本物のご縁は、走らなくても隣に来るものよ。",
        "既読のままの画面を見つめる夜は、もう終わり。\nスマホを置いて、温かいお茶でも飲みなさい。",
        "あんたを不安にさせる人より、\nあんたを安心させる人を選びなさい。それが運のいい恋よ。",
        "好きな人に合わせすぎて、自分が消えてない？\nあんたらしさに惚れる人が、ちゃんといるのよ。",
        "忘れられない人がいるなら、無理に忘れなくていいの。\n思い出が、いつか笑い話になる日まで待ちなさい。",
        "素直になれない夜は、ひと言でいいのよ。\n「ありがとう」だけで、ご縁はちゃんとつながるから。",
        "出会いがないんじゃないの。\nまだ、あんたの良さに気づく人とすれ違ってないだけよ。",
        "恋の答えを急がないの。\n実がなるのに季節がいるように、ご縁にも時期があるのよ。",
        "大切にされたいなら、まず自分を大切に扱いなさい。\n人はね、あんたの扱い方を見て真似するのよ。",
        "寂しさで選んだ恋は、寂しさを連れてくるの。\n今夜は、ひとりの時間を味方にしなさい。",
        "「この人じゃなきゃ」って思うほど、少し距離をとりなさい。\n見えなかったものが見えてくるから。",
        "泣いた分だけ、次の恋はやさしくなれるのよ。\n今夜の涙は、無駄じゃないからね。",
        "ご縁は、追いかけると逃げて、整えると寄ってくるの。\nまずは今夜、ゆっくり眠りなさい。",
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
    """朝の言霊・夜の恋の言霊。写真を1枚付ける。3日に1回だけ、朝の投稿に無料診断の案内を付ける。"""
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
        pool = _KOTODAMA_TEMPLATES[theme]
        text = pool[day.toordinal() % len(pool)]
    return {
        "date": day.isoformat(), "kind": theme, "title": KOTODAMA[theme]["title"],
        "text": text, "source": source, "seed": seed,
        "with_guide": theme == "kotodama" and day.toordinal() % 3 == 0,
        "topic": "恋愛" if theme == "kotodama_love" else "言霊",
        "image": _photo("evening" if theme == "kotodama_love" else "morning", day),
    }


# 言霊・昼・夜の投稿に付ける縁起のいい画像（assets/engi/ から順番に使う）。
# 人物（れいこママ）の写真は使わない：占いの感じがなくなるため（2026年12月26日、本人の指示）。
# 朝・昼・夜で重ならないように分けてある。月の画像は実際の月と食い違うので入れない。
_DAILY_IMAGES = {
    "morning": ["hinode_01", "tensha_01", "ichiryu_01", "kaiun_01"],
    "noon": ["mi_01", "tora_01", "kinun_01"],
    "evening": ["en_01", "taian_01"],
}


def _photo(slot: str, day: date) -> str | None:
    """morning・noon・evening の画像を、日付で順番に選ぶ。なければ None（文章だけで投稿）。"""
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    files = [p for p in (f"{ENGI_DIR}/{n}.jpg" for n in _DAILY_IMAGES[slot]) if (root / p).exists()]
    return files[day.toordinal() % len(files)] if files else None

# お昼の参加型（番号をコメント）。悩みの場面から始める（2026年12月24日〜）。テンプレートだけで作る（AIの費用なし）
# （問いかけ, 選択肢, トピック）。日付で順番に回すので、同じものは28日後まで出ない
_QUESTIONS = [
    ("返信が来ない夜、あんたはどうする？",
     ["何度もスマホを見る", "寝たふりして起きてる", "もう一通送っちゃう", "「もういい」って強がる"], "恋愛"),
    ("仕事を辞めたいって思うの、いつ？",
     ["日曜の夜", "朝の支度中", "上司の顔を見たとき", "もう毎日"], "仕事"),
    ("「大丈夫？」って聞かれたら、なんて返す？",
     ["大丈夫って笑う", "話をそらす", "ちょっとだけ本音", "聞かれたら泣く"], "人間関係"),
    ("お金が貯まらない理由、正直どれ？",
     ["ストレスで買っちゃう", "付き合いが断れない", "そもそも足りない", "何に使ったか謎"], "お金"),
    ("好きな人の前で、ついやっちゃうのは？",
     ["興味ないふり", "尽くしすぎる", "試すようなことを言う", "黙っちゃう"], "恋愛"),
    ("眠れない夜、頭の中にいるのは誰？",
     ["好きな人", "職場の人", "家族", "昔の自分"], "人間関係"),
    ("頼まれごと、断れないのはなんで？",
     ["嫌われたくない", "断るのが面倒", "自分がやった方が早い", "断り方がわからない"], "人間関係"),
    ("別れたのに、まだやっちゃうことは？",
     ["SNSを見に行く", "写真を消せない", "夢に出てくる", "連絡先だけ残してる"], "恋愛"),
    ("職場でいちばんしんどいのは？",
     ["人間関係", "仕事の量", "評価されないこと", "先が見えないこと"], "仕事"),
    ("「いい人だね」って言われて、本音は？",
     ["うれしい", "都合がいいだけでしょ", "疲れてる", "それしか取り柄がない"], "人間関係"),
    ("給料日の夜、まず何する？",
     ["支払いで消える", "自分にご褒美", "とりあえず貯金", "見なかったことにする"], "お金"),
    ("恋が続かないとき、心当たりはどれ？",
     ["重くなっちゃう", "冷めるのが早い", "選ぶ相手がいつも同じ", "本音が言えない"], "恋愛"),
    ("家に帰って、最初にやることは？",
     ["ソファに倒れる", "スマホを見る", "家事の続き", "ひとりで深呼吸"], "日常"),
    ("イラッとしたとき、あんたはどのタイプ？",
     ["飲み込む", "顔に出る", "あとで爆発する", "寝て忘れる"], "人間関係"),
    ("「会いたい」って、言える？",
     ["すぐ言える", "向こうから言わせたい", "打って消す", "もう言う相手がいない"], "恋愛"),
    ("転職サイト、最後に開いたのは？",
     ["今日", "今週", "登録だけして放置", "考えたこともない"], "仕事"),
    ("親からの電話、正直どう？",
     ["うれしい", "出る前にため息", "あとでかけ直す", "しばらく話してない"], "家族"),
    ("人と比べて落ち込むの、どんなとき？",
     ["SNSを見たとき", "友だちの結婚や出産", "同期の出世", "鏡を見たとき"], "日常"),
    ("つい財布がゆるむのは、どれ？",
     ["推し", "食べもの", "服や美容", "人へのプレゼント"], "お金"),
    ("好きな人の「忙しい」、どう受け取る？",
     ["信じて待つ", "他にいるのかと疑う", "私も忙しいって返す", "もう冷めた"], "恋愛"),
    ("泣きたいとき、どこで泣く？",
     ["お風呂", "布団の中", "車の中", "泣けなくなった"], "日常"),
    ("がんばりすぎのサイン、最初に出るのは？",
     ["肌", "眠り", "食欲", "人への当たりがきつくなる"], "日常"),
    ("友だちの幸せ、心から喜べる？",
     ["喜べる", "ちょっとチクッとする", "余裕がある日だけ", "いまは距離を置いてる"], "人間関係"),
    ("次に恋するなら、どんな人がいい？",
     ["安心できる人", "ドキドキする人", "ちゃんと言葉にする人", "恋はしばらくお休み"], "恋愛"),
    ("月曜の朝の自分に、点数をつけるなら？",
     ["起きただけで満点", "半分くらい", "赤点", "採点する元気もない"], "仕事"),
    ("「ごめんね」と「ありがとう」、よく言うのは？",
     ["ごめんね", "ありがとう", "どっちも言えてない", "言われる方が多い"], "人間関係"),
    ("いま、いちばん言ってほしい言葉は？",
     ["よく頑張ったね", "大丈夫よ", "あんたは悪くない", "そのままでいいの"], "日常"),
    ("いま、ひとつだけ手放せるなら？",
     ["いまの仕事", "あの人への気持ち", "人の目を気にする癖", "昔の後悔"], "日常"),
]


def build_koyomi(day: date) -> dict:
    from . import koyomi

    question, options, topic = _QUESTIONS[day.toordinal() % len(_QUESTIONS)]
    lines = [question]
    lines += [f"{i + 1} {o}" for i, o in enumerate(options)]
    ev = koyomi.events(day)
    if ev:  # 吉日・行事の日だけ、暦のひとことを添える
        lines += ["", f"今日は{'・'.join(n for n, _ in ev[:2])}よ。"]
    lines += ["", "番号だけ置いていきなさい。ママがひと言返すわ🍶"]
    return {"date": day.isoformat(), "kind": "koyomi", "title": "お昼の番号コメント", "source": "template",
            "text": "\n".join(lines), "topic": topic, "image": _photo("noon", day)}

# ---------- 朝の縁起投稿（2026年12月23日〜） ----------
# 伸びている占いアカウントの型：その日の暦・行事 ＋ 縁起のいい画像 ＋ 短い言い切り ＋ コメントで参加。
# 根拠のない約束（「30分以内にいいことが起こる」など）は書かない。「〜と言われる日」「縁起をおすそ分け」まで。
# 画像は Gemini で作りためたもの（assets/engi/）。AI の費用はかからない。
ENGI_DIR = "assets/engi"

# 暦のできごと → 画像の種類（assets/engi/<種類>_NN.jpg / .gif）
_ENGI_IMAGE = {
    "天赦日": "tensha", "一粒万倍日": "ichiryu", "己巳の日": "mi|kinun", "巳の日": "mi|kinun", "寅の日": "tora|kinun",
    "甲子の日": "hinode", "新月": "shingetsu", "満月": "mangetsu", "大安": "taian",
    "元日": "hinode", "七草": "fuyu", "鏡開き": "kaiun", "節分": "fuyu", "バレンタイン": "en",
    "ひな祭り": "taian", "こどもの日": "kaiun", "七夕": "shingetsu", "クリスマスイブ": "en",
    "クリスマス": "en", "大晦日": "hinode",
}

# コメントで参加してもらう一言（ママの口調。「いいねして」とだけ頼む形にはしない）
_ENGI_CALLS = [
    "受け取る人は「🍶」をひとつ置いていきなさい。\nママがご縁をおすそ分けしたげる。",
    "この流れに乗りたい人は、「乗った」ってひと言置いていきなさい。",
    "「受け取りました」って書いた人から、運は動き出すのよ。",
    "あんたの願いごと、ひと言だけ置いていきなさい。ママが読んでおくわ。",
    "今日のお守りがわりに、保存しときなさい。\n「🍶」を置いてくれたら、ママがひと言返すわ。",
]

# できごとごとの本文（{note} にひと言の説明が入る）
_ENGI_BODIES = {
    "天赦日": ["暦の上でいちばんの吉日って言われてる日よ。\n始めたいことがあるなら、今日がいちばん。",
               "天がすべてを赦す日。\n昨日までの失敗は、今日で帳消しにしていいのよ。"],
    "一粒万倍日": ["一粒のもみが、万倍の稲穂になる日。\n今日まいた種は、大きく実るって言われてるわ。",
                 "始めたことが万倍になって返ってくる日。\n小さくていいから、ひとつ始めなさい。"],
    "己巳の日": ["60日に一度の、弁財天さまの特別なご縁日。\nお財布を整えるなら今日よ。"],
    "巳の日": ["弁財天さまのご縁日。\n金運と芸事のご縁を、そっといただきなさい。",
               "白蛇は、弁財天さまのお使いって言われてるの。\n今日はお金のことを、やさしく整える日よ。"],
    "寅の日": ["金運招来の日。\n虎は千里を行って千里を帰るって言うでしょ。出したお金が戻ってくる日よ。"],
    "甲子の日": ["60日に一度の、始まりの日。\n新しいことを始めるのにちょうどいいわ。"],
    "新月": ["新しい願いごとを始める夜。\n欲しいものじゃなくて、なりたい自分を決めなさい。"],
    "満月": ["満ちた月は、手放しの合図。\nもう要らないもの、今夜ひとつ置いていきなさい。"],
    "大安": ["何をするにも良いって言われてる日。\n迷ってたこと、今日は一歩だけ進めなさい。"],
}
_ENGI_DEFAULT = ["{note}。\n今日の流れに、そっと乗っていきなさい。"]


def _engi_media(kind: str, rng: random.Random, use_video: bool) -> tuple[str | None, str | None]:
    """(画像のパス, 動画の元GIFのパス)。assets/engi にあるものから選ぶ。"""
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent / ENGI_DIR
    kinds = kind.split("|")  # "mi|kinun" のように複数の種類から選べる

    def pick(ext: str) -> list:
        return sorted(p for k in kinds for p in root.glob(f"{k}_*.{ext}"))

    if use_video:
        gifs = pick("gif") or sorted(root.glob("*.gif"))
        if gifs:
            return None, f"{ENGI_DIR}/{rng.choice(gifs).name}"
    jpgs = pick("jpg") or sorted(root.glob("kaiun_*.jpg")) or sorted(root.glob("*.jpg"))
    return (f"{ENGI_DIR}/{rng.choice(jpgs).name}" if jpgs else None), None


def build_engi(day: date) -> dict:
    """朝の縁起投稿。暦のできごと・年中行事がある日だけ。ない日は朝の言霊にする。"""
    from . import koyomi

    gy = koyomi.gyouji(day)
    ev = ([gy] if gy else []) + koyomi.events(day)
    ev = [e for e in ev if e[0] != "天一天上"]  # 16日間続くので主役にしない
    if not ev:
        return build_kotodama(day, "kotodama")
    salt = os.environ.get("RANKING_SALT") or "hoshiyomi-planet"
    rng = random.Random(f"{salt}-engi-{day.isoformat()}")
    main_name, note = ev[0]
    names = "と".join(n for n, _ in ev[:2])
    head = f"今日は{names}が重なる日。" if len(ev) >= 2 else f"今日は{main_name}。"
    bodies = _ENGI_BODIES.get(main_name) or [b.format(note=note) for b in _ENGI_DEFAULT]
    body = bodies[day.toordinal() % len(bodies)]
    call = _ENGI_CALLS[day.toordinal() % len(_ENGI_CALLS)]
    text = f"{head}\n{body}\n\n{call}"
    # 動画（GIF から作る）は週に1回くらい
    default_kind = "fuyu|hinode" if day.month in (12, 1, 2) else "hinode|kaiun"  # 二十四節気など
    image, video_src = _engi_media(_ENGI_IMAGE.get(main_name, default_kind), rng,
                                   use_video=day.toordinal() % 7 == 0)
    return {
        "date": day.isoformat(), "kind": "engi", "title": "朝の縁起", "source": "template",
        "text": text, "image": image, "video_src": video_src, "topic": main_name,
        "with_guide": day.toordinal() % 3 == 0,
    }


# ---------- 日付を決めて作った投稿（2026年12月27日〜） ----------
# assets/plan/posts.json に、日付・枠（morning/noon/evening）ごとの文・画像・トピック・答えが入っている。
# その日の分があればそれを出し、なければ今までの投稿（縁起・番号コメント・恋の言霊）に戻る。
PLAN_FILE = "assets/plan/posts.json"
_PLAN_SLOTS = {"engi": "morning", "koyomi": "noon", "kotodama_love": "evening"}


def load_plan() -> list[dict]:
    from pathlib import Path

    path = Path(__file__).resolve().parent.parent / PLAN_FILE
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    except Exception as e:  # 読めなくても、いつもの投稿・返信は止めない
        print(f"[warn] {PLAN_FILE} を読めません: {e}")
        return []


def build_planned(day: date, theme: str) -> dict | None:
    slot = _PLAN_SLOTS.get(theme)
    for p in load_plan() if slot else []:
        if p["date"] == day.isoformat() and p["slot"] == slot:
            return {"date": p["date"], "kind": "plan", "title": p["title"], "source": "plan",
                    "text": p["text"], "answer": p.get("answer"), "topic": p["topic"], "image": p["image"]}
    return None


def build_fortune(day: date, theme: str = "general") -> dict:
    planned = build_planned(day, theme)
    if planned:
        return planned
    if theme == "engi":
        return build_engi(day)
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

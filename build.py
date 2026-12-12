from fontTools.ttLib import TTFont
import fontTools.subset as subset
import copy

HIRAGANA_TO_KATAKANA = {"ぁ":"ァ","あ":"ア","ぃ":"ィ","い":"イ","ぅ":"ゥ","う":"ウ","ぇ":"ェ","え":"エ","ぉ":"ォ","お":"オ","か":"カ","が":"ガ","き":"キ","ぎ":"ギ","く":"ク","ぐ":"グ","け":"ケ","げ":"ゲ","こ":"コ","ご":"ゴ","さ":"サ","ざ":"ザ","し":"シ","じ":"ジ","す":"ス","ず":"ズ","せ":"セ","ぜ":"ゼ","そ":"ソ","ぞ":"ゾ","た":"タ","だ":"ダ","ち":"チ","ぢ":"ヂ","っ":"ッ","つ":"ツ","づ":"ヅ","て":"テ","で":"デ","と":"ト","ど":"ド","な":"ナ","に":"ニ","ぬ":"ヌ","ね":"ネ","の":"ノ","は":"ハ","ば":"バ","ぱ":"パ","ひ":"ヒ","び":"ビ","ぴ":"ピ","ふ":"フ","ぶ":"ブ","ぷ":"プ","へ":"ヘ","べ":"ベ","ぺ":"ペ","ほ":"ホ","ぼ":"ボ","ぽ":"ポ","ま":"マ","み":"ミ","む":"ム","め":"メ","も":"モ","ゃ":"ャ","や":"ヤ","ゅ":"ュ","ゆ":"ユ","ょ":"ョ","よ":"ヨ","ら":"ラ","り":"リ","る":"ル","れ":"レ","ろ":"ロ","ゎ":"ヮ","わ":"ワ","ゐ":"ヰ","ゑ":"ヱ","を":"ヲ","ん":"ン","ゔ":"ヴ","ゕ":"ヵ","ゖ":"ヶ"} # fmt: skip
FONTS = {
    "src/NotoSansJP-VariableFont_wght.ttf": "out/NotoSansJPAllKatakana.ttf",
    "src/YujiSyuku-Regular.ttf": "out/YujiSyukuAllKatakana.ttf",
    "src/KleeOne-Regular.ttf": "out/KleeOneAllKatakana.ttf",
    "src/WDXLLubrifontJPN-Regular.ttf": "out/WDXLLubrifontJPNAllKatakana.ttf",
    "src/851tegaki_zatsu_normal_0883.ttf": "out/851TegakiZatsuAllKatakana.ttf"
}
NAME_REPLACEMENTS = {
    "Noto Sans JP": "Noto Sans JP All Katakana",
    "NotoSansJP": "NotoSansJPAllKatakana",
    "Yuji Syuku": "Yuji Syuku All Katakana",
    "YujiSyuku": "YujiSyukuAllKatakana",
    "WDXL Lubrifont JP N": "WDXL Lubrifont JP N All Katakana",
    "WDXLLubrifontJPN": "WDXLLubrifontJPNAllKatakana",
    "851tegakizatsu": "851tegakizatsuAllKatakana"
}


def glyph_name(glyph: str) -> str:
    return f"uni{hex(ord(glyph))[2:].upper()}"


def handle(source: str, dest: str):
    font = TTFont(source)
    glyf, gvar, name, hmtx = font["glyf"], font.get("gvar"), font["name"], font["hmtx"]
    cmap = font.getBestCmap()
    if not cmap:
        raise ValueError("No cmap")

    wanted_glyphs = set()
    for hiragana, katakana in HIRAGANA_TO_KATAKANA.items():
        ghiragana = cmap.get(ord(hiragana))
        gkatakana = cmap.get(ord(katakana))
        if ghiragana is None or gkatakana is None:
            continue
        wanted_glyphs.add(ghiragana)
        glyf[ghiragana] = copy.deepcopy(glyf[gkatakana])
        if gvar is not None:
            gvar.variations[ghiragana] = copy.deepcopy(gvar.variations[gkatakana])
        hmtx.metrics[ghiragana] = hmtx.metrics[gkatakana]

    subsetter = subset.Subsetter(subset.Options(drop_tables=["BASE", "GSUB"]))
    subsetter.populate(glyphs={*wanted_glyphs})
    subsetter.subset(font)

    for name_record in name.names:
        for original, replacement in NAME_REPLACEMENTS.items():
            name_record.string = name_record.string.replace(
                original.encode("utf-16-be"),
                replacement.encode("utf-16-be"),
            )

    font.save(dest)


def main():
    for source, dest in FONTS.items():
        handle(source, dest)


if __name__ == "__main__":
    main()

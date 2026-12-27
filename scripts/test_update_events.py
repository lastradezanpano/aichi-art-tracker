#!/usr/bin/env python3
"""update_events.py のコラボカフェ.com 読み取りの確認(通信なし)。

実行: python scripts/test_update_events.py
見出し・会場・期間は、実際の記事(2026-11〜12月)の開催概要表から必要な行だけを写したもの。
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_events as ue  # noqa: E402


def make_table(caption: str, rows: list[tuple[str, str]]) -> str:
    cap = f"<caption>{caption}</caption>" if caption else ""
    return cap + "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)


def resolve(article: str, caption: str, venue: str, period: str, *, venue_key: str = "会場",
            headings: tuple[str, ...] = (), extra: tuple[tuple[str, str], ...] = ()) -> dict | None:
    item = {"title": article, "url": "https://example.com/", "list_category": "", "headings": list(headings)}
    return ue.resolve_collabo_table(
        make_table(caption, [("開催期間", period), (venue_key, venue), *extra]), item)


class CollaboTitle(unittest.TestCase):
    def test_region_caption_uses_article_title(self):
        e = resolve("WIND BREAKER × 洒落CAFE 2月5日より3都市で開催!", "愛知・名古屋",
                    "洒落CAFE 名古屋セントラルパーク店", "2027年2月19日〜2月28日", venue_key="店舗",
                    headings=("WIND BREAKER DARK STYLE CAFEの開催概要",),
                    extra=(("場所", "愛知県名古屋市中区錦3-15-13先 セントラルパーク地下街"),))
        self.assertEqual((e["title"], e["venue"], e["city"], e["date"], e["dateEnd"]),
                         ("WIND BREAKER × 洒落CAFE", "洒落CAFE 名古屋セントラルパーク店", "名古屋市",
                          "2027-02-19", "2027-02-28"))
        e = resolve("シンフォギアXV × 洒落CAFE 1月22日より3都市で開催!", "愛知・名古屋",
                    "洒落CAFE 名古屋セントラルパーク店", "2027年3月19日〜3月23日", venue_key="店舗")
        self.assertEqual(e["title"], "シンフォギアXV × 洒落CAFE")

    def test_other_region_table_is_not_taken_as_nagoya(self):
        self.assertIsNone(resolve("作品A カフェ in 名古屋・大阪 1月7日より開催!", "大阪・心斎橋",
                                  "洒落CAFE 心斎橋BIGSTEP店", "2027年2月5日〜2月14日", venue_key="店舗"))
        # 作品名が都道府県名で始まるだけなら除外しない
        self.assertIsNotNone(resolve("東京リベンジャーズ ストア in 名古屋 1月7日より開催!",
                                     "東京リベンジャーズ POP UP STORE", "栄ロフト", "2027年2月5日〜2月14日"))

    def test_partial_offer_goes_to_review(self):
        for article, caption, venue in (
            ("リコリコ × JR東海 推し旅 新ビジュアル解禁! 12月23日開始!", "第2弾期間 ノベルティ引換",
             "オアシス21iセンター(名古屋・栄)"),
            ("おねがいアイプリ × 洒落CAFE 12月7日より3都市で順次開催!", "Anique Shop web販売概要", "名古屋PARCO"),
            ("作品A × 洒落CAFE 1月7日より名古屋で開催!", "作品A × 洒落CAFE 来店予約", "名古屋PARCO"),
        ):
            with self.subTest(caption), self.assertRaises(ue.NeedsReview):
                resolve(article, caption, venue, "2026年12月23日〜2027年2月22日",
                        headings=("第2弾期間のノベルティはオアシス21iセンターで引換",))

    def test_event_caption_is_kept(self):
        # (記事のタイトル, 表の見出し, 掲載していた名前)
        cases = [
            ("シティーハンター ポップアップストア in 名古屋 1月7日より開催!",
             "CITY HUNTER POP UP STORE -Midnight Rendezvous- in 愛知 開催概要",
             "CITY HUNTER POP UP STORE -Midnight Rendezvous- in 愛知"),
            ("SideM ドラスタ × HUB 1月21日よりコラボ開催!", "", "SideM ドラスタ × HUB"),
            ("リボーン チョコミントコーデ POP UP in ロフト 1月13日より開催!",
             "TVアニメ『家庭教師ヒットマンREBORN!』 POP UP SHOP in ロフト 開催概要",
             "TVアニメ『家庭教師ヒットマンREBORN!』 POP UP SHOP in ロフト"),
            ("フリーレン × いらすとや・大川ぶくぶ フェア 12月29日より開催!",
             "葬送のフリーレン ビックカメラ&アニメガ×ソフマップ 先行販売フェア",
             "葬送のフリーレン ビックカメラ&アニメガ×ソフマップ 先行販売フェア"),
            ("第五人格 × スイパラ 1月28日より荘園告白シーズン2027開催!", "", "第五人格 × スイパラ"),
            ("コミックガルド 10周年 ストア in ゲーマーズ 12月19日より開催!",
             "コミックガルド10周年記念 ポップアップストア", "コミックガルド10周年記念 ポップアップストア"),
            ("可哀想に! ギラギラサーカス団 POP UP in 3会場 1月8日より開催!",
             "可哀想に!ギラギラサーカス団 in VILLAGE VANGUARD", "可哀想に!ギラギラサーカス団 in VILLAGE VANGUARD"),
            ("進撃の巨人 再響 POP UP SHOP in TSUTAYA 12月23日より開催!",
             "TVアニメ『進撃の巨人』 POP UP SHOP 再響 by WIT STUDIO", "TVアニメ『進撃の巨人』 POP UP SHOP 再響 by WIT STUDIO"),
            ("back number ポップアップストア in 5会場 12月16日より開催!",
             "back number POP-UP STORE “Grateful Yesterdays”", "back number POP-UP STORE “Grateful Yesterdays”"),
        ]
        headings = ("「CITY HUNTER POP UP STORE -Midnight Rendezvous-」は1月7日より名古屋で開催!",
                    "「TVアニメ『家庭教師ヒットマンREBORN!』 POP UP SHOP in ロフト」の内容")
        for article, caption, expected in cases:
            with self.subTest(expected):
                e = resolve(article, caption, "名古屋PARCO", "2027年1月7日〜2月7日", headings=headings)
                self.assertEqual(e["title"], expected)

    def test_article_title_tail_is_removed(self):
        for raw, expected in (
            ("Lamento フェア ラブラブラメント学園 in アニメイト 4月10日開催!", "Lamento フェア ラブラブラメント学園 in アニメイト"),
            ("黒執事 20周年 グラッテ アニメイト12店舗で12月14日より開催!", "黒執事 20周年 グラッテ アニメイト12店舗"),
            ("僕のヒーローアカデミア 原画展 in 名古屋 2027年4月24日より開催!", "僕のヒーローアカデミア 原画展 in 名古屋"),
        ):
            self.assertEqual(ue.tidy_collabo_title(raw), expected)


class CollaboVenue(unittest.TestCase):
    PERIOD = "2027年1月15日～1月24日"

    def venue(self, article, caption, venue):
        return resolve(article, caption, venue, self.PERIOD)["venue"]

    def test_chain_name_is_completed(self):
        self.assertEqual(self.venue(
            "Identity V Elegant Easter Garden in アニメイト 4月24日より開催!",
            "「Identity V Elegant Easter Garden オンリーショップ in アニメイト」開催概要",
            "【東京/池袋】池袋本店(オンリーショップ会場)<br>【愛知/名古屋】名古屋店<br>【東京/秋葉原】秋葉原店"),
            "アニメイト名古屋店")
        self.assertEqual(self.venue(
            "Lamento フェア ラブラブラメント学園 in アニメイト 4月10日開催!",
            "『Lamento -BEYOND THE VOID-』フェア2027 ～ラブラブラメント学園～開催概要",
            "【東京/池袋】池袋本店<br>【愛知/名古屋】名古屋店<br>【オンライン】アニメイト通販"), "アニメイト名古屋店")
        self.assertEqual(self.venue(
            "桃源暗鬼 ヴァンパイア POP UP in タワレコ 1月15日より開催!",
            "「桃源暗鬼 POP UP SHOP IN TOWER RECORDS Vol.2」開催概要",
            "【東京/渋谷】渋谷店<br>【名古屋/栄】名古屋パルコ店<br>【福岡/博多】アミュプラザ博多店"),
            "TOWER RECORDS 名古屋パルコ店")
        self.assertEqual(self.venue(
            "ヨルムンガンド20周年 × HUB コラボ in 4店舗 1月8日より開催!", "「ヨルムンガンド × HUB」コラボ開催概要",
            "【東京/新橋】新橋銀座口店<br>【名古屋/名駅】名駅四丁目店"), "HUB 名駅四丁目店")
        e = resolve("学マス スチームパンク POP UP in 5都市 12月24日より開催!",
                    "「学園アイドルマスター」ポップアップストア 2026 ～Gearbeat Concerto～開催概要",
                    "アイドルマスター オフィシャルショップ<br>【宮城/仙台】仙台店<br>【愛知/名古屋】名古屋駅前店", self.PERIOD,
                    headings=("「学園アイドルマスター」ポップアップストア 2026 ～Gearbeat Concerto～の内容",))
        self.assertEqual((e["title"], e["venue"]), ("学園アイドルマスター ポップアップストア 2026 ～Gearbeat Concerto～",
                                                    "アイドルマスター オフィシャルショップ 名古屋駅前店"))

    def test_unknown_or_ambiguous_chain_goes_to_review(self):
        for article, venue in (
            ("作品A ストア in 5都市 1月8日より開催!", "【東京】渋谷店<br>【愛知】名古屋店"),
            ("作品A × グラッテ アニメイトで1月8日より開催!", "【東京】池袋本店<br>【愛知】名古屋店"),
            ("作品A × スイパラ 1月8日より開催!", "【東京】新宿東口店<br>【愛知】名古屋パルコ店"),
            ("作品A ストア in アニメイト 1月8日より開催!", "【東京】池袋<br>【愛知】名古屋会場"),
        ):
            with self.subTest(article), self.assertRaises(ue.NeedsReview):
                resolve(article, "", venue, self.PERIOD)

    def test_name_line_before_address(self):
        self.assertEqual(self.venue(
            "シティーハンター ポップアップストア in 名古屋 1月7日より開催!", "",
            "TSUTAYA いまじん白揚ルビットタウン戸田店<br>(愛知県名古屋市中川区戸田明正2-110)"),
            "TSUTAYA いまじん白揚ルビットタウン戸田店")
        for venue in ("(愛知県名古屋市中川区戸田明正2-110)",
                      "〒460-0003 愛知県名古屋市中区錦3丁目19-21 安心お宿 Nagoya Man&amp;Woman 名古屋栄店1F"):
            with self.subTest(venue), self.assertRaises(ue.NeedsReview):
                resolve("作品A ストア in 名古屋 1月7日より開催!", "", venue, self.PERIOD)

    def test_full_names_are_unchanged(self):
        for venue in ("アニメイト名古屋店", "ジーストア名古屋", "松坂屋名古屋店", "栄ロフト", "名古屋PARCO 西館", "ハンズ 名古屋店",
                      "三省堂書店 名古屋本店", "TSUTAYA BOOKSTORE 則武新町", "名古屋グローバルゲート", "HUB名古屋栄錦通り店",
                      "THE GUEST CAFE BY PARCO 名古屋PARCO店", "COLLABO PARADISE 名古屋パルコ店(愛知)", "松坂屋名古屋店 南館8階",
                      "ジェイアール名古屋タカシマヤ", "アニメガ×ソフマップ名古屋駅西店", "丸善 名古屋本店", "栄ロフト 6階 バラエティ雑貨売場",
                      "名古屋コンベンションホール 4階", "金山南ビル美術館棟", "名古屋栄三越 3階 特設会場", "名古屋市美術館"):
            with self.subTest(venue):
                self.assertEqual(self.venue("作品A ストア in 名古屋 1月7日より開催!", "", "【愛知】" + venue), venue)


class CollaboCity(unittest.TestCase):
    def test_city(self):
        for text, expected in (("愛知 ヴィレッジヴァンガード mozo ワンダーシティ店", "名古屋市"), ("愛知 イオンモール大高", "名古屋市"),
                               ("愛知 イオンモール岡崎", "岡崎市"), ("愛知 JR東海 特設会場", ""), ("愛知 謎の施設", "")):
            self.assertEqual(ue.guess_city(text), expected)

    def test_city_from_address_in_table(self):
        e = resolve("作品A ストア in 愛知 1月7日より開催!", "", "【愛知】とある会館", "2027年1月7日〜2月7日",
                    extra=(("住所", "愛知県愛知郡東郷町春木1-1"),))
        self.assertEqual(e["city"], "東郷町")

    def test_unknown_city_goes_to_review(self):
        with self.assertRaises(ue.NeedsReview):
            resolve("作品A ストア in 愛知 1月7日より開催!", "", "【愛知】とある会館", "2027年1月7日〜2月7日")


if __name__ == "__main__":
    unittest.main()

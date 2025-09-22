from balatro_clone.domain.card import Card, Hand, Rank, Suit
from balatro_clone.domain.scoring import (
    FlushPattern,
    FourOfAKindPattern,
    FullHousePattern,
    HighCardPattern,
    PairPattern,
    PokerHandScorer,
    StraightFlushPattern,
    StraightPattern,
    ThreeOfAKindPattern,
    TwoPairPattern,
)


def make_card(identifier: str, value: int, suit: str) -> Card:
    return Card(id=identifier, rank=Rank(value=value, label=str(value)), suit=Suit(label=suit))


def build_scorer() -> PokerHandScorer:
    patterns = [
        StraightFlushPattern(),
        FourOfAKindPattern(),
        FullHousePattern(),
        FlushPattern(),
        StraightPattern(),
        ThreeOfAKindPattern(),
        TwoPairPattern(),
        PairPattern(),
        HighCardPattern(),
    ]
    return PokerHandScorer(patterns=patterns)


def test_high_card_scoring_returns_highest_rank():
    cards = [
        make_card("card-1", 5, "Hearts"),
        make_card("card-2", 9, "Clubs"),
        make_card("card-3", 7, "Spades"),
    ]
    hand = Hand(cards)
    scorer = build_scorer()

    breakdown = scorer.score(hand)

    assert breakdown.chips == 9
    assert breakdown.multiplier == 1
    assert breakdown.pattern == "High Card"
    assert breakdown.base_bonus == 0
    assert breakdown.total() == 9
    assert breakdown.details["high_card"] == 9
    assert breakdown.components == [9]


def test_pair_pattern_scores_highest_pair():
    hand = Hand(
        [
            make_card("c1", 5, "Hearts"),
            make_card("c2", 5, "Clubs"),
            make_card("c3", 9, "Spades"),
            make_card("c4", 11, "Diamonds"),
            make_card("c5", 7, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Pair"
    assert breakdown.multiplier == 2
    assert breakdown.base_bonus == 10
    assert breakdown.details["pair"] == 5
    assert breakdown.chips == 10 + 5 * 2
    assert breakdown.components == [10, 5, 5]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_two_pair_pattern_scores_sum():
    hand = Hand(
        [
            make_card("c1", 4, "Hearts"),
            make_card("c2", 4, "Clubs"),
            make_card("c3", 8, "Spades"),
            make_card("c4", 8, "Diamonds"),
            make_card("c5", 2, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Two Pair"
    assert breakdown.multiplier == 3
    assert breakdown.base_bonus == 20
    assert breakdown.details["two_pair_high"] == 8
    assert breakdown.details["two_pair_low"] == 4
    assert breakdown.chips == 20 + (8 * 2 + 4 * 2)
    assert breakdown.components == [20, 8, 8, 4, 4]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_three_of_a_kind_pattern_scores_set():
    hand = Hand(
        [
            make_card("c1", 6, "Hearts"),
            make_card("c2", 6, "Clubs"),
            make_card("c3", 6, "Diamonds"),
            make_card("c4", 3, "Spades"),
            make_card("c5", 9, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Three of a Kind"
    assert breakdown.multiplier == 4
    assert breakdown.base_bonus == 30
    assert breakdown.details["three_kind"] == 6
    assert breakdown.chips == 30 + 6 * 3
    assert breakdown.components == [30, 6, 6, 6]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_straight_pattern_scores_high_card():
    hand = Hand(
        [
            make_card("c1", 5, "Hearts"),
            make_card("c2", 6, "Clubs"),
            make_card("c3", 7, "Diamonds"),
            make_card("c4", 8, "Spades"),
            make_card("c5", 9, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Straight"
    assert breakdown.multiplier == 5
    assert breakdown.base_bonus == 40
    assert breakdown.details["straight_high"] == 9
    assert breakdown.chips == 40 + 9
    assert breakdown.components == [40, 9]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_flush_pattern_scores_sum():
    hand = Hand(
        [
            make_card("c1", 2, "Hearts"),
            make_card("c2", 5, "Hearts"),
            make_card("c3", 8, "Hearts"),
            make_card("c4", 11, "Hearts"),
            make_card("c5", 13, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Flush"
    assert breakdown.multiplier == 6
    assert breakdown.base_bonus == 45
    assert breakdown.details["flush_sum"] == 2 + 5 + 8 + 11 + 13
    assert breakdown.chips == 45 + breakdown.details["flush_sum"]
    assert breakdown.components == [45, 2, 5, 8, 11, 13]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_full_house_pattern_prioritised_over_two_pair():
    hand = Hand(
        [
            make_card("c1", 9, "Hearts"),
            make_card("c2", 9, "Clubs"),
            make_card("c3", 9, "Diamonds"),
            make_card("c4", 3, "Spades"),
            make_card("c5", 3, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Full House"
    assert breakdown.multiplier == 7
    assert breakdown.base_bonus == 60
    assert breakdown.details["full_house_three"] == 9
    assert breakdown.details["full_house_pair"] == 3
    assert breakdown.chips == 60 + 9 * 3 + 3 * 2
    assert breakdown.components == [60, 9, 9, 9, 3, 3]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_four_of_a_kind_pattern_scores_quad():
    hand = Hand(
        [
            make_card("c1", 10, "Hearts"),
            make_card("c2", 10, "Clubs"),
            make_card("c3", 10, "Diamonds"),
            make_card("c4", 10, "Spades"),
            make_card("c5", 7, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Four of a Kind"
    assert breakdown.multiplier == 8
    assert breakdown.base_bonus == 80
    assert breakdown.details["four_kind"] == 10
    assert breakdown.chips == 80 + 10 * 4
    assert breakdown.components == [80, 10, 10, 10, 10]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier


def test_straight_flush_pattern_beats_others():
    hand = Hand(
        [
            make_card("c1", 5, "Hearts"),
            make_card("c2", 6, "Hearts"),
            make_card("c3", 7, "Hearts"),
            make_card("c4", 8, "Hearts"),
            make_card("c5", 9, "Hearts"),
        ]
    )
    breakdown = build_scorer().score(hand)

    assert breakdown.pattern == "Straight Flush"
    assert breakdown.multiplier == 10
    assert breakdown.base_bonus == 100
    assert breakdown.details["straight_flush"] == 9
    assert breakdown.chips == 100 + 9
    assert breakdown.components == [100, 9]
    assert breakdown.total() == breakdown.chips * breakdown.multiplier

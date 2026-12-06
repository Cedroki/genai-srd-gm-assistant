from srdgm.retriever import rrf


def test_document_in_both_rankings_wins():
    assert rrf([[1, 2, 3], [3, 1, 4]])[0] == 1


def test_single_ranking_keeps_order():
    assert rrf([[5, 3, 9]]) == [5, 3, 9]


def test_union_of_documents():
    assert set(rrf([[1, 2], [3, 4]])) == {1, 2, 3, 4}


def test_empty_input():
    assert rrf([]) == []
    assert rrf([[], []]) == []


def test_score_formula():
    # doc 7 is rank 1 in both lists: 2 / (60 + 1); doc 8 is rank 2 in one list: 1 / (60 + 2)
    assert rrf([[7, 8], [7]]) == [7, 8]

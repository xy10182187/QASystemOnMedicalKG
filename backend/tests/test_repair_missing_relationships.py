from scripts.repair_missing_relationships import chunks


def test_chunks_preserve_all_relationship_pairs():
    pairs = [["a", "b"], ["c", "d"], ["e", "f"]]

    assert list(chunks(pairs, 2)) == [pairs[:2], pairs[2:]]

from rag_engine.retrieval import reciprocal_rank_fusion


def test_reciprocal_rank_fusion_rewards_items_found_by_both_searches():
    fused = reciprocal_rank_fusion(
        [
            [10, 20, 30],
            [20, 40, 10],
        ]
    )

    ranked_ids = [item_id for item_id, _ in fused]
    assert ranked_ids[0] == 20
    assert set(ranked_ids) == {10, 20, 30, 40}


def test_reciprocal_rank_fusion_handles_empty_inputs():
    assert reciprocal_rank_fusion([[], []]) == []

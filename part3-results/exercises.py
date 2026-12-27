# =====================================================================
# DDA5001 2026 Fall - Part III : COMPLETED TODO PATCH
# File: exercises.py
#
# This file is a COPY. The original P3-github folder was NOT modified.
# Both guided TODO functions are completed below.
# Search this file for "[FIX" to jump to every change.
# Search for "ORIGINAL" lines to see the supplied starter statement.
# Function signatures and output keys are UNCHANGED (required by checks).
# ASCII-only on purpose: safe on both the Windows laptop and Ubuntu.
# =====================================================================
"""Complete the two analysis functions. Each receives already validated input."""


def group_signal(groups):
    """Count all_correct, all_wrong and mixed groups for each training step.

    groups maps (step, question_id) to the binary correctness rewards for that group.
    Return a dict keyed by step. Each value has the three count fields above,
    including zero counts. Count each group once.
    """
    # ### [FIX 1/2 - MODIFIED] group_signal ################################
    # ORIGINAL: raise NotImplementedError("TODO 1: summarize each step's GRPO groups")
    # Logic: aggregate by step; one group == one (step, question_id) key.
    #        all 1 -> all_correct, all 0 -> all_wrong, otherwise mixed.
    #        Always emit all three keys, even when a count is zero.
    counts = {}
    for (step, _question_id), rewards in groups.items():
        bucket = counts.setdefault(
            step, {"all_correct": 0, "all_wrong": 0, "mixed": 0}
        )
        if all(reward == 1 for reward in rewards):
            bucket["all_correct"] += 1
        elif all(reward == 0 for reward in rewards):
            bucket["all_wrong"] += 1
        else:
            bucket["mixed"] += 1
    return counts


def coverage_transitions(base, grpo):
    """Count retained, gained, lost and neither at the observed eight-draw budget.

    Both inputs map the same question IDs to counts of passing draws. Return
    a dict with all four fields. Also return gained_ids and lost_ids as sorted
    lists to help locate the corresponding rollouts.
    """
    # ### [FIX 2/2 - MODIFIED] coverage_transitions ########################
    # ORIGINAL: raise NotImplementedError("TODO 2: align question-level coverage before and after GRPO")
    # Logic: "solved" = at least one passing draw (count > 0) at the observed
    #        8-draw budget. Compare the same question ID across both arms.
    #        retained = solved both; gained = only after GRPO;
    #        lost = only before GRPO; neither = solved in neither arm.
    #        gained_ids / lost_ids must be sorted for stable reporting.
    retained = gained = lost = neither = 0
    gained_ids, lost_ids = [], []
    for question_id, base_count in base.items():
        grpo_count = grpo[question_id]
        base_passed = base_count > 0
        grpo_passed = grpo_count > 0
        if base_passed and grpo_passed:
            retained += 1
        elif not base_passed and grpo_passed:
            gained += 1
            gained_ids.append(question_id)
        elif base_passed and not grpo_passed:
            lost += 1
            lost_ids.append(question_id)
        else:
            neither += 1
    return {
        "retained": retained,
        "gained": gained,
        "lost": lost,
        "neither": neither,
        "gained_ids": sorted(gained_ids),
        "lost_ids": sorted(lost_ids),
    }

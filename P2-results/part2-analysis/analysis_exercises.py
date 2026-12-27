"""Two guided comparisons on paired evaluation records."""


def math_by_level(questions):
    """Group math questions by difficulty.

    Each question has a level and correct_draws for original, teacher, sft and opd.
    Return a dict keyed by the levels present. Each value contains questions,
    pass_at_1 (a dict of fractions for all four arms), sft_wins, opd_wins and ties.
    Count a question in sft_wins or opd_wins when that method has more correct draws.
    """
    arms = ("original", "teacher", "sft", "opd")
    groups = {}
    for question in questions:
        level = question["level"]
        stat = groups.setdefault(level, {
            "questions": 0,
            "correct": {arm: 0 for arm in arms},
            "sft_wins": 0,
            "opd_wins": 0,
            "ties": 0,
        })
        stat["questions"] += 1
        draws = question["correct_draws"]
        for arm in arms:
            stat["correct"][arm] += draws[arm]
        if draws["sft"] > draws["opd"]:
            stat["sft_wins"] += 1
        elif draws["opd"] > draws["sft"]:
            stat["opd_wins"] += 1
        else:
            stat["ties"] += 1
    return {
        level: {
            "questions": stat["questions"],
            "pass_at_1": {
                arm: stat["correct"][arm] / (4 * stat["questions"]) for arm in arms
            },
            "sft_wins": stat["sft_wins"],
            "opd_wins": stat["opd_wins"],
            "ties": stat["ties"],
        }
        for level, stat in groups.items()
    }


def ifeval_transitions(questions):
    """Compare each adapter with the original student at the pass@4 threshold.

    Return a dict keyed by sft and opd. For each adapter, count retained
    (pass to pass), lost (pass to fail), gained (fail to pass) and
    still_failing (fail to fail). A question passes if at least one draw succeeds.
    """
    result = {}
    for adapter in ("sft", "opd"):
        counts = {"retained": 0, "lost": 0, "gained": 0, "still_failing": 0}
        for question in questions:
            draws = question["correct_draws"]
            before = draws["original"] >= 1
            after = draws[adapter] >= 1
            if before and after:
                counts["retained"] += 1
            elif before and not after:
                counts["lost"] += 1
            elif not before and after:
                counts["gained"] += 1
            else:
                counts["still_failing"] += 1
        result[adapter] = counts
    return result

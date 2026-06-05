"""
trends.py
=========
Aggregates a batch of generated outfits into the metrics that power the Trend
Intelligence dashboard: volume, average quality, dominant aesthetics and
occasions, most-used hero pieces, popular colour combinations and a few
plain-language insights.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from typing import Dict, List, Tuple

from .outfit import Outfit


@dataclass
class TrendReport:
    total_outfits: int
    average_score: float
    aesthetics: List[Tuple[str, int]]
    occasions: List[Tuple[str, int]]
    hero_pieces: List[Tuple[str, int]]
    color_combos: List[Tuple[str, int]]
    insights: List[str]
    score_distribution: Dict[str, int] = field(default_factory=dict)


def _color_combo_key(outfit: Outfit) -> str:
    colors = sorted({p["color"].lower() for p in outfit.products})
    # Pick the two dominant colors for a readable combination label.
    return " + ".join(colors[:2]) if len(colors) >= 2 else (colors[0] if colors else "—")


def build_trend_report(outfits: List[Outfit]) -> TrendReport:
    if not outfits:
        return TrendReport(0, 0.0, [], [], [], [], ["Generate outfits to unlock trend insights."])

    scores = [o.score.total for o in outfits]
    avg = round(sum(scores) / len(scores), 1)

    aesthetics = Counter(o.aesthetic for o in outfits).most_common(5)
    occasions = Counter(o.occasion for o in outfits).most_common(5)

    hero_counter: Counter = Counter()
    for o in outfits:
        hero_name = o.notes.recommended_hero.split(" — ")[0]
        hero_counter[hero_name] += 1
    hero_pieces = hero_counter.most_common(5)

    combo_counter = Counter(_color_combo_key(o) for o in outfits)
    color_combos = combo_counter.most_common(5)

    distribution = {
        "90-100": sum(1 for s in scores if s >= 90),
        "80-89": sum(1 for s in scores if 80 <= s < 90),
        "70-79": sum(1 for s in scores if 70 <= s < 80),
        "55-69": sum(1 for s in scores if 55 <= s < 70),
        "<55": sum(1 for s in scores if s < 55),
    }

    insights: List[str] = []
    top_aes = aesthetics[0][0]
    insights.append(
        f"{top_aes} is the dominant aesthetic across the curated set "
        f"({aesthetics[0][1]} of {len(outfits)} looks) — a strong signal for the "
        f"current edit."
    )
    insights.append(
        f"The average outfit quality is {avg}/100, with "
        f"{distribution['90-100'] + distribution['80-89']} looks rated 80+ and "
        f"ready to feature."
    )
    if occasions:
        insights.append(
            f"'{occasions[0][0]}' is the most common occasion fit, making it the "
            f"natural anchor for a merchandising story or landing module."
        )
    if color_combos and color_combos[0][0] != "—":
        insights.append(
            f"The '{color_combos[0][0]}' colour pairing recurs most often — a "
            f"reliable palette to lead with in campaign imagery."
        )

    return TrendReport(
        total_outfits=len(outfits),
        average_score=avg,
        aesthetics=aesthetics,
        occasions=occasions,
        hero_pieces=hero_pieces,
        color_combos=color_combos,
        insights=insights,
        score_distribution=distribution,
    )

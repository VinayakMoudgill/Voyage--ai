"""
Business intelligence: segment naming, profiling, behavioral insights, marketing suggestions.
"""
import numpy as np
import pandas as pd
from typing import Any, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

# Feature to human-readable label and "high/low" interpretation
FEATURE_META = {
    "trip_frequency": {"label": "Trip frequency", "high": "frequent", "low": "occasional"},
    "avg_booking_value": {"label": "Avg. booking value", "high": "high-value", "low": "budget"},
    "destination_diversity": {"label": "Destination diversity", "high": "explorer", "low": "loyal"},
    "avg_session_duration": {"label": "Session duration", "high": "engaged", "low": "quick"},
    "search_count": {"label": "Search activity", "high": "research-heavy", "low": "direct"},
    "booking_lead_time": {"label": "Booking lead time", "high": "planner", "low": "last-minute"},
    "cancellation_rate": {"label": "Cancellation rate", "high": "volatile", "low": "committed"},
    "device_usage_ratio": {"label": "Mobile usage", "high": "mobile-first", "low": "desktop"},
    "seasonal_travel_score": {"label": "Seasonality", "high": "seasonal", "low": "year-round"},
}


def _generate_segment_name(profile: Dict[str, Any], segment_id: int) -> str:
    """Generate a human-readable segment name from cluster profile."""
    parts = []
    # Top 2–3 distinguishing traits
    sorted_traits = sorted(
        profile.get("feature_means", {}).items(),
        key=lambda x: abs(x[1].get("z_score", 0) or 0),
        reverse=True,
    )[:3]
    for feat, data in sorted_traits:
        meta = FEATURE_META.get(feat, {})
        z = data.get("z_score") or 0
        if z > 0.3:
            parts.append(meta.get("high", feat))
        elif z < -0.3:
            parts.append(meta.get("low", feat))
    if not parts:
        return f"Segment {segment_id + 1}"
    return " ".join(parts[:2]).replace(" ", " ").title()


def build_cluster_profile(
    X: np.ndarray,
    labels: np.ndarray,
    feature_names: List[str],
    segment_id: int,
) -> Dict[str, Any]:
    """Build profile (means, std, z-scores vs global) for one cluster."""
    mask = labels == segment_id
    if mask.sum() == 0:
        return {"size": 0, "feature_means": {}}
    X_c = X[mask]
    global_mean = X.mean(axis=0)
    global_std = X.std(axis=0) + 1e-8
    means = X_c.mean(axis=0)
    stds = X_c.std(axis=0)
    z_scores = ((means - global_mean) / global_std).tolist()
    feature_means = {}
    for i, name in enumerate(feature_names):
        feature_means[name] = {
            "mean": float(means[i]),
            "std": float(stds[i]),
            "z_score": float(z_scores[i]),
        }
    return {
        "size": int(mask.sum()),
        "feature_means": feature_means,
    }


def marketing_suggestions(profile: Dict[str, Any], segment_name: str) -> List[str]:
    """Generate strategic marketing suggestions per segment."""
    suggestions = []
    fm = profile.get("feature_means", {})
    # High value + low cancellation -> loyalty program
    abv = fm.get("avg_booking_value", {}).get("z_score") or 0
    cr = fm.get("cancellation_rate", {}).get("z_score") or 0
    if abv > 0.3 and cr < -0.2:
        suggestions.append("Prioritize loyalty rewards and premium perks; low churn segment.")
    # High search_count -> content and comparison tools
    if (fm.get("search_count", {}).get("z_score") or 0) > 0.3:
        suggestions.append("Serve comparison content and flexible booking options; research-heavy segment.")
    # High booking_lead_time -> early-bird campaigns
    if (fm.get("booking_lead_time", {}).get("z_score") or 0) > 0.3:
        suggestions.append("Target with early-bird offers and advance-purchase discounts.")
    # High cancellation_rate -> flexible policies or reassurance
    if (fm.get("cancellation_rate", {}).get("z_score") or 0) > 0.2:
        suggestions.append("Highlight flexible cancellation and travel insurance to reduce friction.")
    # High device_usage_ratio -> mobile-first UX and app campaigns
    if (fm.get("device_usage_ratio", {}).get("z_score") or 0) > 0.3:
        suggestions.append("Optimize mobile experience and push app-only deals.")
    # Default
    if not suggestions:
        suggestions.append("A/B test personalized recommendations and messaging.")
    return suggestions[:5]


class InsightsEngine:
    """Generate segment names, profiles, insights, and marketing suggestions."""

    def __init__(self, feature_columns: Optional[List[str]] = None):
        self.feature_columns = feature_columns or list(FEATURE_META.keys())

    def run(
        self,
        X: np.ndarray,
        labels: np.ndarray,
        feature_names: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Produce segments list with names, profiles, and suggestions."""
        names = feature_names or self.feature_columns
        if X.shape[1] != len(names):
            names = [f"f{i}" for i in range(X.shape[1])]
        unique_labels = sorted(set(labels))
        unique_labels = [int(l) for l in unique_labels if l >= 0]
        segments = []
        for seg_id in unique_labels:
            profile = build_cluster_profile(X, labels, names, seg_id)
            name = _generate_segment_name(profile, seg_id)
            profile["segment_name"] = name
            profile["marketing_suggestions"] = marketing_suggestions(profile, name)
            segments.append({
                "segment_id": int(seg_id),
                "name": name,
                "size": profile["size"],
                "profile": profile,
                "marketing_suggestions": profile["marketing_suggestions"],
            })
        total = sum(s["size"] for s in segments)
        for s in segments:
            s["percentage"] = round(100.0 * s["size"] / total, 1) if total else 0
        global_insights = self._global_insights(X, labels, names, segments)
        return {"segments": segments, "global_insights": global_insights}

    def _global_insights(
        self,
        X: np.ndarray,
        labels: np.ndarray,
        feature_names: List[str],
        segments: List[Dict],
    ) -> List[str]:
        insights = []
        n_clusters = len(segments)
        insights.append(f"Travellers are grouped into {n_clusters} distinct behavioral segments.")
        largest = max(segments, key=lambda s: s["size"])
        insights.append(f"Largest segment is \"{largest['name']}\" ({largest['percentage']}% of travellers).")
        if X.shape[1] > 0:
            high_val_idx = next((i for i, n in enumerate(feature_names) if "booking_value" in n), 0)
            high_val_cluster = max(
                range(len(segments)),
                key=lambda i: segments[i]["profile"]["feature_means"].get(
                    feature_names[high_val_idx], {}
                ).get("mean", 0),
            )
            insights.append(
                f"Highest average booking value is in segment \"{segments[high_val_cluster]['name']}\"."
            )
        return insights

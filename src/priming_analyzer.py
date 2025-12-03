#!/usr/bin/env python3
"""
Priming Analyzer - Behaviour Lab Core Module

This module provides tools for analyzing priming effects across different
types (perceptual, semantic, repetition, conceptual) with evidence-based
mechanisms and replication-aware confidence scoring.

Design Principles:
1. Evidence-tier classification (High/Moderate/Low confidence)
2. Neural mechanism integration
3. Temporal dynamics modeling
4. Replication-aware effect estimation
"""

import enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Set
from datetime import datetime, timedelta
import math


class PrimingType(enum.Enum):
    """Types of priming with empirical support."""
    PERCEPTUAL = "perceptual"
    SEMANTIC = "semantic"
    REPETITION = "repetition"
    CONCEPTUAL = "conceptual"

    def get_neural_regions(self) -> List[str]:
        """Return primary neural regions involved in this priming type."""
        regions = {
            PrimingType.PERCEPTUAL: ["early_sensory_cortex", "visual_cortex"],
            PrimingType.SEMANTIC: ["left_prefrontal_cortex", "temporal_cortex"],
            PrimingType.REPETITION: ["ventrolateral_pfc", "sensory_cortex"],
            PrimingType.CONCEPTUAL: ["left_prefrontal_cortex", "association_cortex"]
        }
        return regions.get(self, [])


class EvidenceTier(enum.Enum):
    """Quality tier based on replication status and neural evidence."""
    HIGH = 1      # Multiple replications, clear mechanism, effect >0.5
    MODERATE = 2  # Some replications, plausible mechanism, effect 0.2-0.5
    LOW = 3       # Few/failed replications, unclear mechanism, effect <0.2
    DISCREDITED = 4  # Failed replication, no mechanism


@dataclass
class NeuralMechanism:
    """Neural mechanism underlying a priming effect."""
    name: str
    brain_regions: List[str]
    mechanism_type: str  # e.g., "representational_sharpening", "spreading_activation"
    evidence_sources: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        regions_str = ", ".join(self.brain_regions)
        return f"{self.name} ({self.mechanism_type}) in {regions_str}"


@dataclass
class TemporalDynamics:
    """Temporal characteristics of a priming effect."""
    onset_time_ms: float  # Time from prime to effect onset
    peak_time_ms: float   # Time of maximum effect
    duration_ms: float    # Total effect duration
    decay_function: str   # "exponential", "linear", "power_law"
    half_life_ms: Optional[float] = None  # Time to 50% effect strength

    def is_active_at(self, time_ms: float) -> bool:
        """Check if priming effect is still active at given time."""
        return time_ms >= self.onset_time_ms and time_ms <= (self.onset_time_ms + self.duration_ms)

    def effect_strength_at(self, time_ms: float) -> float:
        """Calculate relative effect strength (0-1) at given time since prime."""
        if not self.is_active_at(time_ms):
            return 0.0

        elapsed = time_ms - self.onset_time_ms

        if self.decay_function == "exponential" and self.half_life_ms:
            # Exponential decay: strength = e^(-t/τ) where τ = half_life/ln(2)
            tau = self.half_life_ms / math.log(2)
            return math.exp(-elapsed / tau)

        elif self.decay_function == "linear":
            # Linear decay from 1 to 0 over duration
            return 1.0 - (elapsed / self.duration_ms)

        elif self.decay_function == "power_law":
            # Power law: strength = (1 + t)^-α, α chosen for half-life
            if self.half_life_ms:
                alpha = math.log(2) / math.log(1 + self.half_life_ms)
                return (1 + elapsed) ** (-alpha)
            return (1 + elapsed) ** (-0.5)  # Default exponent

        return 1.0  # Default: constant strength


@dataclass
class PrimingEffect:
    """Represents a specific priming effect with evidence-based parameters."""
    name: str
    priming_type: PrimingType
    evidence_tier: EvidenceTier
    effect_size_cohens_d: float  # Cohen's d effect size
    neural_mechanism: NeuralMechanism
    temporal_dynamics: TemporalDynamics

    # Replication metadata
    num_replications: int = 0
    successful_replications: int = 0
    last_reviewed: Optional[datetime] = None

    # Behavioral characteristics
    typical_rt_advantage_ms: float = 0.0  # Response time advantage
    accuracy_improvement_pct: float = 0.0  # Accuracy improvement percentage

    # Research references
    key_studies: List[str] = field(default_factory=list)
    meta_analyses: List[str] = field(default_factory=list)

    def replication_rate(self) -> float:
        """Calculate successful replication rate."""
        if self.num_replications == 0:
            return 0.0
        return self.successful_replications / self.num_replications

    def confidence_score(self) -> float:
        """
        Calculate overall confidence score (0-1) based on multiple factors.

        Factors:
        - Evidence tier (0.4 weight)
        - Replication rate (0.3 weight)
        - Effect size (0.2 weight)
        - Neural mechanism evidence (0.1 weight)
        """
        # Evidence tier score
        tier_scores = {
            EvidenceTier.HIGH: 1.0,
            EvidenceTier.MODERATE: 0.6,
            EvidenceTier.LOW: 0.3,
            EvidenceTier.DISCREDITED: 0.0
        }
        tier_score = tier_scores.get(self.evidence_tier, 0.5)

        # Replication score
        replication_score = self.replication_rate()

        # Effect size score (normalized, caps at 1.0 for d>=0.8)
        effect_score = min(self.effect_size_cohens_d / 0.8, 1.0) if self.effect_size_cohens_d > 0 else 0.0

        # Neural mechanism score (based on number of evidence sources)
        mechanism_score = min(len(self.neural_mechanism.evidence_sources) / 5.0, 1.0)

        # Weighted combination
        confidence = (
            0.4 * tier_score +
            0.3 * replication_score +
            0.2 * effect_score +
            0.1 * mechanism_score
        )

        return confidence

    def is_reliable(self, threshold: float = 0.7) -> bool:
        """Check if effect meets reliability threshold."""
        return self.confidence_score() >= threshold

    def __str__(self) -> str:
        return (f"{self.name} ({self.priming_type.value})\n"
                f"  Evidence: {self.evidence_tier.name} (confidence: {self.confidence_score():.2f})\n"
                f"  Effect size: d={self.effect_size_cohens_d:.2f}\n"
                f"  Replications: {self.successful_replications}/{self.num_replications}\n"
                f"  Mechanism: {self.neural_mechanism}")


@dataclass
class PrimingExperiment:
    """Represents an experimental priming paradigm."""
    name: str
    prime_stimulus: str
    target_stimulus: str
    priming_type: PrimingType
    stimulus_onset_asynchrony_ms: float  # SOA: time between prime and target
    prime_duration_ms: float

    expected_effects: List[PrimingEffect] = field(default_factory=list)

    def predict_effect_strength(self, effect: PrimingEffect) -> float:
        """Predict effect strength given experimental parameters."""
        # Check if SOA is within effective range
        strength = effect.temporal_dynamics.effect_strength_at(self.stimulus_onset_asynchrony_ms)

        # Adjust for prime duration (longer prime may enhance encoding)
        if self.prime_duration_ms < 100:
            strength *= 0.8  # Brief prime penalty
        elif self.prime_duration_ms > 500:
            strength *= 1.1  # Extended prime bonus (capped at no boost)

        return min(strength, 1.0)

    def get_reliable_effects(self, confidence_threshold: float = 0.7) -> List[PrimingEffect]:
        """Return only effects meeting reliability threshold."""
        return [e for e in self.expected_effects if e.is_reliable(confidence_threshold)]


class PrimingKnowledgeBase:
    """
    Central knowledge base of priming effects with evidence-based parameters.

    This class maintains the current understanding of priming effects,
    integrating neural mechanisms, temporal dynamics, and replication data.
    """

    def __init__(self):
        self.effects: Dict[str, PrimingEffect] = {}
        self.last_updated: datetime = datetime.now()
        self._initialize_core_effects()

    def _initialize_core_effects(self):
        """Initialize knowledge base with well-established priming effects."""

        # REPETITION PRIMING (Highest confidence)
        repetition_mechanism = NeuralMechanism(
            name="Neuronal Sharpening & Response Learning",
            brain_regions=["ventrolateral_pfc", "sensory_cortex", "motor_cortex"],
            mechanism_type="representational_sharpening",
            evidence_sources=[
                "fMRI_reduced_activation",
                "single_neuron_recordings",
                "lesion_studies"
            ]
        )

        repetition_temporal = TemporalDynamics(
            onset_time_ms=0,
            peak_time_ms=100,
            duration_ms=86400000 * 30,  # 30 days
            decay_function="power_law",
            half_life_ms=86400000 * 7  # 7 days
        )

        self.add_effect(PrimingEffect(
            name="Direct Repetition Priming",
            priming_type=PrimingType.REPETITION,
            evidence_tier=EvidenceTier.HIGH,
            effect_size_cohens_d=0.8,
            neural_mechanism=repetition_mechanism,
            temporal_dynamics=repetition_temporal,
            num_replications=100,
            successful_replications=95,
            typical_rt_advantage_ms=50,
            accuracy_improvement_pct=10,
            key_studies=[
                "Schacter & Buckner (1998)",
                "Wiggs & Martin (1998)",
                "Henson (2003)"
            ]
        ))

        # SEMANTIC PRIMING (High confidence for short SOA)
        semantic_mechanism = NeuralMechanism(
            name="Spreading Activation",
            brain_regions=["left_prefrontal_cortex", "temporal_cortex"],
            mechanism_type="spreading_activation",
            evidence_sources=[
                "fMRI_blood_flow_reduction",
                "ERP_N400_reduction",
                "connectivity_analysis"
            ]
        )

        semantic_temporal = TemporalDynamics(
            onset_time_ms=100,
            peak_time_ms=300,
            duration_ms=2000,
            decay_function="exponential",
            half_life_ms=500
        )

        self.add_effect(PrimingEffect(
            name="Semantic Association Priming",
            priming_type=PrimingType.SEMANTIC,
            evidence_tier=EvidenceTier.HIGH,
            effect_size_cohens_d=0.6,
            neural_mechanism=semantic_mechanism,
            temporal_dynamics=semantic_temporal,
            num_replications=80,
            successful_replications=72,
            typical_rt_advantage_ms=40,
            accuracy_improvement_pct=8,
            key_studies=[
                "Neely (1991)",
                "McNamara (2005)",
                "Hutchison et al. (2013)"
            ]
        ))

        # PERCEPTUAL PRIMING (High confidence)
        perceptual_mechanism = NeuralMechanism(
            name="Representational Sharpening",
            brain_regions=["early_sensory_cortex", "visual_cortex"],
            mechanism_type="representational_sharpening",
            evidence_sources=[
                "fMRI_repetition_suppression",
                "neural_sharpening_studies"
            ]
        )

        perceptual_temporal = TemporalDynamics(
            onset_time_ms=50,
            peak_time_ms=200,
            duration_ms=3600000,  # 1 hour
            decay_function="exponential",
            half_life_ms=900000  # 15 minutes
        )

        self.add_effect(PrimingEffect(
            name="Perceptual Form Priming",
            priming_type=PrimingType.PERCEPTUAL,
            evidence_tier=EvidenceTier.HIGH,
            effect_size_cohens_d=0.7,
            neural_mechanism=perceptual_mechanism,
            temporal_dynamics=perceptual_temporal,
            num_replications=60,
            successful_replications=55,
            typical_rt_advantage_ms=35,
            accuracy_improvement_pct=12,
            key_studies=[
                "Tulving & Schacter (1990)",
                "Biederman & Cooper (1991)"
            ]
        ))

        # CONCEPTUAL PRIMING (Moderate confidence)
        conceptual_mechanism = NeuralMechanism(
            name="Abstract Semantic Processing",
            brain_regions=["left_prefrontal_cortex", "association_cortex"],
            mechanism_type="spreading_activation",
            evidence_sources=[
                "fMRI_prefrontal_reduction"
            ]
        )

        conceptual_temporal = TemporalDynamics(
            onset_time_ms=200,
            peak_time_ms=500,
            duration_ms=1800000,  # 30 minutes
            decay_function="exponential",
            half_life_ms=600000  # 10 minutes
        )

        self.add_effect(PrimingEffect(
            name="Conceptual Meaning Priming",
            priming_type=PrimingType.CONCEPTUAL,
            evidence_tier=EvidenceTier.MODERATE,
            effect_size_cohens_d=0.4,
            neural_mechanism=conceptual_mechanism,
            temporal_dynamics=conceptual_temporal,
            num_replications=40,
            successful_replications=28,
            typical_rt_advantage_ms=25,
            accuracy_improvement_pct=5,
            key_studies=[
                "Roediger & McDermott (1993)",
                "Vaidya et al. (1997)"
            ]
        ))

    def add_effect(self, effect: PrimingEffect):
        """Add or update a priming effect in the knowledge base."""
        effect.last_reviewed = datetime.now()
        self.effects[effect.name] = effect
        self.last_updated = datetime.now()

    def get_effect(self, name: str) -> Optional[PrimingEffect]:
        """Retrieve a specific priming effect by name."""
        return self.effects.get(name)

    def get_effects_by_type(self, priming_type: PrimingType) -> List[PrimingEffect]:
        """Get all effects of a specific priming type."""
        return [e for e in self.effects.values() if e.priming_type == priming_type]

    def get_reliable_effects(self, confidence_threshold: float = 0.7) -> List[PrimingEffect]:
        """Get all effects meeting reliability threshold."""
        return [e for e in self.effects.values() if e.is_reliable(confidence_threshold)]

    def get_effects_by_tier(self, tier: EvidenceTier) -> List[PrimingEffect]:
        """Get all effects in a specific evidence tier."""
        return [e for e in self.effects.values() if e.evidence_tier == tier]

    def recommend_paradigm(
        self,
        goal: str,
        max_soa_ms: float = 1000,
        min_confidence: float = 0.7
    ) -> List[Tuple[PrimingEffect, float]]:
        """
        Recommend priming effects for a given experimental goal.

        Returns:
            List of (effect, predicted_strength) tuples, sorted by strength.
        """
        recommendations = []

        for effect in self.get_reliable_effects(min_confidence):
            # Check if effect can work within SOA constraint
            if effect.temporal_dynamics.is_active_at(max_soa_ms):
                strength = effect.temporal_dynamics.effect_strength_at(max_soa_ms)
                # Weight by confidence
                weighted_strength = strength * effect.confidence_score()
                recommendations.append((effect, weighted_strength))

        # Sort by weighted strength
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return recommendations

    def summary_report(self) -> str:
        """Generate a summary report of the knowledge base."""
        total = len(self.effects)
        by_tier = {tier: len(self.get_effects_by_tier(tier)) for tier in EvidenceTier}
        reliable = len(self.get_reliable_effects(0.7))

        report = [
            "=" * 60,
            "PRIMING KNOWLEDGE BASE SUMMARY",
            "=" * 60,
            f"Last Updated: {self.last_updated.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Total Effects: {total}",
            f"Reliable Effects (confidence ≥0.7): {reliable}",
            "",
            "Evidence Tier Distribution:",
        ]

        for tier in EvidenceTier:
            count = by_tier.get(tier, 0)
            report.append(f"  {tier.name:15} {count:3} effects")

        report.append("\nEffects by Type:")
        for ptype in PrimingType:
            effects = self.get_effects_by_type(ptype)
            avg_confidence = sum(e.confidence_score() for e in effects) / len(effects) if effects else 0
            report.append(f"  {ptype.value:15} {len(effects):3} effects (avg confidence: {avg_confidence:.2f})")

        return "\n".join(report)


def main():
    """Demonstration of the priming analyzer."""
    print("Initializing Behaviour Lab: Priming Analyzer\n")

    # Initialize knowledge base
    kb = PrimingKnowledgeBase()
    print(kb.summary_report())

    print("\n" + "=" * 60)
    print("DETAILED EFFECT PROFILES")
    print("=" * 60 + "\n")

    # Display each effect
    for effect in kb.get_reliable_effects(0.5):
        print(effect)
        print()

    print("=" * 60)
    print("PARADIGM RECOMMENDATIONS")
    print("=" * 60 + "\n")

    # Demonstrate paradigm recommendation
    print("Goal: Facilitate word recognition with 300ms SOA\n")
    recommendations = kb.recommend_paradigm(
        goal="word_recognition",
        max_soa_ms=300,
        min_confidence=0.6
    )

    for i, (effect, strength) in enumerate(recommendations, 1):
        print(f"{i}. {effect.name}")
        print(f"   Type: {effect.priming_type.value}")
        print(f"   Predicted Strength: {strength:.3f}")
        print(f"   RT Advantage: ~{effect.typical_rt_advantage_ms:.0f}ms")
        print(f"   Confidence: {effect.confidence_score():.2f}")
        print()

    print("=" * 60)
    print("TEMPORAL DYNAMICS ANALYSIS")
    print("=" * 60 + "\n")

    # Analyze temporal dynamics
    semantic_effect = kb.get_effect("Semantic Association Priming")
    if semantic_effect:
        print(f"Effect: {semantic_effect.name}")
        print("\nEffect Strength Over Time:")
        for time_ms in [100, 300, 500, 1000, 2000, 3000]:
            strength = semantic_effect.temporal_dynamics.effect_strength_at(time_ms)
            active = "✓" if strength > 0 else "✗"
            bar = "█" * int(strength * 40)
            print(f"  {time_ms:5}ms: {active} [{bar:<40}] {strength:.3f}")


if __name__ == "__main__":
    main()

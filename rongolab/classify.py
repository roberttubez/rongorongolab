"""Nearest-neighbour language identification from structural features (Test A).

Each reference language is represented by a *cloud* of feature vectors: length-matched
subsamples of its text, each written in a fake script with randomly drawn conventions
(see ``cipher.Distortion.sample``). An unknown text is placed in that space and its k nearest
neighbours vote. Group votes are prior-balanced, so a group with more languages in the
reference set does not win by default.
"""

from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from .cipher import Distortion, encipher
from .corpus import Corpus
from .stats import FEATURES, feature_vector


@dataclass
class ReferenceCloud:
    raw: np.ndarray  # n x f, unstandardised
    langs: list[str]
    groups: list[str]
    mean: np.ndarray
    std: np.ndarray
    n_tokens: int

    @property
    def X(self) -> np.ndarray:
        return (self.raw - self.mean) / self.std

    def standardise(self, x: np.ndarray) -> np.ndarray:
        return (x - self.mean) / self.std


def sample_features(corpus: Corpus, n_tokens: int, rng: random.Random, distort: bool,
                    p_none: float = 0.25, scale: float = 1.0) -> np.ndarray:
    sample = corpus.subsample(n_tokens, rng)
    if distort:
        sample = encipher(sample, rng, Distortion.sample(rng, p_none=p_none, scale=scale)).corpus
    return feature_vector(sample.unit_lines())


def build_reference(corpora: dict[str, Corpus], n_tokens: int, n_per_lang: int,
                    rng: random.Random, distort: bool = True) -> ReferenceCloud:
    rows, langs, groups = [], [], []
    for code, corpus in corpora.items():
        for _ in range(n_per_lang):
            rows.append(sample_features(corpus, n_tokens, rng, distort))
            langs.append(code)
            groups.append(corpus.group)
    raw = np.vstack(rows)
    mean, std = raw.mean(0), raw.std(0)
    std[std == 0] = 1.0
    return ReferenceCloud(raw, langs, groups, mean, std, n_tokens)


def knn_votes(cloud: ReferenceCloud, x_raw: np.ndarray, k: int = 25,
              exclude: set[str] | None = None) -> tuple[dict[str, float], dict[str, float], float]:
    """Return (language shares, prior-balanced group shares, mean distance to the k neighbours)."""
    X = cloud.X
    mask = np.array([l not in (exclude or set()) for l in cloud.langs])
    idx_all = np.flatnonzero(mask)
    d = np.linalg.norm(X[idx_all] - cloud.standardise(x_raw), axis=1)
    order = idx_all[np.argsort(d)[:k]]
    lang_votes: dict[str, float] = defaultdict(float)
    for i in order:
        lang_votes[cloud.langs[i]] += 1 / k

    # prior balancing: weight each vote by 1 / (#languages of that group still in the cloud)
    langs_per_group: dict[str, set] = defaultdict(set)
    for i in idx_all:
        langs_per_group[cloud.groups[i]].add(cloud.langs[i])
    group_votes: dict[str, float] = defaultdict(float)
    for i in order:
        group_votes[cloud.groups[i]] += 1 / len(langs_per_group[cloud.groups[i]])
    total = sum(group_votes.values())
    group_votes = {g: v / total for g, v in group_votes.items()}
    return dict(lang_votes), group_votes, float(np.sort(d)[:k].mean())


def typicality(cloud: ReferenceCloud, mean_knn_dist: float, k: int = 25, n_probe: int = 300,
               seed: int = 0) -> float:
    """Percentile of ``mean_knn_dist`` among reference points' own (leave-one-out) k-NN distances.

    ~50 means "looks like a typical reference sample"; >99 means the text sits outside every
    language cloud, i.e. no reference language explains its structure well.
    """
    X = cloud.X
    rs = np.random.default_rng(seed)
    probe = rs.choice(len(X), size=min(n_probe, len(X)), replace=False)
    own = []
    for i in probe:
        d = np.linalg.norm(X - X[i], axis=1)
        d[i] = np.inf
        own.append(np.sort(d)[:k].mean())
    own = np.array(own)
    return float((own < mean_knn_dist).mean() * 100)


def feature_names() -> list[str]:
    return list(FEATURES)

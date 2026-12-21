"""Profile transfer, controls and whole-tablet uncertainty. No inferred readings."""
import numpy as np

from rongostudio.corpus import N, PANELS, blocks, languages

FEATURES = ["Entropy (bits)", "Top share", "Adjacent repeat", "Lag 2",
            "Lags 3–5", "Bigram reuse", "Trigram reuse", "ABAB"]
SEEDS = (41, 137, 811)
DRAWS = 399
BOOT = 1000


def encode(rows):
    """Arbitrary local integer labels. No symbol identity travels between windows."""
    def pattern(row):
        ids = {}
        return [ids.setdefault(x, len(ids)) for x in row]
    return np.array([pattern(row) for row in rows], dtype=np.int32).reshape(-1, N)


def features(x):
    m = len(x)
    counts = np.bincount((x + N * np.arange(m)[:, None]).ravel(),
                         minlength=m * N).reshape(m, N)
    prob = counts / N
    entropy = -(prob * np.log2(np.maximum(prob, 1 / N))).sum(axis=1)
    lag = [x[:, :-i] == x[:, i:] for i in range(1, 6)]
    pairs = N * x[:, :-1] + x[:, 1:]
    triples = N * pairs[:, :-1] + x[:, 2:]

    def reuse(a):
        return (np.diff(np.sort(a, axis=1), axis=1) == 0).sum(axis=1) / a.shape[1]

    return np.column_stack([entropy, prob.max(axis=1), lag[0].mean(1), lag[1].mean(1),
                            np.mean([z.mean(1) for z in lag[2:]], axis=0),
                            reuse(pairs), reuse(triples),
                            (lag[1][:, :-1] & lag[1][:, 1:] & ~lag[0][:, :-2]).mean(1)])


def distance(x, y):
    return np.sqrt(np.mean((x - y) ** 2, axis=-1))


def interval(a):
    return np.quantile(a, [.025, .975], axis=0).T.tolist()


def upper(sample, value):
    return float((1 + np.sum(sample >= value - 1e-12)) / (len(sample) + 1))


def projection(points, centers):
    a, b = centers[:2]
    direction = b - a
    return np.clip(((points - a) @ direction) / max(direction @ direction, 1e-15), 0, 1)


def conditions(x, refs, groups):
    # x has shape (replicates, held-out tablets, features); all objects weigh equally.
    d = distance(x[:, :, None, :], groups)
    train = (x.sum(1, keepdims=True) - x) / (x.shape[1] - 1)
    weight = projection(train, groups)
    blend = groups[0] + weight[:, :, None] * (groups[1] - groups[0])
    single = distance(x[:, :, None, :], refs)
    return np.concatenate([d, distance(x, blend)[:, :, None], single], axis=2), weight


def unseen_panel(target, i, bank, labels, codes):
    # Recompute training scales and panel profiles without the target language.
    # Hold out both Quechua varieties together.
    omit = {"quz", "quy"} if codes[i] in {"quz", "quy"} else {codes[i]}
    keep = np.array([k not in omit for k in codes])
    scale = bank[keep].reshape(-1, bank.shape[-1]).std(0)
    scale[scale < 1e-10] = np.inf
    centers = np.array([bank[keep & (labels == j)].mean((0,1)) for j in range(3)])
    return int(distance(target / scale, centers / scale).argmin())


def evaluate(unit, seeds):
    refs, held, chants = languages(unit)
    codes = list(refs)
    labels = np.array([next(i for i, panel in enumerate(PANELS.values()) if k in panel)
                       for k in codes])
    known = {}
    for k in codes:
        seen = set(refs[k])
        known[k] = [r for r in blocks(held[k]) if r not in seen]
    size = int(.85 * min(map(len, refs.values())))
    exams, models = [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)

        def take(pool, count):
            return [pool[i] for i in rng.choice(len(pool), count, replace=False)]

        bank = np.array([features(encode(take(refs[k], size))) for k in codes])
        scale = bank.reshape(-1, len(FEATURES)).std(0)
        scale[scale < 1e-10] = np.inf
        ref = bank.mean(1) / scale
        centers = np.array([ref[labels == i].mean(0) for i in range(3)])
        chant = features(encode(take(chants, size))).mean(0) / scale
        models.append((np.vstack([ref, chant]), centers, scale))
        rows, guesses, panel_guesses, damaged, mixed = [], [], [], [], []
        for i, k in enumerate(codes):
            sample = take(known[k], min(size, len(known[k])))
            # Independent arbitrary sign names over the entire sample.
            vocab = sorted(set(x for row in sample for x in row))
            mapping = dict(zip(vocab, rng.permutation(len(vocab)).tolist()))
            renamed = [[mapping[x] for x in row] for row in sample]
            assert np.array_equal(encode(renamed), encode(sample))
            obs = features(encode(renamed)).mean(0)
            unseen = unseen_panel(obs, i, bank, labels, codes)
            target = obs / scale
            guesses.append(int(distance(target, ref).argmin()))
            panel_guesses.append(int(distance(target, centers).argmin()))
            damaged_pool = blocks([[x if rng.random() >= .10 else None for x in line]
                                   for line in held[k]])
            damaged_pool = [r for r in damaged_pool if r not in set(refs[k])]
            damaged_guess = -1
            if damaged_pool:
                obs = features(encode(take(damaged_pool, min(size, len(damaged_pool))))).mean(0)
                damaged_guess = int(distance(obs / scale, ref).argmin())
            damaged.append(damaged_guess == i)
            rows.append(dict(code=k, unseen=unseen, predicted=codes[guesses[-1]], panel=panel_guesses[-1],
                             actual=int(labels[i]), damaged=codes[damaged_guess] if damaged_guess >= 0 else None,
                             test=len(sample), intactAfterDamage=len(damaged_pool)))
        for a in np.where(labels == 0)[0]:
            for b in np.where(labels == 1)[0]:
                count = min(len(known[codes[a]]), len(known[codes[b]]), size // 2)
                obs = features(encode(take(known[codes[a]], count) + take(known[codes[b]], count)))
                mixed.append(projection(obs.mean(0) / scale, centers))
        exams.append(dict(seed=seed, rows=rows, damaged=float(np.mean(damaged)),
                          mixtureError=float(np.mean(np.abs(np.array(mixed) - .5)))))
    guess = np.array([[codes.index(r['predicted']) for r in e['rows']] for e in exams])
    pred = np.array([[r['panel'] for r in e['rows']] for e in exams])
    rng = np.random.default_rng(seeds[0] + 101)
    # Same permutation across seeds. Repeated samples do not create new languages.
    truth = np.array([np.arange(len(codes))] + [rng.permutation(len(codes)) for _ in range(4999)])
    exact = (guess[None, :, :] == truth[:, None, :]).mean((1, 2))
    panel = np.mean([((pred[None, :, :] == i) & (labels[truth][:, None, :] == i)).sum(2).mean(1)
                     / (labels == i).sum() for i in range(3)], axis=0)
    # Bootstrap languages inside each panel and retain the same indices across seeds.
    resampled = [rng.choice(np.where(labels == j)[0], size=(2000, int(sum(labels == j))))
                 for j in range(3)]
    unseen = np.array([[r["unseen"] for r in e["rows"]] for e in exams])
    unseen_ok = (unseen == labels).mean(0)
    unseen_boot = np.mean([unseen_ok[ix].mean(1) for ix in resampled], axis=0)
    known_ok = (guess == np.arange(len(codes))).mean(0)
    known_boot = known_ok[np.concatenate(resampled, axis=1)].mean(1)
    test = dict(unseen=float(np.mean([unseen_ok[labels==j].mean() for j in range(3)])),
                unseenCI=interval(unseen_boot), exactCI=interval(known_boot), codes=codes, labels=labels.tolist(), trials=exams, size=size,
                exact=float(exact[0]), balanced=float(panel[0]), chance=1 / len(codes),
                exactP=upper(exact[1:], exact[0]), panelP=upper(panel[1:], panel[0]),
                randomLanguage=interval(exact[1:]), randomPanel=interval(panel[1:]),
                passed=bool(exact[0] > 1 / len(codes) and panel[0] > 1 / 3))
    return test, models


def compare(folds, test, models, seeds):
    if not test["passed"]:
        raise ValueError("Known-language gate failed")
    keys = list(folds)
    source = np.concatenate([encode(folds[k]) for k in keys])
    starts = np.cumsum([0] + [len(folds[k]) for k in keys])
    if len(keys) < 3 or min(np.diff(starts)) < 1:
        raise ValueError("Insufficient nonempty folds")
    m = len(source)
    all_scores, weights, details = [], [], []
    for seed, (refs, groups, scale) in zip(seeds, models, strict=True):
        rng = np.random.default_rng(seed)
        batch = [source] + [rng.permuted(source, axis=1) for _ in range(DRAWS)]
        vectors = features(np.concatenate(batch)).reshape(DRAWS + 1, m, -1)
        x = np.add.reduceat(vectors, starts[:-1], axis=1) / np.diff(starts)[None, :, None]
        scores, w = conditions(x / scale, refs, groups)
        all_scores.append(scores)
        weights.append(w[0])
        details.append(dict(seed=seed, scores=scores[0].mean(0).tolist(),
                            delta=float((scores[0, :, 1] - scores[0, :, 0]).mean())))
    # Average seeds first, then resample tablets together, preserving pairings.
    pooled = np.mean(all_scores, axis=0)
    obs = pooled[0]
    null = pooled[1:].mean(1)
    mean = obs.mean(0)
    rng = np.random.default_rng(seeds[-1] + 53)
    ids = rng.integers(len(keys), size=(BOOT, len(keys)))
    boot = obs[ids].mean(1)
    diff = float(mean[1] - mean[0])
    shuffled = null[:, 1] - null[:, 0]
    p = min(1., 2 * min(upper(shuffled, diff), upper(-shuffled, -diff)))
    gain = float(min(mean[:2]) - mean[3])
    gains = np.min(null[:, :2], axis=1) - null[:, 3]
    ctrl = np.array(test['labels']) == 2
    individual = mean[4:-1]
    control_wins = bool(min(individual[ctrl]) <= min(individual[~ctrl]))
    ci = interval(boot[:, 1] - boot[:, 0])
    return dict(keys=keys, windows=np.diff(starts).tolist(), bySeed=details,
                features=vectors[0].mean(0).tolist(), byTablet=obs.tolist(),
                weight=np.mean(weights, axis=0).tolist(), scores=mean.tolist(),
                ci=interval(boot), nullMean=null.mean(0).tolist(), nullCI=interval(null),
                delta=diff, deltaCI=ci, p=p, nullDelta=shuffled.tolist(),
                controlWins=control_wins, panelControlWins=bool(mean[2] <= min(mean[:2])),
                closerThanShuffle=bool(min(mean[:2]) < null[:, np.argmin(mean[:2])].mean()), blendGain=gain, blendP=upper(gains, gain),
                blendCI=interval(np.min(boot[:, :2], axis=1) - boot[:, 3]),
                blendNull=interval(gains))

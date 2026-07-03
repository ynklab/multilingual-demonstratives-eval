# For comparison, we include several reported value from Coventry et al. (2023).
# These values are taken from the original data (link below) and are used only for comparison.
# https://static-content.springer.com/esm/art%3A10.1038%2Fs41562-023-01697-4/MediaObjects/41562_2023_1697_MOESM1_ESM.pdf
# p.24-25


import json

human_results = {
    "ja": [
        [192, 4, 3],
        [3, 75, 179],
        [9, 125, 22],
    ],
    "ko": [
        [185, 5, 5],
        [13, 177, 184],
        [0, 16, 9],
    ],
    "en": [
        [139, 33, 18],
        [53, 159, 174],
    ],
    "zh": [
        [195, 31, 7],
        [9, 173, 197],
    ],
}

human_prop = {}
for key in human_results.keys():
    if __name__ == "__main__": print(key)
    l = []
    for region in range(3):
        sm = sum(human_results[key][dem][region] for dem in range(len(human_results[key])))
        m = [human_results[key][dem][region] / sm for dem in range(len(human_results[key]))]
        l.append(m)
        if __name__ == "__main__": print(" & ".join(f"{x * 100:.2f}" for x in m))
    human_prop[key] = l


if __name__ == "__main__":
    import numpy as np
    from scipy.spatial import distance

    human_dist = {
        key: np.array(value)
        for key, value in human_prop.items()
    }

    results = [[], [], [], []]
    for key in human_dist.keys():
        print(key)
        m = []
        for i in range(3):
            rand = np.array([1/2, 1/2]) if len(human_dist[key][i]) == 2 else np.array([1/3, 1/3, 1/3])
            results[i].append(distance.jensenshannon(rand, human_dist[key][i], base=2))
            m.append(results[i][-1])
            print(results[i][-1])
        results[3].append(sum(m) / 3)
    for l in results:
        print(" & ".join(f"{x.item():.4f}" for x in l) + " \\\\")


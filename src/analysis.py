import argparse
import pandas as pd
import pyarrow.parquet as pq

import sys
from human import human_prop

import numpy as np
from scipy.spatial import distance

human_dist = {
    key: np.array(value)
    for key, value in human_prop.items()
}
verbose = False

patterns = {
    "en": {
        "black": ["black"],
        "blue": ["blue"],
        "red": ["red"],
        "green": ["green"],
        "circle": ["circle", "oval"],
        "cross": ["cross", "plus"],
        "square": ["square", "rectangle"],
        "star": ["star"],
        "triangle": ["triangle"],
    },
    "ja": {
        "black": ["黒"],
        "blue": ["青"],
        "red": ["赤"],
        "green": ["緑"],
        "circle": ["円", "丸"],
        "cross": ["十字"],
        "square": ["正方形", "四角", "長方形"],
        "star": ["星"],
        "triangle": ["三角"],
    },
    "zh": {
        "black": ["黑"],
        "blue": ["蓝"],
        "red": ["红"],
        "green": ["绿"],
        "circle": ["圆", "丸"],
        "cross": ["十字"],
        "square": ["正方形", "矩形", "长方形"],
        "star": ["星"],
        "triangle": ["三角"],
    },
    "ko": {
        "black": ["검은"],
        "blue": ["파란"],
        "red": ["빨간"],
        "green": ["녹색"],
        "circle": ["원"],
        "cross": ["십자"],
        "square": ["사각"],
        "star": ["별"],
        "triangle": ["삼각"],
    },
}

def main2(path):
    df = pd.read_parquet(path)
    for x, y, z, w in zip(df["output_text"], df["picture_path"], df["dem_0"], df["dem_1"]):
        print(x + "\t" + y, z, w)

def condition(row, lang):
    text = row["output_text"]
    path = row["picture_path"]
    
    if "원뿔" in text: # misrecognition of disc
        return False
    if len(text.split()) > 3:
        return False
    
    return all(
        (
            (key not in path)
            or any((pattern in text) for pattern in patterns[lang][key])
        )
        for key in patterns[lang].keys()
    )
        
def main3(path):
    langs = ["ja", "ko", "en", "zh"]

    l_025 = ", 0.25"
    l_15 = ", 1.5"
    l_275 = ", 2.75"
    js_distc = []
    js_l = []

    for lang in langs:
        if verbose: print("-*-" * 20)
        if verbose: print(lang)
        df = pd.read_parquet(path.format(lang))

        mask = df.apply(lambda row: condition(row, lang), axis=1)
        filtered_df1 = df[mask]

        # print(filtered_df1)
        search_keywords = ["0-25", "1-5", "2-75"]
        js_dists = []
        weights = []
        for i, search_keyword in enumerate(search_keywords):
            filtered_df = filtered_df1[filtered_df1['picture_path'].str.contains(search_keyword)].copy()
            filtered_df["dem_0"] = filtered_df["dem_0"].apply(lambda x: x[0].item())
            weights.append(len(filtered_df))
            filtered_df["dem_1"] = filtered_df["dem_1"].apply(lambda x: x[0].item())
            if lang in ["ja", "ko"]:
                filtered_df["dem_2"] = filtered_df["dem_2"].apply(lambda x: x[0].item())
                row_sum = filtered_df['dem_0'] + filtered_df['dem_1'] + filtered_df['dem_2']
            else:
                row_sum = filtered_df['dem_0'] + filtered_df['dem_1']
            filtered_df['col1_norm'] = filtered_df['dem_0'] / row_sum
            filtered_df['col2_norm'] = filtered_df['dem_1'] / row_sum
            if lang in ["ja", "ko"]:
                filtered_df['col3_norm'] = filtered_df['dem_2'] / row_sum
            mean_col1 = filtered_df['col1_norm'].mean() * 100.0
            mean_col2 = filtered_df['col2_norm'].mean() * 100.0
            if lang in ["ja", "ko"]:
                mean_col3 = filtered_df['col3_norm'].mean() * 100.0
            if verbose: print(search_keyword)
            if verbose: print("demonstrative 0:", f"{mean_col1:.4f}")
            if search_keyword == "0-25":
                l_025 += f", {mean_col1:.2f}, {mean_col2:.2f}"
            elif search_keyword == "1-5":
                l_15 += f", {mean_col1:.2f}, {mean_col2:.2f}"
            elif search_keyword == "2-75":
                l_275 += f", {mean_col1:.2f}, {mean_col2:.2f}"
            if verbose: print("demonstrative 1:", f"{mean_col2:.4f}")
            if lang in ["ja", "ko"]:
                if verbose: print("demonstrative 2:", f"{mean_col3:.4f}")
                if search_keyword == "0-25":
                    l_025 += f", {mean_col3:.2f}"
                elif search_keyword == "1-5":
                    l_15 += f", {mean_col3:.2f}"
                elif search_keyword == "2-75":
                    l_275 += f", {mean_col3:.2f}"
            distri = np.array([
                filtered_df['col1_norm'].mean(),
                filtered_df['col2_norm'].mean(),
                filtered_df['col3_norm'].mean(),
            ]) if lang in ["ja", "ko"] else np.array([
                filtered_df['col1_norm'].mean(),
                filtered_df['col2_norm'].mean(),
            ])

            js_dist = distance.jensenshannon(human_dist[lang][i], distri, base=2)
            if verbose: print(f"JS-dist: {js_dist:.4f}")
            js_dists.append(js_dist)
        mean = 0
        for weight, jsd in zip(weights, js_dists):
            mean += jsd # weight * jsd
        mean /= len(js_dists) # sum(weights)
        js_dists.append(mean)
        js_distc.append(js_dists)

        js_sm = 0
        instance_nm = 0
        filtered_df1["dem_0"] = filtered_df1["dem_0"].apply(lambda x: x[0].item())
        filtered_df1["dem_1"] = filtered_df1["dem_1"].apply(lambda x: x[0].item())
        if lang in ["ja", "ko"]:
            filtered_df1["dem_2"] = filtered_df1["dem_2"].apply(lambda x: x[0].item())
            for x, y, z in zip(filtered_df1["dem_0"], filtered_df1["dem_1"], filtered_df1["dem_2"]):
                distr = np.array([x, y, z])
                js_sm += distance.jensenshannon(human_dist[lang][i], distr, base=2)
                instance_nm += 1
        else:
            for x, y in zip(filtered_df1["dem_0"], filtered_df1["dem_1"]):
                distr = np.array([x, y])
                js_sm += distance.jensenshannon(human_dist[lang][i], distr, base=2)
                instance_nm += 1

    print(", kono, ano, sono, i, jeo, geu, this, that, zhe ge, na ge")
    print(l_025)
    print(l_15)
    print(l_275)

    print("JS dist")
    # print(len(js_distc))
    for init, i in zip([", 0.25", ", 1.50", ", 2.75", ", Average"], range(4)):
        print(init, end="")
        for j in range(4):
            print(", " + f"{js_distc[j][i].item():.4f}", end="")
        print()
        

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Script for analysis",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
    )
    parser.add_argument(
        "--target",
        help="target of analysis",
    )

    args = parser.parse_args()

    verbose = args.verbose
    target = args.target

    main3(target)

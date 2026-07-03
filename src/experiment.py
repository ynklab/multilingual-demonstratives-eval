import argparse
import datetime
import itertools

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import torch
from transformers import AutoProcessor

from input import pictures
from model import model_ids, output_texts
from prompt import demonstratives, make_prompt, prompts, demonstrative_ids



def prompt_tweaking(messages, model, processor, model_series, lang):
    if model_series == "ovis":
        input_ids, pixel_values, grid_thws = model.preprocess_inputs(
            messages=messages,
            add_generation_prompt=True,
            enable_thinking=False # Falseも可
        )
        input_ids = input_ids.cuda()
        pixel_values = pixel_values.to(model.device) if pixel_values is not None else None
        grid_thws = grid_thws.to(model.device) if grid_thws is not None else None

        inputs = {
            "inputs": input_ids,
            "pixel_values": pixel_values,
            "grid_thws": grid_thws,
        }
        input_length = inputs["inputs"].shape[1]
    else:
        inputs = processor.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_dict=True,
            padding=True,
            return_tensors="pt"
        )
        inputs = inputs.to(model.device)
        input_length = inputs.input_ids.shape[1]

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=128,
            output_scores=True,
            return_dict_in_generate=True,
        )
    
    generated_tokens = outputs.sequences[:, input_length:]
    
    generated_texts = processor.batch_decode(
        generated_tokens,
        skip_special_tokens=True,
    )
    # --- stdoutへの出力部分 ---
    print("\n" + "="*50)
    print(f" Experiment: {model_series} ({lang})")
    print("="*50)
    
    # 1. 入力プロンプトの構成を表示
    print("\n[Input Messages]")
    for msg in messages:
        # role = msg[0]['role'].upper()
        # content = msg[0]['content']

        role = msg['role'].upper()
        content = msg['content']
        print(f"{role}: {content}")
    
    print("-" * 30)
    
    # 2. 生成された回答を表示
    print("[Generated Output]")
    for i, text in enumerate(generated_texts):
        # バッチ処理を考慮していますが、基本は1つずつ表示
        prefix = f"Batch {i}: " if len(generated_texts) > 1 else ""
        print(f"{prefix}{text.strip()}")
    
    print("="*50 + "\n")
    print(model.text_tokenizer.decode(generated_tokens[0], skip_special_tokens=True))


def first_words_probability(messages, model, processor, model_series, lang):
    inputs = processor.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
        padding=True,
        return_tensors="pt"
    )
    inputs = inputs.to(model.device)

    # Inference: Generation of the output
    outputs = model.generate(
        **inputs,
        max_new_tokens=128,
        output_scores=True,
        return_dict_in_generate=True,
    )
    generated_texts = processor.batch_decode(
        outputs.sequences,
        skip_special_tokens=True,
    )

    demonstrative_ids = [
        processor.tokenizer.encode(demonstrative)[1 if model_series == "gemma" else 0]
        for demonstrative in demonstratives[lang]
    ]
    for demonstrative in demonstratives[lang]:
        print(demonstrative, processor.tokenizer.encode(demonstrative))

    assert len(outputs.scores) == 2 or len(outputs.scores) == 3, f"Invalid length: len(outputs.scores) = {len(outputs.scores)}"
    score = outputs.scores[0] # 0th token
    for i in range(len(messages)):
        # 入出力のテキスト
        print(generated_texts[i])

        # 確率分布
        probs = torch.nn.functional.softmax(score, dim=-1)
        print(f"path of picture: {messages[i][0]['content'][0]['path']}")
        print(probs.shape)
        for demonstrative, demonstrative_id in zip(demonstratives[lang], demonstrative_ids):
            print(f"{demonstrative}: {probs[i, demonstrative_id]}")
        print("---" * 20)
    

if __name__ == "__main__":
    # 1. パーサーの作成
    parser = argparse.ArgumentParser(
        description="Script for experiments",
    )

    # 2. 引数の追加
    parser.add_argument(
        "lang",
        choices=list(demonstratives.keys()), 
        help="language",
    )

    parser.add_argument(
        "model",
        help="model used",
    )

    parser.add_argument(
        "-r",
        "--result",
        help="result path",
    )

    args = parser.parse_args()

    lang = args.lang
    model_series = args.model
    result_path = args.result
    print(
        f"language: {lang}\n"
        + f"model: {model_ids(model_series)}"
    )

    # 決定性
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)

    print("-*-" * 10 + " deterministic(strict) " + "-*-" * 10)
    
    messages = [make_prompt(prompts[lang], picture) for picture in pictures]
    print(messages)

    key1 = "gemma" if model_series.startswith("gemma") else "qwen"
    dems = demonstrative_ids[key1][lang]
    # dems = ([[2094], [6372]] if model_series.startswith("gemma") else [[1986], [4792]])
    exp_id = "id"
    batch_size = 16

    output_text = []
    results = []
    for i in range(0, len(messages), batch_size):
        print(f"Batch {i}, {datetime.datetime.now()}", flush=True)
        batch_messages = messages[i : i + batch_size]
        batch_output_text, batch_results = output_texts(model_series, batch_messages, exp_id, dems, topk=10)
        output_text.extend(batch_output_text)
        results.extend(batch_results)

    for text in output_text:
        print("\t", text)
    print(results)

    # 実験結果を保存する
    schema_l = [
        ('output_text', pa.string()),
        ('picture_path', pa.string()),
        ('topk_ids', pa.list_(pa.list_(pa.int64()))),
        ('topk_tokens', pa.list_(pa.list_(pa.string()))),
        ('topk_probs', pa.list_(pa.list_(pa.float32()))),
    ]
    for dem_id, _ in enumerate(dems):
        schema_l.append((f'dem_{dem_id}', pa.list_(pa.list_(pa.float32()))))
    schema = pa.schema(schema_l)

    table = pa.Table.from_pylist(results, schema=schema)
    pq.write_table(table, f'{result_path}/{model_series}_{lang}_{exp_id}.parquet')

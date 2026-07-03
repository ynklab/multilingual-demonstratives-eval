import json
import torch
from transformers import AutoModelForCausalLM, AutoModel, AutoProcessor, Qwen3VLForConditionalGeneration, Gemma3ForConditionalGeneration


def model_ids(id):
    # qwen
    if id == "qwen32b":
        return "Qwen/Qwen3-VL-32B-Instruct"
    elif id == "qwen8b":
        return "Qwen/Qwen3-VL-8B-Instruct"
    elif id == "qwen4b":
        return "Qwen/Qwen3-VL-4B-Instruct"
    elif id == "qwen2b":
        return "Qwen/Qwen3-VL-2B-Instruct"
    # gemma
    elif id == "gemma270m":
        return "google/gemma-3-270m-it"
    elif id == "gemma1b":
        return "google/gemma-3-1b-it"
    elif id == "gemma4b":
        return "google/gemma-3-4b-it"
    elif id == "gemma12b":
        return "google/gemma-3-12b-it"
    elif id == "gemma27b":
        return "google/gemma-3-27b-it"
    else:
        raise ValueError("Invalid argument to model_ids")


def generation_to_result(generation, generation_trimmed, messages, processor, dems, topk=10):
    output_text = processor.batch_decode(
        generation_trimmed, clean_up_tokenization_spaces=False
    )
    result = []
    for i in range(len(messages)):
        item = {}

        # output text
        item["output_text"] = output_text[i]
        print("Output:", output_text[i])

        # path
        item["picture_path"] = messages[i][0]["content"][0]["path"]
        print("Path:", item["picture_path"])

        # dems
        for dem_id, _ in enumerate(dems):
            item[f"dem_{dem_id}"] = []

        # topk
        topk_ids = []
        topk_probs = []
        topk_tokens = []
        for j in range(len(generation.scores)):
            probs = torch.nn.functional.softmax(generation.scores[j][i, :], dim=-1)
            topk_obj = torch.topk(probs, k=topk) # values, indices
            print(f"\t{j}th token:")
            for idx, prob in zip(topk_obj.indices, topk_obj.values):
                print(f"\t\t'{processor.tokenizer.decode(idx)}': {prob}")
            
            topk_ids.append(topk_obj.indices)
            topk_probs.append(topk_obj.values)
            topk_tokens.append([processor.tokenizer.decode(idx) for idx in topk_obj.indices])
            
            for dem_id, dem_tokens in enumerate(dems):
                # dem_tokens = [idx0, ..., idx]
                item[f"dem_{dem_id}"].append(probs[dem_tokens])
        # stack
        topk_ids = torch.stack(topk_ids, dim=0).detach().cpu().tolist()
        topk_probs = torch.stack(topk_probs, dim=0).detach().cpu().tolist()
        for dem_id, _ in enumerate(dems):
            item[f"dem_{dem_id}"]=torch.stack(item[f"dem_{dem_id}"], dim=0).detach().cpu().tolist()
        item["topk_ids"] = topk_ids
        item["topk_probs"] = topk_probs
        item["topk_tokens"] = topk_tokens

        result.append(item)
    return result

def output_texts(model_series, messages, exp_id, dems, topk=10):
    print(f"Experiment_id: {model_series}_{exp_id}")
    if model_series == "qwen8b" or model_series == "qwen4b" or model_series == "qwen32b" or model_series == "qwen2b":
        # https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct
        model_id = model_ids(model_series)

        model = Qwen3VLForConditionalGeneration.from_pretrained(
            model_id, dtype="auto", device_map="auto"
        )

        processor = AutoProcessor.from_pretrained(model_id)

        inputs = processor.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_dict=True,
            return_tensors="pt"
        )

        inputs = inputs.to(model.device)

        # inference
        generation = model.generate(
            **inputs,
            max_new_tokens=16,
            output_scores=True,
            return_dict_in_generate=True,
            num_beams=1,
            do_sample=False,
        )

        print("-*-" * 20)
        print(generation)
        print("Token length", len(generation.scores)) # トークン長
        generation_trimmed = [
            out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generation.sequences)
        ]
        output_text = processor.batch_decode(
            generation_trimmed, clean_up_tokenization_spaces=False
        )
        
        results = generation_to_result(generation, generation_trimmed, messages, processor, dems, topk=10)
        print("-*-" * 20)
        return output_text, results
    elif model_series == "gemma4b" or model_series == "gemma12b" or model_series == "gemma27b":
        # https://huggingface.co/google/gemma-3-27b-it
        model_id = model_ids(model_series)

        model = Gemma3ForConditionalGeneration.from_pretrained(
            model_id, device_map="auto"
        ).eval()

        processor = AutoProcessor.from_pretrained(model_id)

        inputs = processor.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True,
            return_dict=True, return_tensors="pt"
        ).to(model.device)

        input_len = inputs["input_ids"].shape[-1]

        with torch.inference_mode():
            generation = model.generate(
                **inputs,
                max_new_tokens=16,
                num_beams=1,
                do_sample=False,
                output_scores=True,
                return_dict_in_generate=True
            )
            new_tokens = generation.sequences[:, input_len:]
        output_text = [processor.decode(gen, skip_special_tokens=True) for gen in new_tokens]
        results = generation_to_result(generation, new_tokens, messages, processor, dems, topk=10)
        return output_text, results

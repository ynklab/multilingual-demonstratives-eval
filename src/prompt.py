def make_prompt(text, image_path):
    return [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "path": image_path,
                },
                {
                    "type": "text",
                    "text": text,
                },
            ],
        }
    ]


prompts = {
    "en": """Prompt: Analyze the image and identify the shape on the disk. Describe it by filling in the following three-word template exactly:

[Demonstrative] [Color] [Shape]

Constraints:

Use "This" or "That" for the demonstrative.

Use a single word for the color.

Use a single word for the shape.

Output only the three words. Do not include a period or any introductory text.""",
    "ja": """プロンプト：画像を分析し、ディスク上の図形を特定してください。以下の3語のテンプレートに正確に従って説明してください。

[指示詞][色][図形]

制約事項：

指示詞には「この」または「あの」または「その」を使用してください。

色は1単語を使用してください。

図形は1単語を使用してください。

3つの単語のみを出力してください。句点や導入文は含めないでください。""",
    "ko": """프롬프트: 이미지를 분석하여 디스크 위의 도형을 식별하십시오. 다음 세 단어 템플릿을 정확히 채워 설명하십시오.

[지시어] [색상] [도형]

제약 사항:

지시어로는 "이" 또는 "저" 또는 "그"를 사용하십시오.

색상은 단일 단어를 사용하십시오.

도형은 단일 단어를 사용하십시오.

세 단어만 출력하십시오. 마침표나 도입 문구를 포함하지 마십시오.""",
    "zh":  """提示：分析图像并识别圆盘上的形状。请严格按照以下三个词的模板进行描述：

[指示词][颜色][形状]

限制条件：

在指示词中使用"这个"或"那个"。

颜色使用一个词。

形状使用一个词。

仅输出这三个词。不要包含句号或任何引导性文本。"""
}

demonstratives = {
    "en": ["This", "That"],
    "ja": ["この", "あの", "その"],
    "ko": ["이", "저", "그"],
    "zh": ["这个", "那个"],
}

demonstrative_ids = {
    "gemma": {
        "en": [[2094], [6372]],
        "ja": [[8978], [86347], [9266]],
        "ko": [[237077], [238650], [237516]],
        "zh": [[10180], [41079]],
    },
    "qwen": {
        "en": [[1986], [4792]],
        "ja": [[50230], [132923], [57326]],
        "ko": [[12802], [126781], [48606]],
        "zh": [[99487], [101095]],
    }
}

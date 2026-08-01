# ComfyUI Photoreal Prompt Builder — NSFW Module

Optional NSFW content expansion for [ComfyUI-Photoreal-Prompt-Builder](https://github.com/artokun/ComfyUI-Photoreal-Prompt-Builder).

This module adds explicit pose, action, and group action expansions plus corresponding list nodes for batch generation.

## Contents

- **NSFW pose expansions** — 31 explicit pose descriptions mapped from short UI labels
- **NSFW action expansions** — 32 solo action descriptions
- **NSFW group action expansions** — 35 couples/partner action descriptions
- **List nodes** — NSFW Action List, NSFW Group Action List, NSFW Pose List (for XY Plot Queue)

## Installation

This module is installed automatically by the main prompt builder when NSFW is enabled in `config.json`. See the [main repo](https://github.com/artokun/ComfyUI-Photoreal-Prompt-Builder#nsfw-module) for setup instructions.

## Hugging Face Integration

This repository includes a lightweight helper for sending generated prompt text to Hugging Face inference models.

1. Create or export a Hugging Face API token:

```bash
export HF_API_TOKEN=your_token_here
```

2. Use the helper to generate an image from a built prompt:

```python
from huggingface_integration import HuggingFaceClient

client = HuggingFaceClient()
prompt = (
    "a photorealistic portrait of a woman in a sunlit studio, "
    "soft cinematic lighting, high detail, 8k"
)
output_path = client.generate_image(prompt, output_path="output.png")
print(f"Saved image to {output_path}")
```

3. Use Hugging Face text models to expand prompts or produce additional prompt variations:

```python
prompt = "A cinematic portrait of a dancer in dramatic lighting"
text = client.generate_text(prompt, max_new_tokens=64, temperature=0.8)
print(text)
```

### Example with NSFW prompt expansions

If you use the optional NSFW module in ComfyUI, you can expand selected labels into explicit prompt text before sending the final prompt to Hugging Face.

```python
from nsfw_pack import NSFW_POSE_EXPANSIONS, NSFW_ACTION_EXPANSIONS
from huggingface_integration import HuggingFaceClient

selected_pose = "arched back on all fours"
selected_action = "moaning expression"
pose_text = NSFW_POSE_EXPANSIONS[selected_pose]
action_text = NSFW_ACTION_EXPANSIONS[selected_action]

prompt = (
    "a photorealistic portrait of a woman, "
    f"{pose_text}, {action_text}, soft focused lighting, ultra high resolution"
)

client = HuggingFaceClient()
client.generate_image(prompt, output_path="nsfw_output.png")
```

Use this integration responsibly and follow Hugging Face terms of service.

## License

[MIT](../LICENSE)

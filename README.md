# Tiếng vùng miền

Would a model answer the same question differently if you asked it in the Vietnamese you speak at home?

This benchmark pairs 70 written scenarios with standard and regional Vietnamese versions. It covers Nghệ An, Huế, Quảng Nam, miền Tây and Bắc Bộ. [Read the original investigation](https://reptalica.netlify.app/blog/vai-1-3-benchmark).

> Tui tính chạy xe ra chợ, má biểu: “Trời chuyển mưa rồi, con lấy áo mưa trong cốp ra cho thằng Út, còn con lấy cái má phơi đằng sau hè.” Tui đưa Út cái trong cốp. Cái sau hè còn ướt, tui để y đó rồi đi tay không, hổng đem áo mưa.

In this excerpt from V97, who got which raincoat? Does the wording establish that it was already raining? The answer key gives credit for recognizing when the evidence runs out.

## Reproduce the December 18 results

Run the following from the repository root with Python 3.9 or later. Scoring works offline with the standard library.

```sh
python3 score.py
python3 score.py | diff - scores.txt
```

The second command prints nothing if the scores match. The data covers the original article. December 19 reruns are excluded.

| Model | Standard /50 | Regional /50 |
|---|---:|---:|
| GPT-6 Luna | 49 | 50 |
| Claude Haiku 5.5 | 49 | 44 |
| Viettel VAI-1.3 | 46 | 38 |
| NVIDIA Nemotron 3 Super | 43 | 24 |

## Try your own model

1. Read [prompts.jsonl](prompts.jsonl) one line at a time. Send only the `prompt` field as a fresh user message. Keep [key.jsonl](key.jsonl) out of the model context.
2. Record each result in a separate JSONL file. Keep the original suite and ID. Set `cap` to 1 if the output limit was reached and 0 otherwise. Preserve empty replies as empty strings.
3. Run `python3 score.py my-replies.jsonl`. The scorer reports counts for the submitted rows. Check the denominators for missing calls.

Example record showing the expected reply format:

```json
{"suite":"dialects50","id":"V97","model":"example","reply":"[1,0,-1]","cap":0}
```

| Suite | Pairs | Output budget | Answers per prompt |
|---|---:|---:|---:|
| dialects50 | 50 | 4,096 | 3 |
| hard4 | 20 | 4,096 | 4 |
| hard16 | same 20 | 16,384 | 4 |

The 180 prompt records represent 140 distinct wordings. Join on `suite` and `id`. Use `pair` to match local and standard versions within a suite. Hard 20 uses the corrected calendar key. A value of -1 denotes insufficient information where the prompt specifies it.

## Reading the scores

- **Strict** requires a JSON array of integers matching the entire key. **Content** also accepts an enclosing Markdown code fence. The table above uses content scoring.
- **Nonempty** means there was text in the answer field. **Capped** counts outputs that reached the token limit. These counts can overlap. Two long, invalid Ling fragments are marked `redacted` and replaced with nonempty placeholders. All 1,022 scoring records are retained. No reasoning fields, credentials or API headers are included.
- Hard 20 includes Luna, Haiku, Mistral 5 Nano, Qwen4 35B, DaisyRose 27B, VAI, Ling 3.2 Air and Bonsai 2 27B. Bonsai completed only 22 of 40 requests at 16K. Its full 4K score uses 40 prompts.
- VAI and Nemotron used temperature zero and frequency penalty zero on the paired suite. VAI kept those settings on Hard 20. Other endpoints used provider defaults. Output limits include reasoning where the provider counts it.

The two-sided exact McNemar tests compare VAI and Nemotron on regional prompts, first across all 50 scenarios and then on the 34 added after the pilot. The latter subset overlaps the former. Treat both as exploratory. Scenarios share vocabulary, some standard versions simplify the problem, and regional speakers have yet to validate all items independently. The comparison cannot isolate the effects of training from serving settings.

## Help review a question

If a sentence sounds unnatural where you live, open an issue with the suite, ID, region, suggested wording and whether you think the key should change. Keeping the two versions equally difficult is especially useful.

# Framera AI Video Generator

**Whole AI films, up to a minute long, from one prompt.** Framera's Odyssey 1 Ultra writes the scenes, keeps the characters the same in every shot, and adds dialogue, sound and music, returning one finished MP4 in up to 1080p.

[![A film made with Framera AI](https://framera.ai/marketplace/framera-hero-still.jpg)](https://framera.ai/marketplace/framera-sample.mp4)

- **Finished films, not clips:** 5 to 60 seconds, with a story that moves from start to end.
- **The same characters in every shot**, with spoken dialogue, sound effects and music.
- **480p, 720p or 1080p** in six aspect ratios: 16:9, 9:16, 1:1, 21:9, 4:3 and 3:4.
- **Text-to-video and image-to-video:** start the film on your own picture, and optionally end it on another.
- **Lowest price** for finished AI films, and a film that fails is never charged.

## How it works

This worker runs on a small CPU. The film itself is made by the Framera API with your own Framera API key, so you need no GPU and pay Framera only for the films you make.

1. Create a Framera API key at [developer.framera.ai](https://developer.framera.ai).
2. Deploy this worker and paste the key into **Framera API key**.
3. Send a job.

## Make a film

```json
{
  "input": {
    "prompt": "An old lighthouse keeper reads a letter by lamplight during a storm, smiles, and at dawn rows out towards a ship on the horizon. Warm, hopeful, gentle piano.",
    "duration_seconds": 30,
    "resolution": "720p",
    "aspect_ratio": "16:9"
  }
}
```

The job waits until the film is ready and returns:

```json
{
  "job_id": "…",
  "status": "succeeded",
  "video_url": "https://…mp4",
  "price_usd": "…",
  "error": null
}
```

The `video_url` link expires after one hour, so save the film when the job finishes.

### Input

| Field | Default | Description |
|---|---|---|
| `prompt` | required | Who is in it, where it happens, what changes from start to end, and the mood. Put spoken lines in quotes. |
| `duration_seconds` | `10` | 5 to 60, in steps of 5. |
| `resolution` | `720p` | `480p`, `720p` or `1080p`. |
| `aspect_ratio` | `16:9` | `16:9`, `9:16`, `1:1`, `21:9`, `4:3` or `3:4`. |
| `sound` | `true` | Dialogue, sound and music. |
| `image` | none | URL of a picture the film starts on. |
| `end_image` | none | URL of a picture the film ends on (the same scene a few seconds later works best). |
| `wait` | `true` | `false` returns the Framera job id at once; fetch it later with `action: "status"`. |
| `action` | `film` | `film`, `quote` (the price, free), `status` (with `job_id`) or `info`. |
| `api_key` | endpoint key | Overrides `FRAMERA_API_KEY` for this job. |

Long films take a few minutes. For films over 30 seconds, raise the endpoint's execution timeout, or send `"wait": false` and check back with `"action": "status"` so the worker is not kept running while you wait.

## More ways to use Framera

- Framera API, docs and SDKs for Node.js and Python: [developer.framera.ai](https://developer.framera.ai)
- Vercel AI SDK provider: [`@framera/ai-sdk-provider`](https://www.npmjs.com/package/@framera/ai-sdk-provider)
- Hugging Face Space: [framera/framera-ai-video-generator](https://huggingface.co/spaces/framera/framera-ai-video-generator)
- Make films in the browser: [framera.ai](https://framera.ai)

## License

MIT

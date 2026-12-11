# Phone-to-computer operation video

[中文](README.zh-CN.md)

[Watch / download the MP4](1211_C_phone_to_pc_single_dual_demo_v1.mp4)

[![Final dual-channel receiver output](video_demo_preview.jpg)](1211_C_phone_to_pc_single_dual_demo_v1.mp4)

## What is visible

The user-supplied recording shows the phone and computer in one shot, the Live RX recording controls, phone WAV playback, a new single-link OUC result and then a new dual-link OUC / HELLO result. The visible successful results have CRC passed badges. It is an operation demonstration, not the hand-drawn model animation.

| Approximate video interval | Visible event |
|---|---|
| Opening | A previous single-link sync-word mismatch remains on screen |
| First approximately 7 seconds | A new single-link capture is started and stopped; OUC appears with CRC passed |
| Approximately 13–20 seconds | A new dual-link capture is made; OUC and HELLO appear with both CRCs passed |

The displayed capture durations are about 5.37 s and 6.35 s: the operator used Stop & decode, not a full automatic 15 s capture. Room, distance, phone-model and volume fields are blank. This clip therefore supports the visible function demonstration, not a controlled range/volume experiment, acquisition-margin certification or a success-rate estimate. Associated new raw WAV/JSON files were not independently matched during this video review. S's final acceptance is not implied.

## File and review scope

Published file: `1211_C_phone_to_pc_single_dual_demo_v1.mp4`. Container duration is about 20.62 s; 1920 × 1080, 30 fps, H.264 / AAC. The original HEVC file was retained unchanged locally. The compatible copy preserves the whole timeline and frame area, with no trimming or cropping; frame rate and encoding were converted and ancillary metadata removed.

The original's 1,226 video frames decoded, and the compatible copy passed complete audio/video decoding. Visual review used spaced frames and full-resolution success frames. The soundtrack was decoded but not transcribed word-for-word. See `video_review.json` for file identities and review boundaries.

The 7.98 MB MP4 is committed directly under `demo/videos/`, within the repository's 10 MB per-file rule. The existing installer is unchanged. The software build's earlier no-physical-test statements describe build-time automated checks; this later video is additional user-provided evidence.

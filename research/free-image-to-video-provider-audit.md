# Free image-to-video provider audit

**Reviewed:** 2026-12-20  
**Budget ceiling:** USD $0.00  
**Status:** No provider approved for production throughput.

## Candidate: Lightricks LTX-2.5 on Hugging Face ZeroGPU

- Official model: https://huggingface.co/Lightricks/LTX-2.5
- Official demo: https://huggingface.co/spaces/Lightricks/LTX-2.5
- The model supports image-to-video and joint audio/video generation.
- The official Space was observed as Running on Zero during this review.
- LTX-2.5 Community License terms must be checked against the actual channel entity and revenue profile before commercial release. The model card describes no-cost commercial/production use under the community license for entities under USD $10M annual revenue; this is not a blanket waiver of all license conditions.
- Official Space implementation uses `@spaces.GPU(duration=_duration, size="xlarge")`.
- The official duration estimator has a 60-second minimum reservation and computes a higher reservation for larger frame counts/resolutions. The official code comments explicitly state that ZeroGPU checks requested duration against the visitor's remaining quota, not only actual runtime.
- Hugging Face's current ZeroGPU documentation states that a free account receives 5 minutes of daily GPU quota; xlarge consumes 2x quota (e.g. a 45-second task consumes 90 seconds).

### Throughput estimate for AnimationStudio

The official LTX-2.5 Space pins the short side of image-to-video output at 832 pixels and preserves portrait ratio up to a 1536-pixel long side. For a five-second, 24fps portrait clip (121 frames), the published reservation formula gives:

`30 + (1536 × 832 × 121 / 1,500,000) + 8 ≈ 141 seconds`

Because the Space requests xlarge, the free-account quota cost is approximately:

`141 × 2 ≈ 282 seconds per five-second portrait clip`

A free account has 300 seconds/day. This leaves capacity for approximately one five-second portrait clip per day, not ten clips per episode or thirty clips for three episodes. The calculation is an estimate from the official public code and quota rules; it is not a measured run against the user's account.

### Decision

**Do not enable LTX-2.5 as AnimationStudio's production provider.** It is a technically suitable proof-of-concept candidate but fails the required throughput by a wide margin under the free quota.

Do not work around this by creating multiple accounts, rotating credentials, using prepaid credits, or allowing paid overages. Do not treat an idle/sleeping public Space as a dependable service. A separate community LTX-2.3 Turbo Space found during research was paused, so it is not a dependable fallback.

## Production gate

The provider remains disabled until a candidate passes all of these checks:

1. Publicly documented free usage that permits automated image-to-video calls.
2. No payment method, paid credits, paid subscription, or automatic overage requirement.
3. Sufficient documented daily quota for the required number of individually animated clips.
4. Stable API access and acceptable queue/runtime limits.
5. Image-to-video support, portrait output, and commercially compatible model/provider terms.
6. Reproducible test with a real source image and saved MP4.
7. Visual inspection confirms subject/environment motion, not camera-only movement.
8. Audio output or a separately verified free sound/music generation and mixing route.
9. Failure/retry handling and quota preflight that cannot incur charges.

Until these checks pass, generation state must remain blocked. Remotion may assemble approved genuine clips, but may not substitute still-image pans/zooms or synthetic slideshow motion.

# CreatorOS render test

This repository checks whether a stock Linux runner can load OpenCode CLI and render a fixed, synthetic animation with Kokoro Michael. The test runs manually or on changes to the test implementation. A successful run produces a temporary public sample artifact and reports the duration and elapsed time.

No account login, model API requests, production scripts, upload credentials, channel data or scheduled publication. The CLI version check is independent of the deterministic renderer. Do not put private footage, prompts or secrets into this public test.

The test downloads Kokoro v1.0 from thewh1teagle/kokoro-onnx and verifies both files before loading them. The voice is am_michael. For local use with the dependencies and model files in the workflow, run python smoke.py.

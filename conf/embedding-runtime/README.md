# Text map runtime

Use `just refresh-text-map` from the repository root. The recipe runs the shared
pipeline with `uv run --project conf/embedding-runtime --frozen` on Python 3.13.
The lock here is independent of the normal site and test environment.

The model is BAAI/bge-large-en-v1.5 at the immutable model revision
`d4aa6901d3a41ba39fb536a557fa166f842b0e09` (512 tokens, 1,024 dimensions).
For an offline refresh, point `HF_HOME` at a populated cache and set
`HF_HUB_OFFLINE=1` and `UV_OFFLINE=1` with dependencies already cached.
The profile binds the local vectors to their encoder. Publication verifies the
saved files without importing the numerical stack.

See [inputs and publication](../../docs/TEXT_MAP_INPUTS.md).

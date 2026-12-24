# Troubleshooting

**Slow.** On a 2-core cloud CPU with AMX, a full-size test took about 7 s of compute per second of audio. Older CPUs are slower. To speed it up: shorten the reference clip to about 8 s (it is decoded again for every line), close other programs, and try `--threads` set to the number of physical cores.

**Not using the GPU.** It runs on the CPU by design, including on Apple Silicon.

**One clip is louder or quieter.** Very short lines vary most. Redo the line, or join it to the next one in the script.

**`check` flags a line that sounds fine.** Its small model mishears names, contractions and quick speech. The user's ear decides.

**Precision.** `--dtype auto` times both formats on this CPU and picks one. Below about 11 GB of memory it stays on bfloat16. The audio codec's precision is always chosen separately, because bfloat16 convolutions are extremely slow on CPUs without native support.

**Killed or out of memory.** Use `--dtype bfloat16` (about 6 GB). float32 needs about 10 GB.

**Model download fails.** Rerun setup to resume. Behind a firewall, download by hand from ModelScope or Hugging Face (`Qwen/Qwen3-TTS-12Hz-1.7B-Base`, including the `speech_tokenizer` folder) into `assets/models/Qwen3-TTS-12Hz-1.7B-Base/`, then rerun setup to verify it. The CustomVoice and VoiceDesign models cannot clone a voice.

**Moved or renamed repo.** Virtual environments store absolute paths. Delete `assets/tools/venv` and rerun setup; the model is kept.

**Intel Mac.** Current PyTorch has no builds for it, so setup will probably fail.

**Garbled words, or words from the reference in the output.** The transcript does not match the recording. Fix it with `add-voice --replace`.

**Does not sound like the person.** Use a cleaner or longer reference (8-15 s), recorded in the target language if possible.

**Flat delivery.** Record a reference with the energy you want. The Base model takes no style instructions.

**Malayalam: the voice breaks up or sounds rough in places.** The overlay cannot follow notes far below the person's own voice, so the reader is kept above 110 Hz (`FLOOR` in `clone.py`). Redo the line first. For a person with a much higher voice, such as most women, try a higher `FLOOR`; this was only tested with a man's voice around 150 Hz.

**Malayalam: does not sound enough like the person.** Add a Malayalam recording, 8-15 s in a quiet room. Models that clone in one step were tried: ZONOS3-Mini came closer to the voice, but the user found its Malayalam artificial and badly pronounced.

**Tone jumps between lines.** Use `--redo` on the odd line, or join very short lines in the script.

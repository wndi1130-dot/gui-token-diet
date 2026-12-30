<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/brand/hero-dark.svg">
  <img src=".github/brand/hero-light.svg" alt="GUI Token Diet banner. Korean tagline: don't read the whole screen, pull out only the piece you need. A big blurred screen (21,116 characters) with one small amber piece (95 characters) lifted out of it." width="100%">
</picture>

# GUI Token Diet

Agents that drive web and desktop apps keep rereading full screenshots and DOM dumps, and that burns a lot of tokens. I wrote this Codex skill to cut that down. If an API, CLI, or file can finish the job, the agent never opens the screen. If it does need the screen, it reads only the evidence the question asks for. Success checks stay in, and so do the checks that really need eyes on pixels.

[한국어](README.md) · [Measurements](references/measurements.md) · [Skill file](SKILL.md) · [1.0 release notes](docs/release-1.0.md)

## Results

I measured on live sites and local fixtures on 2026-07-22, counting how many characters went to the model to answer each question and how many facts came back right.

| Task | Before | After | Success |
|---|---:|---:|---:|
| Repeated web actions | 6 screenshots, 12 calls | 0 screenshots, 2 calls | kept |
| Chrome docs, 3 facts | 21,116 chars | 95 chars, -99.55% | 3/3 kept |
| Changwon city notice, 4 facts | 23,332 chars | 180 chars, -99.23% | 4/4 kept |
| Korea National Arboretum, 4 facts | 2,917 chars | 109 chars, -96.26% | 4/4 kept |
| Delayed DOM / SPA-style UI | no completed baseline | 28,418→2,510 chars | **6/7, failed** |

The last row is a failure. On the dynamic UI one of seven checks broke, and the baseline run never finished either, so I don't use it as evidence that success holds up on dynamic pages.

Characters and UTF-8 bytes are stand-ins I can observe. They aren't billed tokens. These are results from a handful of sites, not a promise about every site.

## Getting started

Clone straight into your Codex skills folder (Windows PowerShell):

```powershell
git clone https://github.com/wndi1130-dot/gui-token-diet.git "$env:USERPROFILE\.codex\skills\gui-token-diet"
```

Or download `dist/gui-token-diet-codex-v1.0.0.zip` and unzip it so you end up with the path below. The ZIP's SHA-256 is in the [release notes](docs/release-1.0.md#배포-zip-sha-256).

```text
%USERPROFILE%\.codex\skills\gui-token-diet\SKILL.md
```

You can also try the filter script on its own. It needs Python 3. Pass one `--pattern` per fact and it prints only the matching lines.

```powershell
python scripts/filter_snapshot.py snapshot.txt --pattern "Minimum version" --pattern "Last updated"
```

Add `--json` for the full report, which lists missing, duplicate, and ambiguous matches. It reads BOM-marked UTF-16 snapshots too (what PowerShell 5.1 writes with `>`), and if it can't decode a file it tells you to save it again as UTF-8.

## How it works

- If a connector, API, CLI, or file path can finish the whole task, the agent doesn't open the GUI.
- One or two facts that are already narrowly scoped get checked directly, without the reference files or the script.
- For a large DOM or accessibility tree, it returns only the evidence each question needs.
- Repeated actions get batched, then checked once against a single trustworthy final state.
- Screenshots aren't banned. When only pixels can answer, as with overlap, clipping, or a canvas, it looks at just the region it needs.
- A missing fact, empty evidence, a duplicated requirement, multiple matches, or truncated output never counts as a silent success.

## Limits

- It did not pass on dynamic UI (the 6/7 in the table above).
- I didn't measure exact billed tokens. Characters and bytes are stand-ins.
- Problems you can only see in pixels, like a clipped canvas, don't show up in the DOM or accessibility tree. For those the agent takes one screenshot of the region it needs.
- Live-site numbers drift when the sites change, so they aren't part of the automated checks. I re-check them by hand once per release.

## Validation

```powershell
python -m unittest discover -s scripts -p "test_*.py" -v
python scripts/run_release_evals.py
```

The first line runs the 15 filter regression tests. The second runs the release gates, which need no network. The [measurements file](references/measurements.md#결정형-릴리스-게이트) lists what the gates check.

## More

- [references/measurements.md](references/measurements.md): per-site measurement conditions, failures and counterexamples, and the environment at the time
- [docs/release-1.0.md](docs/release-1.0.md): what changed in 1.0, repository layout, release ZIP fingerprint
- [references/chrome.md](references/chrome.md), [references/chrome-setup.md](references/chrome-setup.md): Chrome work and CDP setup
- [references/hancom.md](references/hancom.md), [references/site-tools.md](references/site-tools.md): Hancom Hangul and per-site tools

Most of the writing under `references/` and `docs/` is in Korean.

## License

No license has been granted yet. The repository is publicly readable, but reuse rights remain reserved until a license is added.

<sub>Made by [Gwijebi](https://wndi1130-dot.github.io/).</sub>

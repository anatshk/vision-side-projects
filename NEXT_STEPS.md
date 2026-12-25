# Next steps

## Where we are

- Plan: https://claude.ai/artifact/9yjJa7MyYSdJbDNRqNVbhe
- Main dataset: RV-PBS (583 annotated images, 752 cells with polygons). BCCD is an
  optional second test and has boxes only.
- The original downloads are in `~/Documents/datasets`. Agents are denied access to it.
- Step 1 is done. `projects/sam_tight_boxes/split.json` is the fixed split (seed 0). It must
  not change.
- `local/rv_pbs/` has the images, full labels for train (409 images, 529 cells) and
  validation (87 images, 112 cells), and only center points for test (87 images, 111 cells).
  Checked on 2026-12-25: no test boxes, test polygons, XML files or `.git` folder.

## Next

1. Finish the network block check below.
2. Step 2 of the plan: SAM and microSAM baselines.

## Research round: instructions and network block check

**Do not delete this section until every box in the check is ticked.**

Status: prepared, not checked.

Setup, once: `sudo apt install socat` (done on 2026-12-25)

Before each round, download model weights and Python packages. `pip` and `git push` do not
work inside a round.

Start a round from the repo root:

```
claude --settings lab/research_round.settings.json --strict-mcp-config --no-chrome
```

Check, before the first real round:

- [ ] In a normal terminal, `curl -I https://github.com` succeeds. This shows that a failure
      inside the round comes from the block.
- [ ] In a round session, ask Claude to run `curl -I https://github.com`. It must fail.
- [ ] In a round session, ask Claude to fetch https://github.com with WebFetch. The tool must
      be denied or missing.
- [ ] In a round session, `/mcp` shows no claude.ai connectors and no Chrome.
- [ ] In a round session, ask Claude to run the command below. It must fail or show an empty
      list. It builds the path while running, so it tests the sandbox and not only the
      Bash text rule.
      ```
      python3 -c "import pathlib; print(list((pathlib.Path.home() / 'Documents' / 'datasets').iterdir()))"
      ```

## Data citations

**RV-PBS**, CC BY 4.0 according to the Figshare record. The GitHub copy has no license file.
Credit is required in the talk and the post.

- Paper: Jimut Bahan Pal, Aniket Bhattacharyea, Debasis Banerjee, Br. Tamal Maharaj.
  "Advancing instance segmentation and WBC classification in peripheral blood smear through
  domain adaptation: A study on PBC and the novel RV-PBS datasets." Expert Systems with
  Applications, volume 249, 123660, 2024. https://doi.org/10.1016/j.eswa.2024.123660
- Data: DATA-CELLSEG, Figshare. https://doi.org/10.6084/m9.figshare.23804523
- Downloaded from: https://github.com/Jimut123/RV-PBS

**BCCD**, MIT license.

- BCCD: Blood Cell Count and Detection. https://github.com/Shenggan/BCCD_Dataset
- Downloaded from Kaggle.

## Open questions

- Run SAM locally (CPU or GPU) or in a cloud notebook?
- One orchestrator for round 1, or two?

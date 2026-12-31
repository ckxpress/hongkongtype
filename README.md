# Hong Kong Type 香港字

A digital revival of Hong Kong Type (香港字), the 19th-century Chinese letterpress typeface cast at the Anglo-Chinese College (英華書院) in Hong Kong. The outlines are traced from printed pages.

## Fonts

| File | Characters | Method |
| --- | --- | --- |
| `fonts/HongKongType-0.2.1.otf`, `.woff2` | 4,355 | Each character is traced from one real printing. Ink spread, nicks and thin strokes are kept. |
| `fonts/HongKongTypeTrial.otf` | 1,941 | First trial (0.1). Each character is averaged from several printings, so it is smoother. |

The two install under different family names, "Hong Kong Type" and "Hong Kong Type Trial".

## Source

The characters come from scans of volumes 1 to 3 of Wilhelm Lobscheid's *English and Chinese Dictionary* (英華字典, 1866–69). A character is about 52 pixels tall in the scans. Scans of the reference books are listed in [`ref/`](ref/README.md); those of volumes 2 and 3 are for non-commercial use only. `data/sources.csv` lists the scan and position each 0.2 character was traced from.

## Known gaps

- There is no punctuation or Latin.
- Some common characters are missing, including 玄 啲 咗 冇 嘢 她 它 站 組.
- A few characters are variant forms mapped to the common code point, for example 决 for 決.
- The densest characters partly fill in, because of the scan resolution.
- Characters were identified by OCR and checked by eye. Some may still be mislabelled.

## Tester page

Try the font at <https://ckxpress.github.io/hongkongtype/>. The page's files are in `docs/`.

## Scripts

`scripts/` holds the 0.2 pipeline and `scripts/v0.1/` the first trial's. These are working scripts with fixed file names, kept as a record of the method, not a packaged tool. The scans and intermediate files are needed to run them.

1. `v1.py`, `prep.py`: extract and normalise page images
2. `lines.py`, `ocr2.py`: split columns and lines, then read them with PP-OCRv6
3. `crop2.py`, `stack.py`, `stack2.py`: cut out every character and group the printings
4. `label.py`, `dec.py`, `map2.py`: check identities; `data/map2.json` is the result
5. `trace2.py`, `pick.py`, `build3.py`, `final.py`: choose one printing, remove neighbouring ink, trace, apply manual fixes
6. `font2.py`, `licence.py`, `page.py`: build the font files, add the licence notice, make the tester page
7. `sheet.py`, `proof.py`, `flat.py`, `cmp.py`: proofing

## Licence

The fonts and everything else in this repository, except the library scans in `ref/` and in the releases, are licensed under the [SIL Open Font License 1.1](OFL.txt). You may use, change and share them, including in commercial work, but not sell the fonts by themselves. Fonts made from them must stay under the same licence.

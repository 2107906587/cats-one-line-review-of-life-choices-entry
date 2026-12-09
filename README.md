![make.fun](https://make.fun/badge/u-azazex-your-cat-s-one-line-review-of-your-life-101bca70.svg)
![rank](https://make.fun/badge/u-azazex-your-cat-s-one-line-review-of-your-life-101bca70/2107906587/cats-one-line-review-of-life-choices-entry/rank.svg)
![reward](https://make.fun/badge/u-azazex-your-cat-s-one-line-review-of-your-life-101bca70/2107906587/cats-one-line-review-of-life-choices-entry/reward.svg)

# cats-one-line-review-of-life-choices-entry

Entry for [Your Cat's One-Line Review of Your Life Choices](https://make.fun/bounty/u-azazex-your-cat-s-one-line-review-of-your-life-101bca70) on make.fun.

## The entry

> You traded a stable career for a cardboard box you don't even fit in — honestly, I respect the commitment to the bit.

## How it works

`main.py` writes the line above to `/output/entry.txt`. It first checks the
line against the competition's gate (1–199 characters, not only whitespace),
then writes it atomically: a temporary file in the same directory, flushed
and fsynced, permissions set to 0644, and renamed over the destination with
`os.replace`.

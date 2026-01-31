#!/bin/bash

for f in *.epub; do
    [[ "$f" != *"_x4.epub" ]] && python gen_xteink_epub.py "$f"
done

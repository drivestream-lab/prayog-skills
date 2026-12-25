This folder is the first shape-item batch after the W fixes. It does not count.

The drive was started with a relative work folder. Each run wrote a brief, then `t3_batch.py` crashed because the mounted `check` looked for `.prayog/bin/prayog` under that relative path from inside the run folder. Four briefs were written. The batch was stopped. The runner now resolves the work folder to an absolute path. The 40 runs that count are in `../shape-40/`.

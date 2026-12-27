# Fuzzing

`fuzz_convert.py` feeds arbitrary text to `convert.convert_hpgl` with
[atheris](https://github.com/google/atheris) and checks that the result has no
multi-point `PD` left, no empty or padded commands, ends with `;`, and does not
change when converted again. Only an odd number of `PD` coordinates may raise
(`ValueError`).

```sh
pip install --only-binary :all: --require-hashes -r .github/requirements-fuzz.txt
mkdir -p fuzz/work/convert
python fuzz/fuzz_convert.py -max_total_time=60 fuzz/work/convert fuzz/corpus/convert
```

CI (`.github/workflows/fuzz.yml`) runs it for 60 s on pull requests and pushes,
and for 600 s nightly.

# Guppy FT examples

Here are some example notebooks which demonstrate some of the key features in Guppy FT.

The examples are [marimo](https://marimo.io/) notebooks stored as Python files in
the `examples/` directory. Open one from the repository root with:

```sh
uv run --group examples marimo edit examples/steane_encoding.py
```

Run a notebook as a script with `uv run --group examples python examples/steane_encoding.py`.

```{toctree}
:maxdepth: 1

examples/steane_encoding
examples/iceberg_encoding
examples/comparator_rz_steane
examples/logical_program
examples/clifford_verification
```

Download the marimo source files:

- {download}`Steane encoding <examples/steane_encoding.py>`
- {download}`Iceberg encoding <examples/iceberg_encoding.py>`
- {download}`Comparator-based Rz synthesis <examples/comparator_rz_steane.py>`
- {download}`Logical programs <examples/logical_program.py>`
- {download}`Clifford verification <examples/clifford_verification.py>`

# SPDX #1105: field-status example for SPDX 3.0.1

This synthetic fixture uses only conventional SPDX Annotation nodes.
The JSON statement uses the same three keys as the earlier 3.1 draft
experiment: convention, field, status. It uses actual 3.0.1 property IRIs
for originatedBy and verifiedUsing, and deliberately omits a tool-version
marker because the released Tool has no corresponding field.

The example convention identifier is illustrative. The statement is not
an adopted SPDX rule and does not satisfy a check that expects a native
producer or hash. The fixture contains no withheld value.

Replay: python replay.py RELEASED_RDF_DIRECTORY RELEASED_JSON_SCHEMA [BASELINE]
Run with RDFLib, PySHACL and jsonschema. The optional baseline was checked
against the public #498 head 2f2281951f05553d8f59dc46638d2f0a20fee822,
tests/data/cisa2026/baseline_spdx3.json (Git blob
99fb4129c473bfb1b22bb0de9fe49a919f523995). The baseline is not redistributed.

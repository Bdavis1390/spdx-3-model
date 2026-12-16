"""SPDX #1105: two field-status examples on the released SPDX 3.0.1 model."""
import copy
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from pyshacl import validate
from rdflib import Graph, Namespace, URIRef

root = Path(__file__).resolve().parent
source, schema_file = map(Path, sys.argv[1:3])
context = json.loads((source / "spdx-context.jsonld").read_text())["@context"]
validator = Draft202012Validator(json.loads(schema_file.read_text()))
model = Graph().parse(source / "spdx-model.ttl")
C = Namespace("https://spdx.org/rdf/3.0.1/terms/Core/")
fields = {"originatedBy": "unknown", "verifiedUsing": "withheld"}

def mark(doc, pkg):
    for term, status in fields.items():
        pkg.pop(term, None)
        doc["@graph"].append({
            "type": "Annotation",
            "spdxId": pkg["spdxId"] + "-field-status-" + term,
            "creationInfo": pkg["creationInfo"],
            "subject": pkg["spdxId"],
            "annotationType": "other",
            "contentType": "application/json",
            "statement": json.dumps({
                "convention": "https://example.com/field-status/v1",
                "field": str(C[term]),
                "status": status,
            }, sort_keys=True),
        })

def check(label, doc, pkg, marked):
    validator.validate(doc)
    graph = Graph().parse(
        data=json.dumps({**doc, "@context": context}), format="json-ld")
    ok, _, report = validate(graph, shacl_graph=model, ont_graph=model, advanced=True)
    assert ok, report
    subject = URIRef(pkg["spdxId"])
    found = {}
    if marked:
        assert not any(graph.objects(subject, C.originatedBy))
        assert not any(graph.objects(subject, C.verifiedUsing))
        for term in fields:
            note, = [a for a in graph.subjects(C.subject, subject)
                     if json.loads(str(graph.value(a, C.statement))).get("field") == str(C[term])]
            assert set(graph.objects(note, C.subject)) == {subject}
            d = json.loads(str(graph.value(note, C.statement)))
            assert d == {"convention": "https://example.com/field-status/v1",
                         "field": str(C[term]), "status": fields[term]}
            found[term] = d["status"]
    else:
        assert all(any(graph.objects(subject, C[t])) for t in fields)
    print(f"{label}: JSON Schema PASS, SHACL PASS, RDF checks PASS {found}")

sample = json.loads((root / "field-status-3.0.1.jsonld").read_text())
check("Standalone synthetic fixture", sample,
      next(n for n in sample["@graph"] if n["type"] == "software_Package"), True)
if len(sys.argv) > 3:
    doc = json.loads(Path(sys.argv[3]).read_text())
    package = next(n for n in doc["@graph"] if n.get("name") == "example-app")
    check("PR #498 unchanged baseline", doc, package, False)
    doc = copy.deepcopy(doc)
    package = next(n for n in doc["@graph"] if n.get("name") == "example-app")
    mark(doc, package)
    check("PR #498 baseline with both markers", doc, package, True)
    for p in (n for n in doc["@graph"] if n["type"] == "software_Package" and n is not package):
        assert all(p.get(t) for t in fields)
    print("Other package fields preserved; no tool-version marker added.")

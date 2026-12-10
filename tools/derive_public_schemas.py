"""Derive the public request and response schemas from the maintainers' working schemas.

The maintainers keep fuller working schemas. Besides the public format they carry
implementation-specific material that is not part of this standard: identifiers of
particular calculation engines, the rules that tie those engines to their inputs,
engine diagnostics and engine output blocks. This script builds the public schemas from
them by keeping only what is listed here. Nothing is renamed or added, except that:

* free-text descriptions of the working schemas are dropped and the public
  descriptions below are written in their place;
* a few schemas are replaced by their public form (OVERRIDES);
* `$schema`, `$id` and `title` are set for this repository.

Usage (maintainers):

    python tools/derive_public_schemas.py <working-request.json> <working-response.json> <working-operation-error.json> [out-dir]

Default out-dir is `schema/`. The output is deterministic: the same input gives the same bytes.
"""
import copy
import json
import sys
from pathlib import Path

VERSION = "1.1.0"
BASE = "https://github.com/neutrix-open/lashing-standard/schema/"

# ---------------------------------------------------------------------------------------------
# What is kept. Key: "#" for the document root, otherwise a $defs name. Value: the kept
# property names (None keeps the definition as it is). A definition that is not listed is
# dropped, and so is every reference to it.
# ---------------------------------------------------------------------------------------------
REQUEST_KEEP = {
    "#": ["schemaVersion", "requestId", "sessionId", "target", "outputOptions", "calculation", "units",
          "vessel", "loading", "hatchNumber", "equipment", "bays", "stacksOnDeck",
          "stacksInHold", "classOptions", "extensions"],
    "ruleTarget": None,
    "outputOptions": ["mode"],
    "calculation": ["loadCaseIds", "solver", "acceleration"],
    "units": None,
    "vessel": ["vesselId", "lpp", "loa", "ruleLength", "distanceAetoAp", "breadth", "depth", "speed", "cb",
               "cbProvenance", "cwl", "displacement", "draftSummer", "draftMax", "designDraft",
               "maximumTiersOnDeck", "scantlingDraft", "lcg", "lcf", "tcg", "vcg", "hasBilgeKeels",
               "bilgeKeelArea", "bilgeKeelHeight", "antiRollingTankFactor", "rollCenter", "pitchCenter", "dnvgl"],
    "vesselDnvglOptions": None,
    "csaPlanParameterProvenance": None,
    "loading": None,
    "equipment": None,
    "rodSpec": None,
    "twistlockSpec": ["type", "height", "gapLateral", "gapVertical", "horizontalSwl", "verticalSwl",
                      "verticalCompressionSwl", "swlProvenance", "strengthCertification", "stiffness"],
    "swlProvenance": None,
    "propertyProvenance": None,
    "containerPropertyProfile": ["version", "applicability", "rackingStiffness", "permissibleForces"],
    "containerPropertyApplicability": None,
    "rackingStiffness": None,
    "bay": ["bayNo", "longarFlag", "lcg", "deckRows", "holdRows"],
    "stack": ["bayNo", "rowNo", "tcg", "bottomZ", "cellGuides", "windScreenBelow", "bayStacks", "slots"],
    "bayStackWeight": None,
    "slot": None,
    "cell": ["cellPos", "longarFlag", "weight", "height", "length", "width", "doorSide", "isoSizeType",
             "propertyProfileId", "cgRatio", "windHeightRatio", "windExposure", "twistlocks", "twistlockId",
             "rackingStiffness", "acceptanceContext", "lashings"],
    "cellAcceptanceContext": ["isoContainerConstruction", "dnv"],
    "windExposure": None,
    "windFace": None,
    "windSideFace": None,
    "twistlockPlacement": None,
    "lashingDevice": ["rodId", "corner", "dx", "dy", "dz", "angle", "totalLength", "pretension", "style",
                      "securingPoint"],
    "nullableSecuringPoint": None,
    "nullableSecuringPoint/oneOf/1": ["x", "y", "z", "stiffness", "bridgeTier", "effectiveStiffness", "pointId", "transverseDeformation", "transverseStiffness",
                                      "longitudinalDeformation", "supportElevation", "bridgeId",
                                      "bridgeBaseElevation", "provenance"],
    "securingPointProvenanceEntry": None,
    "classOptions": ["ruleEdition", "permissibleForces", "abs", "bv", "dnvgl"],
    "permissibleForces": None,
    "containerAllowables": None,
    "absOptions": None,
    "routeOption": None,
    "bvOptions": None,
    "dnvglOptions": ["routeId", "individualRouteFactor", "withWind", "windInputMode", "verticalClearance",
                     "twistlockHeight", "longitudinalAccelerationReference"],
    "dnvLongitudinalAccelerationReference": None,
    "extensions": None,
    "corner": None,
    "cornerBottom": None,
}

RESPONSE_KEEP = {
    "#": ["schemaVersion", "requestId", "sessionId", "status", "target", "ruleEdition", "outputMode",
          "elapsedMs", "warnings", "errors", "provenance", "loadCombinationCoverage", "simple", "detail",
          "operationOutcome", "extensions"],
    "ruleTarget": None,
    "issue": None,
    "loadCombinationCoverageItem": ["loadCaseId", "face", "sourceFace", "runId", "condition", "direction",
                                    "status", "reasonCode"],
    "operationOutcome": None,
    "provenance": ["standard", "standardVersion", "solverProvider", "solverMethod", "solverModelVersion",
                   "solverCommit", "accelerationProvider", "accelerationMethod", "accelerationRuleEdition",
                   "accelerationOutputBasis", "shipMotionComponentScope", "angularAccelerationOutput",
                   "dnvglRoute", "schemaCompatibility", "windInputMode", "windRuleBasis", "windGeometryScope",
                   "windDirectionScope", "windIncidence", "windLoadCombinationScope"],
    "dnvglRouteSelection": None,
    "simple": ["schemaVersion", "rule", "ruleEdition", "vesselId", "hatchNumber", "allowables", "stacks"],
    "simpleStack": None,
    "simpleContainer": None,
    "nullableFace": None,
    "loadCase": None,
    "check": ["item", "location", "equipmentId", "equipmentType", "lashingEquipmentId", "inputIndex",
              "rodIdentity", "sourceChannel", "position", "corner", "interfaceBelowTierIndex", "angleDeg",
              "lashingType", "value", "sense", "transverseDirection",
              "longitudinalDirection", "allowable", "percent", "status", "forceEvidenceStatus",
              "forceEvidenceReference", "allowableBasis", "allowableReference", "acceptanceRuleEdition",
              "approvalEligible", "approvalStatus", "approvalReasonCode", "unit", "vector", "vectorSource",
              "vectorReasonCode", "axialForce"],
    "compactSimple": None,
    "compactFace": None,
    "compactLoadCase": None,
    "compactCheck": None,
    "nullableDetail": None,
    "shipMotion": None,
    "detailStack": None,
    "stackAcceleration": None,
    "tierAcceleration": None,
    "namedAccelerationState": None,
    "detailContainer": None,
    "containerGeometry": None,
    "detailLoadCase": ["loadCaseId", "runId", "inputDigest", "sourceFace", "condition", "face", "column",
                       "windDirection", "statusCode", "statusDescription", "resultType", "results",
                       "appliedLoad"],
    "detailResults": None,
    "lc2DirectionalStructuralResults": None,
    "lc2StructuralResult": ["cornerPostCompression", "directVerticalContactForceContainerBottom",
                            "directFittingVerticalTensionContainerBottom",
                            "directFittingVerticalTensionContainerBottomCorner",
                            "foundationSupportCompressionByCorner", "lashingElements"],
    "lc2EnvelopeResult": None,
    "transverseDirection": None,
    "longitudinalDirection": None,
    "verticalDirection": None,
    "directionalTransverseRackingByFrame": None,
    "signedEndFrameRacking": None,
    "directionalSignedVerticalContactForceByCorner": None,
    "signedBottomFittingContactByCorner": None,
    "directionalTransverseRackingBreakdownByFrame": None,
    "endFrameRackingBreakdown": None,
    "rackingBreakdown": None,
    "governingDirections": None,
    "numericLocations": None,
    "forceVector": None,
    "cornerPostResult": None,
    "absHoldCellGuideStack": None,
    "extensions": None,
}

# The operation-error document: what a program writes when no response can be produced.
OPERATION_ERROR_KEEP = {
    "#": ["schemaVersion", "status", "errors", "warnings", "operationOutcome"],
    "issue": None,
    "operationOutcome": None,
}
OPERATION_ERROR_OVERRIDES = {
    "/$defs/issue/properties/path": {"type": ["string", "null"]},
    # One operation only: a calculation. Phases of other operations and of the maintainers'
    # comparison runs are not part of this standard.
    "/$defs/operationOutcome/properties/operation": {"const": "calculate"},
    "/$defs/operationOutcome/properties/phase": {"enum": ["invocation", "input", "parse", "validation", "output",
                                                          "cancelled"]},
    # The working rules that tie exitCode to status, phase and exitClass, without those phases and
    # operations.
    "/$defs/operationOutcome/allOf": [
        {"if": {"properties": {"exitCode": {"const": 2}}},
         "then": {"properties": {"status": {"const": "failed"}, "phase": {"enum": ["invocation", "input", "output"]},
                                 "exitClass": {"const": "operationFailed"}}}},
        {"if": {"properties": {"exitCode": {"const": 3}}},
         "then": {"properties": {"status": {"const": "failed"}, "phase": {"enum": ["parse", "validation"]},
                                 "exitClass": {"const": "invalidInput"}}}},
        {"if": {"properties": {"exitCode": {"const": 5}}},
         "then": {"properties": {"status": {"const": "cancelled"}, "phase": {"const": "cancelled"},
                                 "exitClass": {"const": "cancelled"}}}},
    ],
}

# Values that appear only in conditional rules (not in a kept enumeration) and are public.
EXTRA_VOCABULARY = {
    "lashingTensionEndEnvelope", "lockingDeviceVerticalTension", "foundationCornerPostLoad",
    "lockingDeviceVerticalSwl", "lockingDeviceVerticalCompressionSwl",
    "individual", "lower", "upper", "kN",
}

# Public forms that replace the working schema at a JSON pointer (applied after keeping).
REQUEST_OVERRIDES = {
    "/$defs/lashingDevice/properties/style": {"enum": ["cross", "external", "vertical", None]},
    "/$defs/vessel/properties/antiRollingTankFactor": {"type": ["number", "null"], "minimum": 0, "maximum": 1},
    "/$defs/bay/properties/longarFlag": {"type": "integer", "enum": [0, 1, 2, 3]},
    "/$defs/bayStackWeight/properties/longarFlag": {"type": "integer", "enum": [0, 1, 2, 3]},
    "/$defs/cell/properties/longarFlag": {"type": "integer", "enum": [0, 1, 2, 3]},
    "/$defs/dnvglOptions/properties/individualRouteFactor": {"type": ["number", "null"], "exclusiveMinimum": 0, "maximum": 1},
    "/$defs/dnvglOptions/allOf/0/then/properties/individualRouteFactor": {"type": "number", "exclusiveMinimum": 0, "maximum": 1},
    "/properties/schemaVersion": {"const": VERSION},
    "/$defs/ruleTarget": {"enum": ["ABS", "BV", "DNVGL"]},
    "/$defs/outputOptions/properties/mode": {"enum": ["simple", "detail", "both", "compact"]},
    "/$defs/calculation/properties/solver": {
        "type": "object", "required": ["provider", "method", "modelVersion"],
        "properties": {"provider": {"type": "string", "minLength": 1},
                       "method": {"type": "string", "minLength": 1},
                       "modelVersion": {"type": "string", "minLength": 1}},
        "additionalProperties": True},
    "/$defs/calculation/properties/acceleration": {
        "type": "object", "required": ["provider", "method", "ruleEdition"],
        "properties": {"provider": {"type": "string", "minLength": 1},
                       "method": {"type": "string", "minLength": 1},
                       "ruleEdition": {"type": "string", "minLength": 1}},
        "additionalProperties": True},
    "/$defs/nullableSecuringPoint/oneOf/1/not": None,
    "/$defs/calculation/allOf": None,
    "/$defs/cellAcceptanceContext/properties/dnv/anyOf": None,
    "/$defs/dnvglOptions/properties/routeId": {"enum": [
        None, "unrestricted", "individual", "asia-europe", "pacific-atlantic", "pacific",
        "north-sea-mediterranean-short-sea", "north-atlantic", "intra-asia", "north-sea-baltic",
        "europe-south-america-east-coast", "europe-west-africa", "asia-europe-cape-of-good-hope"]},
    "/$defs/cellAcceptanceContext/properties/dnv/required": ["cornerPostCompressionBasis"],
    "/$defs/extensions": {"type": "object", "additionalProperties": True},
}

RESPONSE_OVERRIDES = {
    "/$defs/dnvglRouteSelection/properties/transverseAccelerationReductionFactor": {"type": "number", "exclusiveMinimum": 0, "maximum": 1},
    "/$defs/shipMotion/properties/routeReductionFactor": {"type": ["number", "null"], "exclusiveMinimum": 0, "maximum": 1},
    "/$defs/check/properties/location": {"enum": ["fore", "aft", "port", "starboard", "other"]},
    "/$defs/loadCase/properties/face": {"enum": ["fore", "aft", "port", "starboard", "other"]},
    "/properties/schemaVersion": {"const": VERSION},
    "/$defs/simple/properties/schemaVersion": {"const": VERSION},
    "/properties/outputMode": {"enum": ["simple", "detail", "both", "compact"]},
    "/$defs/ruleTarget": {"enum": ["ABS", "BV", "DNVGL"]},
    "/$defs/provenance/properties/standardVersion": {"const": VERSION},
    "/$defs/provenance/properties/solverMethod": {"type": "string", "minLength": 1},
    "/$defs/operationOutcome/properties/phase": {"enum": ["completed", "validation", "execution", "cancelled"]},
    "/$defs/operationOutcome/properties/exitCode": {"enum": [0, 1, 2, 3, 5]},
    "/$defs/operationOutcome/properties/exitClass": {
        "enum": ["completed", "executionFailed", "operationFailed", "invalidInput", "cancelled"]},
    "/$defs/compactCheck/propertyNames": {"enum": [
        "item", "location", "position", "corner", "inputIndex", "equipmentId", "lashingEquipmentId",
        "interfaceBelowTierIndex", "rodIdentity", "sourceChannel", "transverseDirection", "longitudinalDirection",
        "value", "unit", "allowable", "percent", "status", "forceEvidenceStatus", "approvalEligible",
        "approvalStatus", "approvalReasonCode", "sense"]},
    "/$defs/extensions": {"type": "object", "additionalProperties": True},
}

ANNOTATIONS = ("description", "$comment", "title", "examples")


def strip_annotations(node, in_properties=False):
    """Drop free text; keep property *names* that happen to be called like an annotation."""
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if not in_properties and key in ANNOTATIONS:
                continue
            out[key] = strip_annotations(value, in_properties=(key in ("properties", "$defs", "dependentRequired")
                                                               and not in_properties))
        return out
    if isinstance(node, list):
        return [strip_annotations(v) for v in node]
    return node


def keep_properties(schema, names):
    props = schema.get("properties", {})
    missing = [n for n in names if n not in props]
    if missing:
        raise SystemExit(f"working schema lacks kept properties {missing}")
    schema["properties"] = {n: props[n] for n in names}
    if "required" in schema:
        schema["required"] = [r for r in schema["required"] if r in names]
    for key in ("anyOf", "oneOf"):
        # anyOf/oneOf of "required" alternatives that name a dropped property lose that alternative
        if key in schema and all(isinstance(a, dict) and set(a) == {"required"} for a in schema[key]):
            schema[key] = [a for a in schema[key] if all(r in names for r in a["required"])]


def refs_in(node):
    found = set()
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/$defs/"):
            found.add(ref[len("#/$defs/"):])
        for value in node.values():
            found |= refs_in(value)
    elif isinstance(node, list):
        for value in node:
            found |= refs_in(value)
    return found


DEAD = object()


def drop_dead_refs(node, kept):
    """Remove every branch, property or rule that refers to a dropped definition.

    Returns DEAD for a schema that cannot exist without a dropped definition; the property,
    branch or rule holding it is then dropped too."""
    if isinstance(node, list):
        return [drop_dead_refs(v, kept) for v in node]
    if not isinstance(node, dict):
        return node
    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/$defs/") and ref[len("#/$defs/"):] not in kept:
        return DEAD
    node = dict(node)
    if "if" in node and not refs_in({k: node[k] for k in ("if", "then", "else") if k in node}) <= kept:
        for k in ("if", "then", "else"):
            node.pop(k, None)
    if "allOf" in node:
        node["allOf"] = [a for a in node["allOf"] if refs_in(a) <= kept]
        node["allOf"] = [a for a in (drop_dead_refs(a, kept) for a in node["allOf"]) if a not in ({}, DEAD)]
        if not node["allOf"]:
            del node["allOf"]
    for key in ("oneOf", "anyOf"):
        if key in node:
            branches = [b for b in (drop_dead_refs(b, kept) for b in node[key]) if b is not DEAD]
            if not branches:
                return DEAD
            if len(branches) == 1 and set(node) == {key}:
                return branches[0]
            node[key] = branches
    for key in ("properties", "patternProperties"):
        if key in node:
            cleaned = {p: drop_dead_refs(s, kept) for p, s in node[key].items()}
            dead = [p for p, s in cleaned.items() if s is DEAD]
            node[key] = {p: s for p, s in cleaned.items() if s is not DEAD}
            if "required" in node:
                node["required"] = [r for r in node["required"] if r not in dead]
    for key in ("items", "additionalProperties", "contains", "not"):
        if key in node:
            node[key] = drop_dead_refs(node[key], kept)
            if node[key] is DEAD:
                return DEAD
    return {k: (v if k in ("properties", "patternProperties", "oneOf", "anyOf", "items",
                           "additionalProperties", "contains", "not") else drop_dead_refs(v, kept))
            for k, v in node.items()}


RULE_KEYS = ("allOf", "if", "then", "else", "not")


def vocabulary(node, acc=None):
    """Every string a kept enum or const admits, outside conditional rules."""
    acc = set() if acc is None else acc
    if isinstance(node, dict):
        if "enum" in node:
            acc |= {v for v in node["enum"] if isinstance(v, str)}
        if isinstance(node.get("const"), str):
            acc.add(node["const"])
        for key, value in node.items():
            if key not in RULE_KEYS:
                vocabulary(value, acc)
    elif isinstance(node, list):
        for value in node:
            vocabulary(value, acc)
    return acc


def rule_strings(node, acc=None):
    acc = set() if acc is None else acc
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "const" and isinstance(value, str):
                acc.add(value)
            elif key == "enum":
                acc |= {v for v in value if isinstance(v, str)}
            elif key == "pattern":
                acc.add(value)
            else:
                rule_strings(value, acc)
    elif isinstance(node, list):
        for value in node:
            rule_strings(value, acc)
    return acc


def rule_properties(node, acc=None):
    acc = set() if acc is None else acc
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "properties" and isinstance(value, dict):
                acc |= set(value)
                for sub in value.values():
                    rule_properties(sub, acc)
            elif key == "required" and isinstance(value, list):
                acc |= set(value)
            else:
                rule_properties(value, acc)
    elif isinstance(node, list):
        for value in node:
            rule_properties(value, acc)
    return acc


def all_property_names(node, acc=None):
    acc = set() if acc is None else acc
    if isinstance(node, dict):
        if isinstance(node.get("properties"), dict):
            acc |= set(node["properties"])
        for value in node.values():
            all_property_names(value, acc)
    elif isinstance(node, list):
        for value in node:
            all_property_names(value, acc)
    return acc


def filter_rules(node, vocab, names):
    """Keep a conditional rule only when everything it names is still part of the public schema."""
    if isinstance(node, list):
        return [filter_rules(v, vocab, names) for v in node]
    if not isinstance(node, dict):
        return node
    node = {k: filter_rules(v, vocab, names) for k, v in node.items()}

    local = set(node.get("properties", {})) if isinstance(node.get("properties"), dict) else None

    def public(rule):
        if not (rule_strings(rule) <= vocab):
            return False
        if not rule_properties(rule) <= names:
            return False
        if local is not None:
            for part in ("if", "then", "else"):
                sub = rule.get(part) if isinstance(rule, dict) else None
                if isinstance(sub, dict):
                    top = set(sub.get("properties", {})) | set(sub.get("required", []))
                    if not top <= local:
                        return False
        return True

    if "allOf" in node:
        rules = []
        for a in node["allOf"]:
            if isinstance(a, dict) and "oneOf" in a and "if" not in a:
                a = dict(a, oneOf=[b for b in a["oneOf"] if public(b)])
                if not a["oneOf"]:
                    continue
            elif isinstance(a, dict) and "if" in a and not public(a):
                continue
            if a:
                rules.append(a)
        node["allOf"] = rules
        if not node["allOf"]:
            del node["allOf"]
    if "if" in node and not public({k: node[k] for k in ("if", "then", "else") if k in node}):
        for k in ("if", "then", "else"):
            node.pop(k, None)
    return node


def set_pointer(doc, pointer, value):
    parts = pointer.strip("/").split("/")
    node = doc
    for part in parts[:-1]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    if parts[-1] not in node and parts[-1] not in ("required",):
        raise SystemExit(f"override target {pointer} does not exist")
    if value is None:
        del node[parts[-1]]
    else:
        node[parts[-1]] = copy.deepcopy(value)


def reachable(doc):
    seen, todo = set(), set(refs_in({k: v for k, v in doc.items() if k != "$defs"}))
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        todo |= refs_in(doc["$defs"][name]) - seen
    return seen


def derive(source, keep, overrides, extra_vocab, kind):
    doc = strip_annotations(source)
    keep_properties(doc, keep["#"])
    defs = {}
    for name, names in keep.items():
        if name == "#" or "/" in name:
            continue
        if name not in doc["$defs"]:
            raise SystemExit(f"working schema lacks $defs/{name}")
        defs[name] = doc["$defs"][name]
    for name, names in keep.items():
        if name == "#" or names is None:
            continue
        schema = defs
        for part in name.split("/"):
            schema = schema[int(part)] if isinstance(schema, list) else schema[part]
        keep_properties(schema, names)
    doc["$defs"] = defs
    for pointer, value in overrides.items():
        set_pointer(doc, pointer, value)
    kept = set(defs)
    doc = drop_dead_refs(doc, kept)
    if doc is DEAD:
        raise SystemExit("the document root refers to a dropped definition")
    doc = filter_rules(doc, vocabulary(doc) | extra_vocab, all_property_names(doc))
    used = reachable(doc)
    doc["$defs"] = {k: v for k, v in doc["$defs"].items() if k in used}
    out = {"$schema": "https://json-schema.org/draft/2020-12/schema",
           "$id": f"{BASE}lashing-{kind}-{VERSION[:3]}.schema.json",
           "title": f"Lashing {kind} {VERSION}"}
    out.update({k: v for k, v in doc.items() if k not in ("$schema", "$id", "title")})
    return out


# ---------------------------------------------------------------------------------------------
# Public descriptions. Key: JSON pointer into the derived schema.
# ---------------------------------------------------------------------------------------------
def describe(doc, texts):
    for pointer, text in texts.items():
        node = doc
        for part in pointer.strip("/").split("/"):
            if part:
                node = node[int(part)] if isinstance(node, list) else node[part]
        if not isinstance(node, dict):
            raise SystemExit(f"cannot describe {pointer}")
        node["description"] = text
    return doc


def load_texts(name):
    return json.loads((Path(__file__).resolve().parent / name).read_text(encoding="utf-8"))


def write(path, doc):
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main(argv):
    if len(argv) < 4:
        raise SystemExit(__doc__)
    out = Path(argv[4]) if len(argv) > 4 else Path(__file__).resolve().parents[1] / "schema"
    texts = load_texts("schema_descriptions.json")
    request = derive(json.loads(Path(argv[1]).read_text(encoding="utf-8")), REQUEST_KEEP, REQUEST_OVERRIDES,
                     EXTRA_VOCABULARY, "request")
    response = derive(json.loads(Path(argv[2]).read_text(encoding="utf-8")), RESPONSE_KEEP, RESPONSE_OVERRIDES,
                      EXTRA_VOCABULARY, "response")
    write(out / f"lashing-request-{VERSION[:3]}.schema.json", describe(request, texts["request"]))
    write(out / f"lashing-response-{VERSION[:3]}.schema.json", describe(response, texts["response"]))
    operation_error = derive(json.loads(Path(argv[3]).read_text(encoding="utf-8")), OPERATION_ERROR_KEEP,
                             OPERATION_ERROR_OVERRIDES, EXTRA_VOCABULARY, "operation-error")
    write(out / f"lashing-operation-error-{VERSION[:3]}.schema.json",
          describe(operation_error, texts["operation-error"]))


if __name__ == "__main__":
    main(sys.argv)

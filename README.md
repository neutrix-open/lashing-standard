# Neutrix Lashing I/O Standard

A JSON format for container lashing calculations, published here for the first time.

A **request** describes the vessel, the loading condition, the bays, the container stacks and the lashing equipment, and names the classification society whose rules are to be applied. A **response** carries the forces, the checks against the permissible values, and any warnings and errors.

Most of the format is common to every classification society. Each class adds a small set of options to the request and reads or fills a few parts in its own way. The documentation marks every element as common or class-specific.

| | |
|---|---|
| Format version | 1.1.0 |
| Classes documented | ABS, BV, DNVGL |
| Used by | Ensemble, triLOAD |

## Reading path

1. [Concepts](docs/concepts.md): units, coordinates, addressing, how a request becomes a response, and which parts are common and which are class-specific.
2. The common format:
   - [Request reference](docs/request/README.md): every element of a request.
   - [Response reference](docs/response/README.md): every element of a response.
3. The class pages, each complete on its own: [ABS](docs/classes/abs.md) · [BV](docs/classes/bv.md) · [DNVGL](docs/classes/dnvgl.md).
4. The samples, each a request with a response: [ABS](samples/abs) · [BV](samples/bv) · [DNVGL](samples/dnvgl).

## JSON Schemas

- [Request schema](schema/lashing-request-1.1.schema.json)
- [Response schema](schema/lashing-response-1.1.schema.json)
- [Operation error schema](schema/lashing-operation-error-1.1.schema.json): what a program writes when it cannot produce a response

All three use JSON Schema draft 2020-12. To check the schemas, the samples and the documentation links:

```
pip install -r requirements.txt
python tools/validate.py
```

## Versions

See [CHANGELOG.md](CHANGELOG.md).

## Licence

- Documents and samples: [CC BY 4.0](LICENSE-docs)
- JSON Schemas and tools: [MIT](LICENSE)

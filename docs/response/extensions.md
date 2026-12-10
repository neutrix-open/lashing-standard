# Open element: extensions

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `extensions` | object | no | open | Implementation-specific data. |

`extensions` is an open object in which an implementation may return extra data of its own. The standard does not define its content, does not require it, and nothing in the standard depends on it. A program that reads only the elements defined in this standard can ignore it. The samples in this repository have no `extensions`.

## See also

- [Request: extensions](../request/extensions.md)

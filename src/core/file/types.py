from typing import NotRequired, ReadOnly, Required, TypedDict

JsonNode = TypedDict(
    "JsonNode", {"alias": Required[ReadOnly[str]], "label": NotRequired[ReadOnly[str]]}
)

JsonEdge = TypedDict(
    "JsonEdge", {"source": Required[ReadOnly[str]], "dest": Required[ReadOnly[str]]}
)

JsonGraph = TypedDict(
    "JsonGraph",
    {
        "nodes": Required[ReadOnly[list[JsonNode]]],
        "edges": Required[ReadOnly[list[JsonEdge]]],
    },
)

JsonData = TypedDict(
    "JsonData",
    {"graph": Required[ReadOnly[JsonGraph]]},
)

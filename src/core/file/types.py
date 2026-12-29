from typing import NotRequired, Required, TypedDict

JsonNode = TypedDict("JsonNode", {"alias": Required[str], "label": NotRequired[str]})

JsonEdge = TypedDict("JsonEdge", {"source": Required[str], "dest": Required[str]})

JsonGraph = TypedDict(
    "JsonGraph",
    {
        "nodes": Required[list[JsonNode]],
        "edges": Required[list[JsonEdge]],
    },
)

JsonData = TypedDict(
    "JsonData",
    {"graph": Required[JsonGraph]},
)

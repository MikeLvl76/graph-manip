from enum import Enum

RenderStyle = Enum(
    "RenderStyle",
    [
        ("CANVAS_BG_COLOR", "#000000"),
        ("NODE_BG_COLOR", "#131313"),
        ("NODE_BG_COLOR_HOVER", "#343435"),
        ("NODE_BORDER_COLOR", "#e9e4e4"),
        ("NODE_BORDER_COLOR_SELECTED", "#1C7905"),
        ("NODE_TEXT_COLOR", "#f0ebeb"),
        ("NODE_TEXT_COLOR_HOVER", "#838282"),
        ("NODE_WIDTH", 150),
        ("NODE_HEIGHT", 75),
        ("NODE_RADIUS", 30),
        ("EDGE_CONNECTOR_RADIUS", 5),
        ("LINE_DRAWING_COLOR", "#1cd21c"),
        ("EDGE_CONNECTOR_BG_COLOR", "#e8e7e7"),
        ("EDGE_BG_COLOR_HOVER", "#1C7984"),
        ("DIRECTION_BG_COLOR_HOVER", "#1476D8"),
        ("EDGE_BG_COLOR", "#CCD3D4"),
        ("DIRECTION_BG_COLOR", "#4F4F4F"),
    ],
)

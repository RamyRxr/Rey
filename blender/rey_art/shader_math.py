"""Sums written in Python that become shader nodes: Value wraps a node socket and + - * / on Values
add Math nodes. Used to give the Blender scene the same motion as the Godot shaders."""
from __future__ import annotations

from dataclasses import dataclass

import bpy

Number = float | int


@dataclass(frozen=True)
class Value:
    """A number flowing through a node tree."""

    tree: bpy.types.NodeTree
    socket: bpy.types.NodeSocket

    def math(self, operation: str, *others: "Value | Number") -> "Value":
        node = self.tree.nodes.new("ShaderNodeMath")
        node.operation = operation
        self.tree.links.new(self.socket, node.inputs[0])
        for index, other in enumerate(others, start=1):
            if isinstance(other, Value):
                self.tree.links.new(other.socket, node.inputs[index])
            else:
                node.inputs[index].default_value = other
        return Value(self.tree, node.outputs[0])

    def __add__(self, other: "Value | Number") -> "Value":
        return self.math("ADD", other)

    def __sub__(self, other: "Value | Number") -> "Value":
        return self.math("SUBTRACT", other)

    def __mul__(self, other: "Value | Number") -> "Value":
        return self.math("MULTIPLY", other)

    def __truediv__(self, other: "Value | Number") -> "Value":
        return self.math("DIVIDE", other)

    __radd__ = __add__
    __rmul__ = __mul__

    def sin(self) -> "Value":
        return self.math("SINE")

    def cos(self) -> "Value":
        return self.math("COSINE")

    def sqrt(self) -> "Value":
        return self.math("SQRT")

    def clamped(self) -> "Value":
        return self.math("MAXIMUM", 0.0).math("MINIMUM", 1.0)

    def smoothed(self) -> "Value":
        """smoothstep(0, 1, self), as in the shaders."""
        share = self.clamped()
        return share * share * (share * -2.0 + 3.0)


def constant(tree: bpy.types.NodeTree, number: Number) -> Value:
    node = tree.nodes.new("ShaderNodeValue")
    node.outputs[0].default_value = number
    return Value(tree, node.outputs[0])


def seconds(tree: bpy.types.NodeTree, frames_per_second: int) -> Value:
    """The scene's time. The driver is a simple expression, so it runs without allowing scripts."""
    node = tree.nodes.new("ShaderNodeValue")
    driver = node.outputs[0].driver_add("default_value").driver
    driver.type = "SCRIPTED"
    driver.expression = f"frame / {frames_per_second}"
    return Value(tree, node.outputs[0])


def vector(x: Value, y: Value) -> bpy.types.NodeSocket:
    node = x.tree.nodes.new("ShaderNodeCombineXYZ")
    x.tree.links.new(x.socket, node.inputs[0])
    x.tree.links.new(y.socket, node.inputs[1])
    return node.outputs[0]

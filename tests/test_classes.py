import gc
import sys

from UnityPy.classes import AABB, StreamingInfo, Texture2D
from UnityPy.classes.math import Vector3f
from UnityPy.helpers.Tpk import get_common_strings, get_typetree
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


def raises(error, function):
    try:
        function()
    except error as caught:
        return str(caught)
    raise AssertionError("nothing was raised")


def test_generated_classes_take_the_fields_of_their_own_annotations():
    info = StreamingInfo(offset=1, path="a", size=2)
    assert (info.offset, info.path, info.size) == (1, "a", 2)
    assert info == StreamingInfo(1, "a", 2) and info != StreamingInfo(1, "b", 2)
    assert hash(info) == hash(StreamingInfo(1, "a", 2))
    assert repr(info) == "StreamingInfo(offset=1, path='a', size=2)"
    assert "size" in raises(TypeError, lambda: StreamingInfo(offset=1, path="a"))
    assert "other" in raises(TypeError, lambda: StreamingInfo(offset=1, path="a", size=2, other=3))
    required = {
        name: 0 for name in Texture2D.__annotations__ if name not in vars(Texture2D) or isinstance(vars(Texture2D)[name], property)
    }
    texture = Texture2D(**required)
    assert texture.m_StreamData is None and "m_StreamData" in vars(texture)
    assert AABB(Vector3f(), Vector3f(1, 2, 3)).m_Extent.z == 3


def test_common_strings_match_the_type_tree_package():
    tree = get_typetree()
    assert get_common_strings() == tree.CommonString.BuildMap(tree.StringBuffer, None)


def test_many_nodes_are_created_and_freed():
    # Each member was released twice when a node of the Python class was freed.
    for _ in range(50):
        root = TypeTreeNode(-1, "", "", 0, 0, [])
        for index in range(300):
            name = f"m_Field{index}"
            root.m_Children.append(TypeTreeNode(0, "int", name, 4, 1, [], 0, None, index, 0, None, name))
        assert root.m_Children[299].m_Name == "m_Field299"
        root.m_Children[0].m_Children.append(root)  # a cycle only the collector frees
    gc.collect()


def test_a_node_that_cannot_be_created_releases_nothing_it_does_not_hold():
    name = "".join(["m_", "Held"])
    held = sys.getrefcount(name)
    for _ in range(100):
        raises(TypeError, lambda: TypeTreeNode(0, "int", name, 4, 1, [], "no number"))
        raises(TypeError, lambda: TypeTreeNode(0, "int", name, "no number", 1))
    gc.collect()
    assert sys.getrefcount(name) == held

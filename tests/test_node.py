import pytest

from node import Node, WEIGHTED_COST


def test_new_node_is_empty_with_weight_one():
    node = Node(3, 4)
    assert (node.x, node.y) == (3, 4)
    assert node.cellType == "empty"
    assert node.weight == 1


def test_weighted_sets_weighted_cost():
    node = Node(0, 0)
    node.setCellType("weighted")
    assert node.cellType == "weighted"
    assert node.weight == WEIGHTED_COST


def test_back_to_empty_resets_weight():
    node = Node(0, 0)
    node.setCellType("weighted")
    node.setCellType("empty")
    assert node.weight == 1


def test_wall():
    node = Node(0, 0)
    node.setCellType("wall")
    assert node.cellType == "wall"


@pytest.mark.parametrize("bad", ["lava", "", "Wall", None, 5])
def test_invalid_type_raises_and_leaves_node_unchanged(bad):
    node = Node(0, 0)
    with pytest.raises(ValueError):
        node.setCellType(bad)
    assert node.cellType == "empty"
    assert node.weight == 1

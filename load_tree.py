import json
from typing import Any, Dict, Optional


class Node:
    def __init__(
        self,
        name: str,
        level: int,
        level_id: int,
        weight: int,
        keywords: list,
        sentiment_dict: Optional[dict] = None,
        popularity_dict: Optional[dict] = None,
        parent: Optional[Any] = None,
        children: Optional[Dict[str, Any]] = None,
    ):
        self.name = name
        self.level = level
        self.level_id = level_id

        self.weight = weight
        self.keywords = keywords

        self.sentiment_dict = sentiment_dict
        self.popularity_dict = popularity_dict

        self.parent = parent
        self._children = children

    def __repr__(self):
        return repr(
            f"level={self.level}, level_id={self.level_id}, weight={self.weight}, keywords={self.keywords}"
        )

    @property
    def children(self, nodes_only: bool = False):
        if self._children is not None:
            if nodes_only:
                return list(self._children.values())
            return self._children
        return None

    @children.setter
    def children(self, children: Dict[str, Any]):
        self._children = children

    @property
    def is_root(self):
        if self.parent is None:
            return True
        return False

    @property
    def is_leaf(self):
        if self.children is None:
            return True
        return False

    @property
    def approval_count(self):
        if self.popularity_dict is not None:
            return (
                self.popularity_dict["like_count"]
                + self.popularity_dict["retweet_count"]
            )
        return None

    @property
    def discussion_count(self):
        if self.popularity_dict is not None:
            return (
                self.popularity_dict["reply_count"]
                + self.popularity_dict["quote_count"]
            )
        return None

    @property
    def sentiment_score(self):
        label_map = {"positive": 1, "neutral": 0, "negative": -1}
        if self.sentiment_dict is not None:
            return round(
                sum(
                    [
                        self.sentiment_dict[label] * score
                        for label, score in label_map.items()
                    ]
                )
                / sum(list(self.sentiment_dict.values())),
                2,
            )
        return None

    @property
    def polarity_score(self):
        if self.sentiment_dict is not None:
            return round(
                (self.sentiment_dict["positive"] + self.sentiment_dict["negative"])
                / sum(list(self.sentiment_dict.values())),
                2,
            )
        return None


class Tree:
    def __init__(self, levels: Dict[int, Dict[int, Node]]):
        self.levels = levels

    @property
    def roots(self):
        return self.levels[-1]

    @staticmethod
    def _load_nodes(path: str):
        with open(path) as f:
            nodelist = [json.loads(line) for line in f]

        return nodelist

    @classmethod
    def build_tree_from_path(cls, path: str):
        nodelist = Tree._load_nodes(path)

        nodelist = sorted(nodelist, key=lambda x: x["level"])

        levels, current_level, level_map = {}, nodelist[0]["level"], {}
        for node_dict in nodelist:

            if node_dict["level"] > current_level:
                levels[current_level] = level_map
                current_level, level_map = node_dict["level"], {}

            node = Node(
                name=node_dict["name"],
                level=node_dict["level"],
                level_id=node_dict["level_id"],
                weight=node_dict["weight"],
                keywords=node_dict["keywords"],
                sentiment_dict=(
                    node_dict["sentiment_dict"]
                    if "sentiment_dict" in node_dict
                    else None
                ),
                popularity_dict=(
                    node_dict["popularity_dict"]
                    if "popularity_dict" in node_dict
                    else None
                ),
            )

            children = None
            if "children" in node_dict and node_dict["children"] is not None:
                children = {}
                for level, level_id in [
                    [int(c) for c in child.split("/")]
                    for child in node_dict["children"]
                ]:
                    child = levels[level][level_id]
                    child.parent = node
                    children[child.name] = child

            node.children = children

            level_map[node.level_id] = node

        levels[current_level] = level_map

        # store levels as lists for simplicity
        return cls(list(levels.values()))

    def __repr__(self):
        return repr(f"#levels: {len(self.levels)}, #roots: {len(self.roots)}")

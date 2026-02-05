"""
Minimal fallback implementation of BeautifulSoup.

This is NOT a full replacement for BeautifulSoup. It supports only the subset of
features needed by this project (simple CSS selectors, text extraction, and
attribute access). It exists so the application can run in environments where
beautifulsoup4 is not installed.
"""

from __future__ import annotations

from html.parser import HTMLParser
from typing import Dict, Iterable, List, Optional


class _Node:
    """Simple HTML node representation for minimal CSS selection."""

    def __init__(self, tag: str, attrs: Dict[str, str], parent: Optional["_Node"]) -> None:
        self.tag = tag
        self.attrs = attrs
        self.parent = parent
        self.children: List[_Node] = []
        self._text_parts: List[str] = []

    def add_child(self, node: "_Node") -> None:
        """Attach a child node to this node."""
        self.children.append(node)

    def add_text(self, text: str) -> None:
        """Append raw text content."""
        if text.strip():
            self._text_parts.append(text)

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Mimic BeautifulSoup's tag.get method."""
        return self.attrs.get(key, default)

    def get_text(self, separator: str = "", strip: bool = False) -> str:
        """Return text from this node and its descendants."""
        texts = ["".join(self._text_parts)]
        for child in self.children:
            texts.append(child.get_text(separator, strip))
        joined = separator.join(filter(None, texts))
        return joined.strip() if strip else joined

    def iter_descendants(self) -> Iterable["_Node"]:
        """Yield this node's descendants (depth-first)."""
        for child in self.children:
            yield child
            yield from child.iter_descendants()


class _MiniSoupParser(HTMLParser):
    """HTML parser that builds a lightweight DOM tree."""

    def __init__(self) -> None:
        super().__init__()
        self.root = _Node("document", {}, None)
        self._stack: List[_Node] = [self.root]

    def handle_starttag(self, tag: str, attrs: List[tuple[str, Optional[str]]]) -> None:
        attrs_dict = {key: value or "" for key, value in attrs}
        node = _Node(tag, attrs_dict, self._stack[-1])
        self._stack[-1].add_child(node)
        self._stack.append(node)

    def handle_endtag(self, tag: str) -> None:
        if len(self._stack) > 1:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        self._stack[-1].add_text(data)


def _matches(node: _Node, token: str) -> bool:
    """Check if a node matches a simplified selector token."""
    if token.startswith("."):
        class_name = token[1:]
        classes = node.attrs.get("class", "").split()
        return class_name in classes

    if "[" in token and token.endswith("]"):
        tag, attr = token.split("[", 1)
        attr = attr.rstrip("]")
        if tag and node.tag != tag:
            return False
        return attr in node.attrs

    if "." in token:
        tag, class_name = token.split(".", 1)
        if node.tag != tag:
            return False
        classes = node.attrs.get("class", "").split()
        return class_name in classes

    return node.tag == token


class BeautifulSoup:
    """Minimal BeautifulSoup-like interface with select/select_one support."""

    def __init__(self, markup: str, parser: str = "html.parser") -> None:
        self._parser = _MiniSoupParser()
        self._parser.feed(markup)
        self._root = self._parser.root

    def select(self, selector: str) -> List[_Node]:
        """Return nodes that match a simplified CSS selector."""
        tokens = [token for token in selector.split() if token]
        current_nodes = [self._root]

        for token in tokens:
            next_nodes: List[_Node] = []
            for node in current_nodes:
                for descendant in node.iter_descendants():
                    if _matches(descendant, token):
                        next_nodes.append(descendant)
            current_nodes = next_nodes

        return current_nodes

    def select_one(self, selector: str) -> Optional[_Node]:
        """Return the first node matching the selector or None."""
        matches = self.select(selector)
        return matches[0] if matches else None

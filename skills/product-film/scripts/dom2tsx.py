"""Turns a rendered web page or design screen into a React component with the same markup and inline
styles, so the film shows the product's real screens instead of a lookalike (references/real-ui.md).

Render the page first and dump its DOM (pages that need a runtime, like a design canvas exported as
HTML, render that way too):

  "$CHROME" --headless --virtual-time-budget=5000 --dump-dom http://127.0.0.1:8766/screens/board.html > dump.html

($CHROME: Remotion's node_modules/.remotion/chrome-headless-shell/<platform>/.../chrome-headless-shell.)
This takes the screen's root element (a design canvas's component root, else the first element in
<body>) and writes it as TSX: style strings become style objects, SVG and DOM attribute names get their
React spelling, <img> becomes Remotion's <Img> (it holds the frame until the picture loads), form values
become defaultValue / defaultChecked, and whitespace between inline elements is kept. Then cut it down
to what the film shows and give it the film's content.

Usage: python3 -I dom2tsx.py dump.html Board > board.tsx
"""
import argparse, json, re, sys
from html.parser import HTMLParser

VOID = {"img", "input", "br", "hr", "meta", "link", "source", "col", "area", "wbr"}
SVG_TAGS = {"clippath": "clipPath", "lineargradient": "linearGradient", "radialgradient": "radialGradient",
            "foreignobject": "foreignObject", "textpath": "textPath", "fegaussianblur": "feGaussianBlur"}
ATTRS = {"class": "className", "for": "htmlFor", "viewbox": "viewBox", "tabindex": "tabIndex", "readonly": "readOnly",
         "maxlength": "maxLength", "autocomplete": "autoComplete", "crossorigin": "crossOrigin", "srcset": "srcSet",
         "preserveaspectratio": "preserveAspectRatio", "gradientunits": "gradientUnits", "gradienttransform": "gradientTransform",
         "xlink:href": "href", "colspan": "colSpan", "rowspan": "rowSpan", "spellcheck": "spellCheck"}
DROP = {"data-dc-tpl", "xmlns:xlink", "onclick", "oninput"}
SKIP_TAGS = {"script", "style", "iframe", "object", "embed", "noscript", "template"}
TAG_OK = re.compile(r"^[A-Za-z][A-Za-z0-9-]*$")
ATTR_OK = re.compile(r"^[A-Za-z_:][A-Za-z0-9_.:-]*$")
URL_ATTRS = {"href", "src", "xlink:href", "action", "formaction", "poster"}


def safe_attr(k, v):
    """Pages can carry anything: keep only plain names, never handlers or script URLs."""
    if not ATTR_OK.match(k) or k.lower().startswith("on"):
        return False
    if k.lower() in URL_ATTRS and v and re.sub(r"[\s\x00-\x1f]", "", v).lower().startswith(("javascript:", "vbscript:", "data:text/html")):
        return False
    return True


def camel(prop):
    prop = prop.strip()
    if prop.startswith("--"):
        return prop
    if prop.startswith("-webkit-"):
        prop = "Webkit-" + prop[len("-webkit-"):]
    return re.sub(r"-([a-z])", lambda m: m.group(1).upper(), prop)


def style_obj(s):
    out = []
    # split on ; outside parentheses
    depth, cur, parts = 0, "", []
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == ";" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    for p in parts:
        if ":" not in p:
            continue
        k, v = p.split(":", 1)
        out.append(f"{json.dumps(camel(k))}: {json.dumps(v.strip())}")
    return "{{ " + ", ".join(out) + " }}"


def attr_name(tag, k):
    if k in ATTRS:
        return ATTRS[k]
    if k.startswith("aria-") or k.startswith("data-"):
        return k
    if "-" in k or ":" in k:  # stroke-width, fill-rule ...
        return re.sub(r"[-:]([a-z])", lambda m: m.group(1).upper(), k)
    return k


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids = tag, attrs, parent, []


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#doc", [], None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.kids.append(data)


def find(n, pred):
    if isinstance(n, str):
        return None
    if pred(n):
        return n
    for k in n.kids:
        r = find(k, pred)
        if r is not None:
            return r
    return None


def is_flexy(n):
    st = dict(n.attrs).get("style") or ""
    return bool(re.search(r"display:\s*(inline-)?(flex|grid)", st))


def emit(n, ind=0):
    pad = "  " * ind
    if isinstance(n, str):
        return None
    if n.tag in SKIP_TAGS or not TAG_OK.match(n.tag):
        return None
    tag = SVG_TAGS.get(n.tag, n.tag)
    jsx_tag = "Img" if tag == "img" else tag
    parts = []
    for k, v in n.attrs:
        if k in DROP or not safe_attr(k, v):
            continue
        name = attr_name(tag, k)
        if k == "style":
            parts.append(f"style={style_obj(v or '')}")
            continue
        if tag == "input" and k == "value":
            name = "defaultValue"
        if tag == "input" and k == "checked":
            parts.append("defaultChecked")
            continue
        if v is None:
            parts.append(name)
        else:
            parts.append(f"{name}={json.dumps(v)}")
    open_ = f"<{jsx_tag}" + ("" if not parts else " " + " ".join(parts))
    if tag in VOID:
        return pad + open_ + " />"
    kids = []
    flexy = is_flexy(n)
    for i, k in enumerate(n.kids):
        if isinstance(k, str):
            if k.strip() == "":
                if flexy or "\n" in k and (i == 0 or i == len(n.kids) - 1):
                    continue
                kids.append(pad + "  " + '{" "}')
            else:
                text = re.sub(r"\s+", " ", k)
                kids.append(pad + "  " + "{" + json.dumps(text) + "}")
        else:
            out = emit(k, ind + 1)
            if out is not None:
                kids.append(out)
    if tag == "textarea":
        return pad + open_ + " />"
    if not kids:
        return pad + open_ + f"></{jsx_tag}>"
    return pad + open_ + ">\n" + "\n".join(kids) + "\n" + pad + f"</{jsx_tag}>"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump", help="a rendered page's DOM (chrome-headless-shell --dump-dom URL > dump.html)")
    ap.add_argument("name", help="the React component's name, e.g. Board")
    a = ap.parse_args()
    src, name = a.dump, a.name
    if not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", name):
        sys.exit("the component name must be a React name, e.g. Board")
    p = P()
    p.feed(open(src, encoding="utf-8").read())
    host = find(p.root, lambda x: ("class", "sc-host") in x.attrs) or find(p.root, lambda x: x.tag == "body")
    if host is None:
        sys.exit("no <body> in the dump")
    root = next((k for k in host.kids if not isinstance(k, str) and k.tag not in ("script", "style")), None)
    if root is None:
        sys.exit("the page rendered nothing (raise --virtual-time-budget, or check the page loads)")
    body = emit(root, 1)
    print(f"export const {name}: React.FC = () => (\n{body}\n);")


if __name__ == "__main__":
    main()
